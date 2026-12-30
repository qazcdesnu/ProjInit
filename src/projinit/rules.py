"""The projinit rules command: count how rule sections are used and pick rule candidates for review.

@doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
"""

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

from projinit.check_tasks import (
    DONE_DOC,
    ONGOING_DOC,
    REVIEW_DOC,
    ROADMAP_DOC,
    Record,
    find_done_archives,
    parse_records,
    parse_reviews,
    parse_roadmap,
)
from projinit.config import INDEX_NAME, ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem, display_path, extract_links, resolve_link
from projinit.events import Event, find_event_files, parse_events
from projinit.lang import fill, t, words
from projinit.records import Change, RecordError, apply_change
from projinit.rule_ids import RuleSection, rule_sections
from projinit.signals import REPEAT, Signal, read_signals

# @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
CHECKER_RULES = {
    "check_docs": "DocumentationRule#3",
    "check_pointers": "CodeRule#4",
    "check_tasks": "TaskRule#6",
    "check_hooks": "CommitRule#5",
    "check_commits": "CommitRule#3",
    "check_template": "TaskRule#4.9",
    "check_materials": "MaterialRule#1",
    "check_rules": "DocumentationRule#1",
}
# @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
SIGNAL_RULES = {"stop-limit": "TaskRule#4.11", "auto-reject": "TeamRule#4"}
# @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
REJECT_RULE = "TaskRule#4.14"

_RECENT_MILESTONES = 3
_TASK_RE = re.compile(r"M(\d+)-T\d+")
_TITLE_LIMIT = 60


@dataclass
class RuleUsage:
    """How one rule section was used.

    @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
    """

    id: str
    title: str
    helped: int = 0
    blocked: int = 0
    bypassed: int = 0
    recent: int = 0
    unused: bool = False
    events: list[str] = field(default_factory=list)
    checkers: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class _History:
    sections: dict[str, RuleSection]
    records: list[Record]
    events: list[Event]
    signals: list[Signal]
    since: str | None


def _read_history(project: Project, signals: list[Signal] | None) -> _History:
    records: list[Record] = []
    for path in (project.doc_path(ONGOING_DOC), project.doc_path(DONE_DOC), *find_done_archives(project)):
        if path.is_file():
            records += parse_records(path)[0]
    events = [event for path in find_event_files(project) for event in parse_events(path)[0]]
    roadmap = project.doc_path(ROADMAP_DOC)
    tasks = parse_roadmap(roadmap)[0] if roadmap.is_file() else []
    return _History(
        rule_sections(project),
        records,
        events,
        read_signals(project.root) if signals is None else signals,
        _recent_start(tasks, records),
    )


def _recent_start(tasks: list, records: list[Record]) -> str | None:
    started = sorted(
        {int(match.group(1)) for task in tasks if task.status in ("~", "x") and (match := _TASK_RE.fullmatch(task.id))},
        reverse=True,
    )
    if len(started) < _RECENT_MILESTONES:
        return None
    recent = set(started[:_RECENT_MILESTONES])
    days = [
        record.fields[words().field_started]
        for record in records
        if (match := _TASK_RE.fullmatch(record.id)) and int(match.group(1)) in recent and record.fields.get(words().field_started)
    ]
    return min(days) if days else None


def _linked_rules(path: Path, lines: list[str], anchors: dict[tuple[Path, str], str]) -> list[str]:
    found = []
    for link in extract_links(path, "\n".join(lines)):
        target, anchor = resolve_link(link)
        rule = anchors.get((target, anchor))
        if rule:
            found.append(rule)
    return found


def rule_usage(project: Project, signals: list[Signal] | None = None) -> tuple[list[RuleUsage], str | None]:
    """Count what every rule section helped, blocked and was bypassed for, and mark the unused leaf sections.

    Returns the usage per section in rule ID order and the first day of the last three milestones, or None
    when the project has not started three milestones yet.

    @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
    """
    history = _read_history(project, signals)
    return _usage(history), history.since


def _usage(history: _History) -> list[RuleUsage]:
    usage = {rule: RuleUsage(rule, section.title) for rule, section in history.sections.items()}
    anchors = {(section.path.resolve(), section.anchor): rule for rule, section in history.sections.items()}

    def count(rule: str | None, kind: str, day: str, event: str = "") -> None:
        if rule not in usage:
            return
        entry = usage[rule]
        setattr(entry, kind, getattr(entry, kind) + 1)
        if history.since is not None and day >= history.since:
            entry.recent += 1
        if event and event not in entry.events:
            entry.events.append(event)

    table = words()
    for record in history.records:
        lines = [line for section, line in record.lines if section == table.section_decisions]
        for rule in _linked_rules(record.path, lines, anchors):
            count(rule, "helped", record.fields.get(table.field_started, ""))
    for event in history.events:
        day = event.fields.get(table.field_date, "")
        rule = event.fields.get(table.field_rule)
        if event.kind in (table.kind_accepted, table.kind_user_decision):
            for linked in _linked_rules(event.path, event.lines, anchors):
                count(linked, "helped", day, event.id)
        if rule:
            count(rule, "bypassed" if event.kind == table.kind_user_decision else "helped", day, event.id)
        if event.kind == table.kind_rejected:
            count(REJECT_RULE, "blocked", day, event.id)
    for signal in history.signals:
        if signal.kind == "check-fail":
            count(CHECKER_RULES.get(signal.key.split(":", 1)[0]), "blocked", signal.day)
    for rule, entry in usage.items():
        entry.checkers = checkers_of(rule)
        # A checker runs on every commit and only failures are recorded, so silence there means the rule holds.
        entry.unused = history.since is not None and entry.recent == 0 and history.sections[rule].leaf and not entry.checkers
    return [usage[rule] for rule in sorted(usage, key=_rule_order)]


def checkers_of(rule: str) -> list[str]:
    """Return the checkers that keep a rule section: those of the section itself or of a section above it.

    @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
    """
    return sorted(checker for checker, kept in CHECKER_RULES.items() if rule == kept or rule.startswith(f"{kept}."))


def _rule_order(rule: str) -> tuple[str, tuple[int, ...]]:
    doc, _, number = rule.partition("#")
    return doc, tuple(int(part) for part in number.split("."))


@dataclass(frozen=True)
class Candidate:
    """One rule candidate: what to do to which rule section, and why.

    @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
    """

    kind: str
    target: str
    summary: str
    basis: str
    basis_key: str

    @property
    def title(self) -> str:
        return f"{words().rule_candidate}: {self.target + ' ' if self.target else ''}{self.summary}"

    @property
    def addable(self) -> bool:
        """Whether --add puts the candidate in the review queue; delete candidates are only shown."""
        return self.kind != t("지우기")

    @property
    def other_choice(self) -> str:
        table = words()
        if self.kind == t("지우기"):
            return table.rules_delete_text.format(rule=self.target)
        if self.kind == t("더하기"):
            return table.rules_add
        return table.rules_fix_text.format(rule=self.target) if self.target else table.rules_fix_any


def _short(text: str) -> str:
    return text if len(text) <= _TITLE_LIMIT else text[: _TITLE_LIMIT - 1] + "…"


def _signal_candidate(kind: str, key: str, times: int, sections: dict[str, RuleSection]) -> Candidate:
    basis_key = f"{kind} `{key}`"
    table = words()
    basis = fill(table.rules_times_text, key=basis_key, times=times)
    if kind == "check-fail":
        checker, _, message = key.partition(": ")
        target = CHECKER_RULES.get(checker, "")
        target = target if target in sections else ""
        return Candidate(t("고치기") if target else t("더하기"), target, f"`{_short(message or key)}`", basis, basis_key)
    if kind == "upgrade-fix":
        return Candidate(t("고치기"), "", table.rules_upgrade_fix_text.format(key=_short(key)), basis, basis_key)
    target = SIGNAL_RULES.get(kind, "")
    target = target if target in sections else ""
    summary = table.rules_stop_limit if kind == "stop-limit" else table.rules_auto_reject_text.format(key=_short(key))
    return Candidate(t("고치기"), target, summary, basis, basis_key)


def rule_candidates(project: Project, signals: list[Signal] | None = None) -> list[Candidate]:
    """Pick the rule candidates from repeated signals, repeated rejections, bypassed rules and unused sections.

    @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
    """
    history = _read_history(project, signals)
    counts: dict[tuple[str, str], int] = {}
    for signal in history.signals:
        counts[(signal.kind, signal.key)] = counts.get((signal.kind, signal.key), 0) + 1
    candidates = [
        _signal_candidate(kind, key, times, history.sections)
        for (kind, key), times in sorted(counts.items())
        if times >= REPEAT
    ]
    rejected: dict[tuple[str, str], list[str]] = {}
    table = words()
    for event in history.events:
        if event.kind == table.kind_rejected and event.fields.get(table.field_reject_reason):
            rejected.setdefault((event.fields.get(table.field_task, ""), event.fields[table.field_reject_reason]), []).append(event.id)
    for (work, criterion), ids in sorted(rejected.items()):
        if len(ids) >= 2:
            basis_key = table.rules_reject_key.format(work=work, criterion=criterion)
            basis = fill(table.rules_times_events_text, key=basis_key, times=len(ids), events=", ".join(ids))
            candidates.append(Candidate(t("고치기"), "", table.rules_repeat_text.format(criterion=criterion), basis, basis_key))
    usage = _usage(history)
    for entry in usage:
        if entry.bypassed:
            basis_key = table.rules_bypass_key.format(rule=entry.id)
            basis = fill(table.rules_times_events_text, key=basis_key, times=entry.bypassed, events=", ".join(entry.events))
            candidates.append(Candidate(t("고치기"), entry.id, entry.title, basis, basis_key))
    for entry in usage:
        if entry.unused:
            basis_key = table.rules_unused_key.format(rule=entry.id)
            candidates.append(Candidate(t("지우기"), entry.id, entry.title, table.rules_recent_text.format(key=basis_key), basis_key))
    return candidates


def _review_work(project: Project) -> str | None:
    ongoing = project.doc_path(ONGOING_DOC)
    current = parse_records(ongoing)[0] if ongoing.is_file() else []
    if current:
        return current[0].id
    finished = []
    for path in (project.doc_path(DONE_DOC), *find_done_archives(project)):
        if path.is_file():
            finished += [record for record in parse_records(path)[0] if record.fields.get(words().field_finished)]
    if not finished:
        return None
    return max(finished, key=lambda record: record.fields[words().field_finished]).id


def add_candidates(project: Project, candidates: list[Candidate], today: str) -> Change:
    """Append the fix and add candidates whose basis is not in the review queue yet, as items that keep the rule for now.

    Delete candidates are never appended; they are only shown.

    @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
    """
    path = project.doc_path(REVIEW_DOC)
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    items = parse_reviews(path, text)[0] if text else []
    table = words()
    bases = [item.fields.get(table.field_basis, "") for item in items]
    new = []
    for candidate in candidates:
        if candidate.addable and not any(candidate.basis_key in basis for basis in bases):
            new.append(candidate)
            bases.append(candidate.basis)
    if not new:
        return Change({}, "")
    work = _review_work(project)
    if work is None:
        raise RecordError([Problem(path, 1, t("규칙 후보를 걸 작업이 없음: 진행 중이거나 끝난 작업 기록이 있어야 함"))])
    number = max((int(item.id[1:]) for item in items), default=0)
    lines = text.rstrip("\n").splitlines() if text else _new_review_doc(project, path)
    ids = []
    for candidate in new:
        number += 1
        ids.append(f"R{number}")
        lines += [
            f"- [ ] R{number} {candidate.title}",
            f"  - {table.field_task}: {work}",
            f"  - {table.field_registered}: {today}",
            f"  - {table.field_provisional}: {table.rules_kept}",
            f"  - {table.field_alternatives}: {candidate.other_choice}",
            f"  - {table.field_why_deferred}: {table.rules_why}",
            f"  - {table.field_basis}: {candidate.basis}",
        ]
    return Change({path: "\n".join(lines) + "\n"}, ", ".join(ids))


def _new_review_doc(project: Project, path: Path) -> list[str]:
    rule = Path(os.path.relpath(project.doc_path("TaskRule.md"), path.parent)).as_posix()
    index = Path(os.path.relpath(project.doc_path(INDEX_NAME), path.parent)).as_posix()
    return [words().review_title, "", words().review_intro.format(rule=rule, index=index)]


def _parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", type=Path, default=Path("."))
    common.add_argument("--json", action="store_true", help=t("기계가 읽는 JSON으로 출력"))
    parser = argparse.ArgumentParser(prog="projinit rules", description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("usage", parents=[common], help=t("규칙 절마다 도운 일, 막은 일, 우회를 센다"))
    candidates = commands.add_parser("candidates", parents=[common], help=t("신호와 쓰임에서 규칙 후보를 고른다"))
    candidates.add_argument("--add", action="store_true", help=t("아직 없는 후보를 검토 대기 목록에 올린다"))
    candidates.add_argument("--date", default=None, help=t("등록일(YYYY-MM-DD), 기본은 오늘"))
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run projinit rules usage or candidates and print the result; return the exit code.

    @doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보
    """
    args = _parser().parse_args(argv)
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    if args.command == "usage":
        usage, since = rule_usage(project)
        shown = [entry for entry in usage if entry.helped or entry.blocked or entry.bypassed or entry.unused or entry.checkers]
        if args.json:
            print(json.dumps({"since": since, "rules": [asdict(entry) for entry in usage]}, ensure_ascii=False))
            return 0
        print(t("최근 세 마일스톤: {since}부터", since=since) if since else t("최근 세 마일스톤: 시작한 마일스톤이 셋보다 적어 지울 후보를 내지 않는다"))
        for entry in shown:
            mark = (t(" (검사기: {checkers})", checkers=', '.join(entry.checkers)) if entry.checkers else "") + (t(" (지울 후보)") if entry.unused else "")
            print(t("{id} {title}: 도운 일 {helped}, 막은 일 {blocked}, 우회 {bypassed}{mark}", id=entry.id, title=entry.title, helped=entry.helped, blocked=entry.blocked, bypassed=entry.bypassed, mark=mark))
        if not shown:
            print(t("쓰임이 있는 규칙 절이 없다"))
        return 0
    candidates = rule_candidates(project)
    if not args.add:
        if args.json:
            print(json.dumps([{**asdict(item), "title": item.title, "addable": item.addable} for item in candidates], ensure_ascii=False))
            return 0
        for item in candidates:
            print(t("{kind}: {title} (근거: {basis})", kind=item.kind, title=item.title, basis=item.basis) + ("" if item.addable else " (" + t("올리지 않음: 보고 고른 것만 손으로 올린다") + ")"))
        if not candidates:
            print(t("규칙 후보 없음"))
        return 0
    today = args.date or date.today().isoformat()
    try:
        change = add_candidates(project, candidates, today)
        changed = apply_change(project, change) if change.files else []
    except RecordError as error:
        if args.json:
            problems = [{"path": display_path(problem.path, root), "line": problem.line, "message": problem.message} for problem in error.problems]
            print(json.dumps({"ok": False, "problems": problems}, ensure_ascii=False))
        else:
            for problem in error.problems:
                print(problem.format(root))
            print(t("rules: 쓰지 않았다"))
        return 1
    if args.json:
        print(json.dumps({"ok": True, "result": {"id": change.id, "changed": changed}}, ensure_ascii=False))
    elif change.id:
        print(f"{change.id}: {', '.join(changed)}")
    else:
        print(t("새로 올릴 규칙 후보 없음"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
