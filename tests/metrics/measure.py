"""Measure what the rules cost: their size, the record lines per task, the time of the checkers and the record errors.

@doc: knowledge/semantic/design/Metrics.md#1-지표
"""

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import time
import tomllib
from dataclasses import dataclass, replace
from datetime import datetime, tzinfo
from fnmatch import fnmatchcase
from pathlib import Path
from statistics import median

from projinit.check_tasks import DONE_ARCHIVE_GLOB, DONE_DOC, ONGOING_DOC, parse_records
from projinit.config import load_project
from projinit.lang import LANGUAGES, t, using, words
from projinit.run_checks import run_all
from projinit.signals import Signal, normalize, read_signals
from projinit.system import is_windows, use_utf8_streams
from tests.scenario.project import baseline

_REPO = Path(__file__).resolve().parents[2]
# The Korean templates are measured; a commit from before the language folders has them right in the template folder.
_TEMPLATE_DIRS = ("src/projinit/templates/ko", "src/projinit/templates")
_RULES = "knowledge/procedural"
_ENTRIES = ("AGENTS.md", "CLAUDE.md")
_RECORDS = "knowledge/episodic"
_RUNS = 3
_GIT_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")
_TASK_RE = re.compile(r"M(\d+)-T\d+")
# The record checker: every problem it finds is a record error.
_RECORD_CHECKER = "check_tasks"
# The problems of check_commits that compare a commit with the state of the records.
_COMMIT_RECORD_MESSAGES = ("로드맵·이슈에 없는 작업 ID: {work_id}", "시작하지 않은 작업([ ])의 ID: {work_id}")


class MetricsError(Exception):
    """A reason why the metrics cannot be measured.

    @doc: knowledge/semantic/design/Metrics.md#21-구현
    """


@dataclass(frozen=True)
class RuleSize:
    """The bytes of each rule document and each entry document.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """

    rules: dict[str, int]
    entries: dict[str, int]

    @property
    def rules_total(self) -> int:
        return sum(self.rules.values())

    @property
    def entries_total(self) -> int:
        return sum(self.entries.values())

    @property
    def total(self) -> int:
        return self.rules_total + self.entries_total


@dataclass(frozen=True)
class RecordLines:
    """The non-blank lines of each archived record, by milestone number and work ID.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """

    milestones: dict[int, dict[str, int]]

    @property
    def everything(self) -> dict[str, int]:
        return {work: lines for records in self.milestones.values() for work, lines in records.items()}

    @property
    def latest(self) -> int | None:
        return max(self.milestones, default=None)


@dataclass(frozen=True)
class CheckTime:
    """The seconds of each run of the checkers and the checkers that failed.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """

    runs: tuple[float, ...]
    failed: tuple[str, ...] = ()

    @property
    def median(self) -> float:
        return median(self.runs)


@dataclass(frozen=True)
class RecordErrors:
    """The record errors among the checker failures of the signal file, by milestone number and signal key.

    Every milestone from the one of the oldest signal on is present, with no keys if it had no record error.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """

    milestones: dict[int, dict[str, int]]
    since: str | None = None

    @property
    def counts(self) -> dict[int, int]:
        return {number: sum(keys.values()) for number, keys in self.milestones.items()}


@dataclass(frozen=True)
class Metrics:
    """Everything measured at one version; the check times and the environment are None for a past commit.

    @doc: knowledge/semantic/design/Metrics.md#21-구현
    """

    label: str
    size: RuleSize
    records: RecordLines
    new_project: CheckTime | None = None
    repository: CheckTime | None = None
    environment: str | None = None
    errors: RecordErrors | None = None


def _git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, encoding="utf-8")
    if done.returncode != 0:
        raise MetricsError(done.stderr.strip() or f"git {args[0]} 실패")
    return done.stdout


def read_documents(root: Path, folder: str, pattern: str, ref: str | None = None) -> dict[str, str]:
    """Return the text of the files right inside a folder whose names match, from the working tree or a commit.

    @doc: knowledge/semantic/design/Metrics.md#21-구현
    """
    if ref is None:
        return {path.name: path.read_text(encoding="utf-8") for path in sorted((root / folder).glob(pattern))}
    names = [path.rpartition("/")[2] for path in _git(root, "ls-tree", "-z", "--name-only", ref, f"{folder}/").split("\0")]
    return {name: _git(root, "show", f"{ref}:{folder}/{name}") for name in sorted(names) if fnmatchcase(name, pattern)}


def rule_size(root: Path, ref: str | None = None) -> RuleSize:
    """Measure the rule and entry document templates in bytes.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """
    templates, rules = _TEMPLATE_DIRS[0], {}
    for folder in _TEMPLATE_DIRS:
        found = read_documents(root, f"{folder}/{_RULES}", "*.md", ref)
        if found:
            templates, rules = folder, found
            break
    if not rules:
        raise MetricsError(f"규칙 문서가 없음: {_TEMPLATE_DIRS[0]}/{_RULES}")
    entries: dict[str, str] = {}
    for name in _ENTRIES:
        entries |= read_documents(root, templates, name, ref)
    missing = [name for name in _ENTRIES if name not in entries]
    if missing:
        raise MetricsError(f"진입 문서가 없음: {', '.join(missing)}")
    return RuleSize(_sizes(rules), _sizes(entries))


def _sizes(documents: dict[str, str]) -> dict[str, int]:
    return {name: len(text.encode("utf-8")) for name, text in documents.items()}


def record_lines(root: Path, ref: str | None = None) -> RecordLines:
    """Count the non-blank lines of every archived record.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """
    milestones = {}
    for name, text in read_documents(root, _RECORDS, DONE_ARCHIVE_GLOB, ref).items():
        number = name.removeprefix("Done-M").removesuffix(".md")
        if not number.isdecimal():
            raise MetricsError(f"보관 문서의 이름을 읽을 수 없음: {name}")
        records, problems = parse_records(root / _RECORDS / name, text)
        if problems:
            raise MetricsError(f"{name}:{problems[0].line}: {problems[0].message}")
        if records:
            milestones[int(number)] = {record.id: len(record.lines) for record in records}
    return RecordLines(dict(sorted(milestones.items())))


def record_error_keys() -> frozenset[str]:
    """Return the signal keys of the check_commits problems about the state of the records, in every language.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """
    keys = set()
    for language in LANGUAGES:
        with using(language):
            keys |= {f"check_commits: {normalize(t(message, work_id='M1-T1'))}" for message in _COMMIT_RECORD_MESSAGES}
    return frozenset(keys)


def is_record_error(signal: Signal, keys: frozenset[str] | None = None) -> bool:
    """Tell whether a signal is a record error: any check_tasks failure or a record state failure of check_commits.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """
    if signal.kind != "check-fail":
        return False
    return signal.key.startswith(f"{_RECORD_CHECKER}:") or signal.key in (record_error_keys() if keys is None else keys)


def milestone_starts(root: Path) -> dict[int, str]:
    """Return the first start day of the tasks of every milestone in the ongoing, done and archived records.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """
    folder = root / _RECORDS
    paths = [folder / ONGOING_DOC, folder / DONE_DOC, *sorted(folder.glob(DONE_ARCHIVE_GLOB))]
    field = words().field_started
    starts: dict[int, str] = {}
    for path in paths:
        if not path.is_file():
            continue
        for record in parse_records(path)[0]:
            day = record.fields.get(field, "")[:10]
            if (match := _TASK_RE.fullmatch(record.id)) and day:
                number = int(match.group(1))
                starts[number] = min(starts.get(number, day), day)
    return dict(sorted(starts.items()))


def _local_day(signal: Signal, zone: tzinfo | None) -> str:
    moment = datetime.fromisoformat(signal.time)
    return moment.astimezone(zone).date().isoformat()


def _milestone_of(day: str, starts: dict[int, str]) -> int | None:
    begun = [(start, number) for number, start in starts.items() if start <= day]
    return max(begun)[1] if begun else None


def record_errors(
    root: Path, signals: list[Signal] | None = None, starts: dict[int, str] | None = None, zone: tzinfo | None = None
) -> RecordErrors:
    """Count the record errors of the signal file by the milestone whose tasks had started on the day of each signal.

    The day of a signal is taken in the given time zone, the local one by default, as the start days are written.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """
    signals = read_signals(root) if signals is None else signals
    starts = milestone_starts(root) if starts is None else starts
    days = sorted(_local_day(signal, zone) for signal in signals)
    if not days:
        return RecordErrors({})
    first = _milestone_of(days[0], starts)
    milestones: dict[int, dict[str, int]] = {
        number: {} for number, start in starts.items() if first is None or start >= starts[first]
    }
    keys = record_error_keys()
    for signal in signals:
        number = _milestone_of(_local_day(signal, zone), starts)
        if number is not None and is_record_error(signal, keys):
            counted = milestones.setdefault(number, {})
            counted[signal.key] = counted.get(signal.key, 0) + 1
    return RecordErrors(dict(sorted(milestones.items())), days[0])


def check_time(root: Path, runs: int = _RUNS) -> CheckTime:
    """Time every checker on a project, without the project's own commands.

    @doc: knowledge/semantic/design/Metrics.md#1-지표
    """
    project = load_project(root)
    project = replace(project, config=replace(project.config, check_commands=()))
    seconds = []
    failed: dict[str, None] = {}
    for _ in range(runs):
        started = time.perf_counter()
        results = run_all(project)
        seconds.append(time.perf_counter() - started)
        failed |= {result.name: None for result in results if result.returncode != 0}
    return CheckTime(tuple(seconds), tuple(failed))


def _processor() -> str:
    """Name the processor; platform knows only its family outside Windows."""
    try:
        if platform.system() == "Darwin":
            command = ["sysctl", "-n", "machdep.cpu.brand_string"]
            name = subprocess.run(command, capture_output=True, encoding="utf-8").stdout.strip()
        elif is_windows():
            name = platform.processor()
        else:
            lines = Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines()
            name = next((line.partition(":")[2].strip() for line in lines if line.startswith("model name")), "")
    except OSError:
        name = ""
    return name or platform.machine()


def environment() -> str:
    """Describe the operating system, the processor and Python in one line.

    @doc: knowledge/semantic/design/Metrics.md#21-구현
    """
    return f"{platform.platform(terse=True)}, {_processor()}, Python {platform.python_version()}"


def measure(root: Path, ref: str | None = None) -> Metrics:
    """Measure the working tree, or only the size and the records of a commit.

    @doc: knowledge/semantic/design/Metrics.md#21-구현
    """
    if ref is not None:
        commit = _git(root, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").strip()
        return Metrics(ref, rule_size(root, commit), record_lines(root, commit))
    present = [name for name in _GIT_ENV if name in os.environ]
    if present:
        raise MetricsError(f"git 환경 변수가 있어 새 프로젝트를 만들지 않음: {', '.join(present)}")
    version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    return Metrics(
        f"작업 트리 ({version})",
        rule_size(root),
        record_lines(root),
        check_time(baseline()),
        check_time(root),
        environment(),
        record_errors(root),
    )


def _spread(records: dict[str, int]) -> str:
    return f"중앙값 {median(records.values()):g}, 최댓값 {max(records.values())} ({len(records)}개)"


def _record_cell(records: RecordLines) -> str:
    if records.latest is None:
        return "-"
    return f"{_spread(records.everything)}; M{records.latest}: {_spread(records.milestones[records.latest])}"


def _time_cell(taken: CheckTime | None) -> str:
    if taken is None:
        return "-"
    return f"{taken.median:.2f}초" + (f" (실패: {', '.join(taken.failed)})" if taken.failed else "")


# @doc: knowledge/semantic/design/Metrics.md#2-명령
TABLE_HEADER = (
    "| 버전 | 규칙 크기(규칙 문서 + 진입 문서, 바이트) | 작업당 기록 줄 수 | 검사 시간: 새 프로젝트 | 검사 시간: 이 저장소 | 환경 |\n"
    "| --- | --- | --- | --- | --- | --- |"
)


def table_row(metrics: Metrics) -> str:
    """Return the markdown row of the measurement table.

    @doc: knowledge/semantic/design/Metrics.md#21-구현
    """
    size = metrics.size
    cells = (
        metrics.label,
        f"{size.total:,} ({size.rules_total:,} + {size.entries_total:,})",
        _record_cell(metrics.records),
        _time_cell(metrics.new_project),
        _time_cell(metrics.repository),
        metrics.environment or "-",
    )
    return f"| {' | '.join(cells)} |"


def details(metrics: Metrics) -> dict[str, object]:
    """Return every measured value in a form that JSON can hold.

    @doc: knowledge/semantic/design/Metrics.md#21-구현
    """
    size, records = metrics.size, metrics.records

    def spread(lines: dict[str, int]) -> dict[str, object] | None:
        if not lines:
            return None
        largest = max(lines, key=lambda work: lines[work])
        return {"count": len(lines), "median": median(lines.values()), "max": lines[largest], "largest": largest}

    def taken(value: CheckTime | None) -> dict[str, object] | None:
        if value is None:
            return None
        return {"median": value.median, "runs": list(value.runs), "failed": list(value.failed)}

    return {
        "version": metrics.label,
        "rule_bytes": {
            "total": size.total,
            "rules_total": size.rules_total,
            "entries_total": size.entries_total,
            "rules": size.rules,
            "entries": size.entries,
        },
        "record_lines": {
            "all": spread(records.everything),
            "milestones": {f"M{number}": spread(lines) for number, lines in records.milestones.items()},
        },
        "check_seconds": {"new_project": taken(metrics.new_project), "repository": taken(metrics.repository)},
        "environment": metrics.environment,
        "record_errors": _errors_details(metrics.errors),
    }


def _errors_details(errors: RecordErrors | None) -> dict[str, object] | None:
    if errors is None:
        return None
    return {
        "since": errors.since,
        "milestones": {f"M{number}": {"count": sum(keys.values()), "keys": keys} for number, keys in errors.milestones.items()},
    }


def _describe(metrics: Metrics) -> str:
    lines = [TABLE_HEADER, table_row(metrics), "", "문서 크기(바이트)"]
    lines += [f"- {name}: {size:,}" for name, size in (metrics.size.rules | metrics.size.entries).items()]
    lines += ["", "마일스톤마다의 기록 줄 수"]
    for number, records in metrics.records.milestones.items():
        lines.append(f"- M{number}: {_spread(records)}, 가장 큰 기록 {max(records, key=lambda work: records[work])}")
    for name, taken in (("새 프로젝트", metrics.new_project), ("이 저장소", metrics.repository)):
        if taken is not None:
            lines += ["", f"검사 시간({name}): {', '.join(f'{seconds:.2f}초' for seconds in taken.runs)}"]
    if metrics.errors is not None:
        lines += ["", f"마일스톤마다의 기록 형식 오류(신호 파일, {metrics.errors.since or '신호 없음'}부터)"]
        for number, keys in metrics.errors.milestones.items():
            found = "; ".join(f"{key} {count}건" for key, count in keys.items())
            lines.append(f"- M{number}: {sum(keys.values())}건" + (f" ({found})" if found else ""))
    return "\n".join(lines)


def main(argv: list[str] | None = None, root: Path = _REPO) -> int:
    """Measure and print the table row with the details, or JSON.

    @doc: knowledge/semantic/design/Metrics.md#21-구현
    """
    use_utf8_streams()
    parser = argparse.ArgumentParser(prog="python -m tests.metrics", description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="기계가 읽는 형식으로 출력한다")
    parser.add_argument("--ref", help="그 커밋의 규칙 크기와 기록 줄 수만 git에서 읽는다")
    args = parser.parse_args(argv)
    try:
        metrics = measure(root, args.ref)
    except MetricsError as error:
        print(f"재지 못함: {error}", file=sys.stderr)
        return 1
    print(json.dumps(details(metrics), ensure_ascii=False, indent=2) if args.json else _describe(metrics))
    return 0
