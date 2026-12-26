"""Print what the next session needs to continue, computed from the records.

@doc: knowledge/semantic/design/LongRun.md#9-맥락-인계-m17-t3
"""

import argparse
import contextlib
import io
import json
import re
import subprocess
import sys
from importlib import import_module
from pathlib import Path

from projinit.check_tasks import (
    ONGOING_DOC,
    REVIEW_DOC,
    RUN_LOG_DOC,
    AutonomousRun,
    Record,
    fragment_record,
    parse_records,
    parse_reviews,
    parse_run_log,
)
from projinit.config import ConfigError, Project, load_project, report_config_error
from projinit.fragments import list_fragments
from projinit.lang import t, words
from projinit.run_checks import run_progress

# @doc: knowledge/semantic/design/LongRun.md#93-구현
MAX_CHARS = 2000
_MAX_WORKS = 5
_MAX_ITEMS = 8
_MAX_DECISIONS = 3
_MAX_TEXT = 200
_MAX_TITLE = 60
_LINK_RE = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")


def _clip(text: str, limit: int = _MAX_TEXT) -> str:
    text = " ".join(_LINK_RE.sub(r"\1", text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _listed(items: list[str]) -> str:
    more = t(" 외 {count}개", count=len(items) - _MAX_ITEMS) if len(items) > _MAX_ITEMS else ""
    return ", ".join(items[:_MAX_ITEMS]) + more


def _entries(record: Record, section: str) -> list[str]:
    """Return the entries of a record section, with their indented lines joined to them."""
    entries: list[str] = []
    for name, line in record.lines:
        if name != section or line.startswith("#") or line in words().placeholder_lines:
            continue
        if line.startswith("- ") or not entries:
            entries.append(line.removeprefix("- "))
        else:
            entries[-1] += " " + line.strip().removeprefix("- ")
    return entries


def ongoing_records(project: Project) -> list[Record]:
    """Return the ongoing records, then the in-progress fragments of work without one.

    @doc: knowledge/semantic/design/LongRun.md#93-구현
    @doc: knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3
    """
    path = project.doc_path(ONGOING_DOC)
    records = parse_records(path)[0] if path.is_file() else []
    known = {record.id for record in records}
    for fragment in list_fragments(project)[0]:
        if fragment.state == words().running and fragment.id not in known:
            records.append(fragment_record(project, fragment))
    return records


def current_run(project: Project) -> AutonomousRun | None:
    """Return the autonomous run in the run log now, or None when there is no log or no run.

    @doc: knowledge/semantic/design/LongRun.md#93-구현
    @doc: knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3
    """
    path = project.doc_path(RUN_LOG_DOC)
    return parse_run_log(path)[0] if path.is_file() else None


def _branch(root: Path) -> str:
    for args in (("branch", "--show-current"), ("rev-parse", "--short", "HEAD")):
        try:
            done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, encoding="utf-8")
        except OSError:
            return ""
        if done.returncode == 0 and done.stdout.strip():
            return done.stdout.strip() if args[0] == "branch" else t("없음(분리된 HEAD {commit})", commit=done.stdout.strip())
    return ""


def _run_line(project: Project, run: AutonomousRun) -> str:
    table = words()
    line = t("- 자율 실행: {scope}, 상태 {state}", scope=run.fields.get(table.field_scope, t("범위 없음")), state=run.fields.get(table.field_state, t("없음")))
    if run.fields.get(table.field_stop_reason):
        line += t(", 멈춘 이유: {text}", text=_clip(run.fields[table.field_stop_reason]))
    progress = run_progress(project)
    if progress is not None:
        line += t(", 남은 태스크 {listed}", listed=_listed(list(progress.left))) if progress.left else t(", 남은 태스크 없음(마무리할 것)")
    return line


def _work_lines(record: Record) -> list[str]:
    lines = [t("- 진행 중: {text}", text=_clip(record.lines[0][1].removeprefix('## ')))]
    progress = _entries(record, words().section_progress)
    if progress:
        lines.append(t("  - 마지막 진행 기록: {text}", text=_clip(progress[-1])))
    lines += [t("  - 결정: {text}", text=_clip(entry)) for entry in _entries(record, words().section_decisions)[-_MAX_DECISIONS:]]
    return lines


def _open_reviews(project: Project) -> list[str]:
    path = project.doc_path(REVIEW_DOC)
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    source = text.splitlines()
    found = []
    for item in parse_reviews(path, text)[0]:
        if item.status == "x":
            continue
        title = _clip(source[item.line - 1].removeprefix("- [ ] "), _MAX_TITLE)
        stopped = f", {words().stopped}" if item.fields.get(words().stopped) else ""
        found.append(f"{title}({item.fields.get(words().field_task, t('작업 없음'))}{stopped})")
    return found


def ready_tasks(project: Project) -> list[str]:
    """Return the tasks that can start now as "<ID> <title>", or nothing when that cannot be told.

    @doc: knowledge/semantic/design/LongRun.md#93-구현
    """
    out = io.StringIO()
    try:
        command = import_module("projinit.tasks").main
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = command(["--root", str(project.root), "--ready", "--json"])
        if code != 0:
            return []
        return [_clip(f"{item['id']} {item['title']}", _MAX_TITLE) for item in json.loads(out.getvalue())["result"]]
    except (Exception, SystemExit):  # noqa: BLE001 - the next tasks are a hint; the rest must still print
        return []


def handoff_text(project: Project) -> str:
    """Describe the branch, the run, the work in progress, open reviews and the next tasks.

    @doc: knowledge/semantic/design/LongRun.md#91-내용
    """
    lines = [t("맥락 인계(기록에서 계산함):")]
    branch = _branch(project.root)
    if branch:
        lines.append(t("- 브랜치: {branch}", branch=branch))
    run = current_run(project)
    if run is not None:
        lines.append(_run_line(project, run))
    records = ongoing_records(project)
    for record in records[:_MAX_WORKS]:
        lines += _work_lines(record)
    if len(records) > _MAX_WORKS:
        lines.append(t("- 진행 중인 다른 작업: {listed}", listed=_listed([record.id for record in records[_MAX_WORKS:]])))
    if not records:
        lines.append(t("- 진행 중: 없음"))
    for label, items in ((t("미검토 항목"), _open_reviews(project)), (t("다음에 시작할 수 있는 작업"), ready_tasks(project))):
        if items:
            lines.append(f"- {label}: {_listed(items)}")
    return _fit(lines)


def _fit(lines: list[str]) -> str:
    """Join the lines, dropping the last ones when the text is over the limit."""
    text = "\n".join(lines)
    if len(text) <= MAX_CHARS:
        return text
    cut = t("- … 길어서 줄였다. 나머지는 `projinit task show <작업 ID>`와 기록 문서로 본다.")
    kept: list[str] = []
    size = len(cut)
    for line in lines:
        size += len(line) + 1
        if size > MAX_CHARS:
            break
        kept.append(line)
    return "\n".join([*kept, cut])


def handoff_context(project: Project) -> str:
    """Return the handoff for the session start, or an empty string when no work is under way.

    @doc: knowledge/semantic/design/LongRun.md#92-세션-시작-안내에-넣기
    """
    return handoff_text(project) if ongoing_records(project) or current_run(project) is not None else ""


def main(argv: list[str] | None = None) -> int:
    """Print the handoff of a project.

    @doc: knowledge/semantic/design/LongRun.md#93-구현
    """
    parser = argparse.ArgumentParser(prog="projinit handoff", description=t("기록에서 계산한 맥락 인계를 출력한다"))
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    try:
        project = load_project(args.root.resolve())
    except ConfigError as error:
        return report_config_error(error)
    print(handoff_text(project))
    return 0


if __name__ == "__main__":
    sys.exit(main())
