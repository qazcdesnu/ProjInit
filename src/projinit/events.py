"""Event records: interactions between the user, the lead and workers, one document per milestone.

@doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
"""

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from projinit.config import Project
from projinit.doclib import Problem, iter_prose_lines
from projinit.lang import t, words
from projinit.rule_ids import RuleSection, rule_id_format, rule_problem

# @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
EVENTS_GLOB = "Events-M*.md"

_EVENT_RE = re.compile(r"^- E(\d+) ([^:]+): \S")
_DETAIL_RE = re.compile(r"^\s+- ([^:]+):\s*(.*)$")
_NAME_RE = re.compile(r"Events-M(\d+)\.md")
_ACTORS_RE = re.compile(r"^\S.*\S? → \S.*$")
_LINK_TARGET_RE = re.compile(r"(?<!!)(\[[^\]]*\])\([^)\s]+(?:\s+\"[^\"]*\")?\)")
_TASK_ID_RE = re.compile(r"M(\d+)-T\d+")


@dataclass
class Event:
    """One event of an event record.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    """

    number: int
    kind: str
    path: Path
    line: int
    fields: dict[str, str] = field(default_factory=dict)
    lines: list[str] = field(default_factory=list)

    @property
    def id(self) -> str:
        return f"E{self.number}"


def parse_events(path: Path, text: str | None = None) -> tuple[list[Event], list[Problem]]:
    """Read the events of one event record and report malformed event lines.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    """
    events: list[Event] = []
    problems = []
    source = path.read_text(encoding="utf-8") if text is None else text
    for number, line in iter_prose_lines(source):
        line = line.rstrip()
        if line.startswith("- "):
            match = _EVENT_RE.match(line)
            if not match:
                problems.append(Problem(path, number, t("사건 줄 형식 오류: '- E<n> <종류>: <요약>'이어야 함")))
                continue
            events.append(Event(int(match.group(1)), match.group(2).strip(), path, number, lines=[line]))
            continue
        detail = _DETAIL_RE.match(line)
        if detail and events:
            events[-1].fields[detail.group(1).strip()] = detail.group(2).strip()
            events[-1].lines.append(line)
    return events, problems


def find_event_files(project: Project) -> list[Path]:
    """Return the event records next to the done document.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    """
    return sorted(project.doc_path("Done.md").parent.glob(EVENTS_GLOB))


def check_events(
    files: dict[Path, list[Event]],
    known: set[str],
    milestones: set[int],
    frozen: dict[Path, set[str]] | None = None,
    rules: dict[str, RuleSection] | None = None,
) -> list[Problem]:
    """Report bad names, kinds, fields and numbering across the event records.

    The fields of events whose line is in frozen for their document are not checked. A rule field is
    checked against rules, the numbered sections of the rule documents, when they are given.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    @doc: knowledge/semantic/design/Learning.md#105-사건과-검토-대기-목록
    """
    problems = []
    seen: dict[int, Event] = {}
    for path, events in files.items():
        name = _NAME_RE.fullmatch(path.name)
        if name is None:
            problems.append(Problem(path, 1, t("사건 기록 이름은 'Events-M<n>.md'여야 함")))
        elif int(name.group(1)) not in milestones:
            problems.append(Problem(path, 1, t("로드맵에 없는 마일스톤 M{number}의 사건 기록", number=name.group(1))))
        previous = 0
        kept = (frozen or {}).get(path, set())
        current = path.read_text(encoding="utf-8").splitlines() if kept and path.is_file() else []
        for event in events:
            if not (0 < event.line <= len(current) and current[event.line - 1].rstrip() in kept):
                problems += _check_event(event, known, rules)
            if event.number in seen:
                problems.append(Problem(path, event.line, t("{id}: 사건 번호가 두 번 쓰임", id=event.id)))
            seen.setdefault(event.number, event)
            if event.number <= previous:
                problems.append(Problem(path, event.line, t("{id}: 문서 안에서 사건 번호가 늘어나는 차례가 아님", id=event.id)))
            previous = event.number
    missing = [number for number in range(1, max(seen, default=0) + 1) if number not in seen]
    if missing:
        last = seen[max(seen)]
        problems.append(Problem(last.path, last.line, t("빠진 사건 번호: E{missing}", missing=missing[0]) + (t(" 외 {count}개", count=len(missing) - 1) if len(missing) > 1 else "")))
    return problems


def _check_event(event: Event, known: set[str], rules: dict[str, RuleSection] | None = None) -> list[Problem]:
    problems = []

    def report(message: str) -> None:
        problems.append(Problem(event.path, event.line, f"{event.id}: {message}"))

    table = words()
    if event.kind not in table.event_kinds:
        report(t("모르는 사건 종류: {kind} ({event_kinds} 중 하나)", kind=event.kind, event_kinds=", ".join(table.event_kinds)))
    for name in (table.field_date, table.field_task, table.field_parties):
        if not event.fields.get(name):
            report(t("'{name}' 필드 없음", name=name))
    day = event.fields.get(table.field_date)
    if day:
        try:
            date.fromisoformat(day)
        except ValueError:
            report(t("날짜 형식 오류: {day}", day=day))
    work = event.fields.get(table.field_task)
    if work and work not in known:
        report(t("로드맵·이슈에 없는 작업: {work}", work=work))
    actors = event.fields.get(table.field_parties)
    if actors and not _ACTORS_RE.match(actors):
        report(t("{field} 형식 오류: '<누가> → <누구에게>'여야 함", field=table.field_parties))
    rule = event.fields.get(table.field_rule)
    if rule is not None:
        problem = rule_problem(rule, rules if rules is not None else {}) if rules is not None or not rule_id_format(rule) else None
        if problem:
            report(problem)
    if event.kind == table.kind_rejected:
        criterion = event.fields.get(table.field_reject_reason)
        if not criterion:
            report(t("{kind}에 '{field}' 필드 없음", kind=table.kind_rejected, field=table.field_reject_reason))
        elif criterion not in table.reject_criteria and criterion not in table.legacy_reject_criteria:
            report(t("모르는 {field}: {criterion} ({criteria} 중 하나)", field=table.field_reject_reason, criterion=criterion, criteria=", ".join(table.reject_criteria)))
        if not event.fields.get(table.field_to_fix):
            report(t("{kind}에 '{field}' 필드 없음", kind=table.kind_rejected, field=table.field_to_fix))
    return problems


def event_milestone(work_id: str, current: set[int]) -> int | None:
    """Return the milestone whose event record an event of a work item goes in, or None when there is none.

    A roadmap task of a milestone after the ones in progress names its own milestone: its first task has not started yet.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    """
    task = _TASK_ID_RE.fullmatch(work_id.strip())
    if task and (not current or int(task.group(1)) > max(current)):
        return int(task.group(1))
    return max(current) if current else None


def check_event_placement(files: dict[Path, list[Event]], head_ids: set[str], current: set[int]) -> list[Problem]:
    """Report new events that are not in the record of a milestone in progress.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    """
    if not current:
        return []
    allowed = t(" 또는 ").join(f"Events-M{milestone}.md" for milestone in sorted(current))
    problems = []
    for path, events in files.items():
        name = _NAME_RE.fullmatch(path.name)
        if name and int(name.group(1)) in current:
            continue
        for event in events:
            if event.id in head_ids:
                continue
            if name and event_milestone(event.fields.get(words().field_task, ""), current) == int(name.group(1)):
                continue
            problems.append(Problem(path, event.line, t("{id}: 새 사건은 진행 중인 마일스톤의 사건 기록({allowed})에 적어야 함", id=event.id, allowed=allowed)))
    return problems


def check_event_preservation(files: dict[Path, list[Event]], head_texts: dict[Path, str]) -> list[Problem]:
    """Report events of the last commit that are gone or lost lines.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    """
    problems = []
    for path, text in head_texts.items():
        current = {event.id: event for event in files.get(path, [])}
        for old in parse_events(path, text)[0]:
            now = current.get(old.id)
            if now is None:
                problems.append(Problem(path, 1, t("{id}: 마지막 커밋에 있던 사건이 이 문서에서 사라짐", id=old.id)))
                continue
            present = {_without_link_targets(line) for line in now.lines}
            missing = [line for line in old.lines if _without_link_targets(line) not in present]
            if missing:
                problems.append(Problem(path, now.line, t("{id}: 사건에서 지워지거나 바뀐 줄 {count}개, 예: {detail}", id=old.id, count=len(missing), detail=missing[0].strip())))
    return problems


def _without_link_targets(line: str) -> str:
    return _LINK_TARGET_RE.sub(r"\1", line)
