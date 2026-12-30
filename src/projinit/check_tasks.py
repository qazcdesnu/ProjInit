"""Verify that roadmap, issue, ongoing and done documents agree by work ID.

@doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
"""

import argparse
import os
import re
import subprocess
import sys
from collections import deque
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path

from projinit.board import BOARD_DOC, check_board, parse_board
from projinit.config import ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem, iter_prose_lines, strip_inline_code, problem_count
from projinit.events import (
    EVENTS_GLOB,
    Event,
    check_event_placement,
    check_event_preservation,
    check_events,
    find_event_files,
    parse_events,
)
from projinit.fragments import Fragment, fragment_path, fragments_dir, list_fragments, parse_fragment
from projinit.facts import check_fact_citations, FACTS_DOC, check_fact_preservation, check_facts, parse_facts
from projinit.lang import t, words
from projinit.migrate import OLD_DOCS, old_doc_path
from projinit.rule_ids import rule_sections

# @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
ROADMAP_DOC = "Roadmap.md"
# @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
ISSUE_DOC = "Issue.md"
# @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
ONGOING_DOC = "Ongoing.md"
# @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
DONE_DOC = "Done.md"
# @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
DONE_ARCHIVE_GLOB = "Done-M*.md"
# @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
REVIEW_DOC = "ReviewQueue.md"
# @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
RUN_LOG_DOC = "AutonomousRunLog.md"

_ID = r"M\d+-T\d+|[IH]\d+"
_ID_RE = re.compile(rf"(?:{_ID})")
# ASCII-only boundaries so that IDs followed by Korean particles ("M0-T6으로") still match.
_ID_REF_RE = re.compile(rf"(?<![0-9A-Za-z-])({_ID})(?![0-9A-Za-z-])")
_MILESTONE_RE = re.compile(r"^## M(\d+) \S")
_TASK_RE = re.compile(r"^- \[([ ~x])\] (M(\d+)-T(\d+)) \S")
_ISSUE_RE = re.compile(r"^- \[([ ~x])\] (([IH])(\d+)) \S")
_DETAIL_RE = re.compile(r"^\s+- ([^:]+):\s*(.*)$")
_RECORD_RE = re.compile(rf"^## ({_ID}) \S")
_FIELD_RE = re.compile(r"^- ([^:]+): (.*)$")
_SECTION_RE = re.compile(r"^### (.+?)\s*$")
_CODE_SPAN_RE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
_ARCHIVE_NAME_RE = re.compile(r"Done-M(\d+)\.md")
_TASK_ID_RE = re.compile(r"M(\d+)-T\d+")
# Link targets may follow a reorganized document; the text around them is what a record preserves.
_LINK_TARGET_RE = re.compile(r"(?<!!)(\[[^\]]*\])\([^)\s]+(?:\s+\"[^\"]*\")?\)")
_REVIEW_RE = re.compile(r"^- \[([ x])\] R(\d+) \S")
_REVIEW_REF_RE = re.compile(r"(?<![0-9A-Za-z-])(R\d+)(?![0-9A-Za-z-])")
_EVENT_REF_RE = re.compile(r"(?<![0-9A-Za-z-])(E\d+)(?![0-9A-Za-z-])")
_RUN_RANGE_RE = re.compile(r"^(M\d+-T\d+) ~ (M\d+-T\d+|M\d+)$")
_STATUS_LABELS = {" ": "[ ]", "~": "[~]", "x": "[x]"}


def _code_fields() -> dict[str, str]:
    """Return the WorkItem attribute by field name, for the fields whose values are inline code."""
    return {words().field_write_scope: "write_scope", words().field_done_when: "done_criteria"}


def _append_only_sections() -> tuple[str, str]:
    return (words().section_progress, words().section_decisions)


def _review_result_re() -> re.Pattern[str]:
    table = words()
    results = "|".join(re.escape(word) for word in (table.review_approved, table.decision))
    return re.compile(rf"^(\d{{4}}-\d{{2}}-\d{{2}}) ({results}|{re.escape(table.review_changed)}, ({_ID}))$")


@dataclass(frozen=True)
class WorkItem:
    """A roadmap task or an issue with its status.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    @doc: knowledge/semantic/design/Tasks.md#1-필드-읽기와-검사
    """

    id: str
    status: str
    path: Path
    line: int
    link: str | None = None
    light: str | None = None
    finished: str | None = None
    title: str = ""
    depends_on: tuple[str, ...] = ()
    write_scope: tuple[str, ...] = ()
    done_criteria: tuple[str, ...] = ()


@dataclass
class Record:
    """An entry of the ongoing or done document.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """

    id: str
    path: Path
    line: int
    fields: dict[str, str] = field(default_factory=dict)
    sections: set[str] = field(default_factory=set)
    lines: list[tuple[str, str]] = field(default_factory=list)


@dataclass(frozen=True)
class ReviewItem:
    """One item of the review queue: a decision left for the user to review.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """

    id: str
    status: str
    path: Path
    line: int
    fields: dict[str, str] = field(default_factory=dict)


def parse_reviews(path: Path, text: str | None = None) -> tuple[list[ReviewItem], list[Problem]]:
    """Read review queue items with their fields and report format and numbering problems.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    items: list[ReviewItem] = []
    problems = []
    numbers: dict[str, int] = {}
    for number, line in _read_lines(path, text):
        if line.startswith("- ["):
            match = _REVIEW_RE.match(line)
            if not match:
                problems.append(Problem(path, number, t("검토 항목 줄 형식 오류: '- [ ] R<n> <제목>' 또는 '- [x] R<n> <제목>'이어야 함")))
                continue
            items.append(ReviewItem(f"R{match.group(2)}", match.group(1), path, number))
            expected = _expect_next(numbers, "R", int(match.group(2)), first=1)
            if expected is not None:
                problems.append(Problem(path, number, t("검토 항목 번호 차례 오류: R{expected}이어야 함", expected=expected)))
            continue
        match = _DETAIL_RE.match(line)
        if match and items:
            items[-1].fields[match.group(1).strip()] = match.group(2).strip()
    return items, problems


def check_reviews(reviews: list[ReviewItem], statuses: dict[str, str]) -> list[Problem]:
    """Report review items with missing or wrong fields, unknown work, or stopped work that started.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    problems = []
    table = words()
    result_re = _review_result_re()
    for item in reviews:
        def report(text: str) -> None:
            problems.append(Problem(item.path, item.line, f"{item.id}: {text}"))

        work = item.fields.get(table.field_task, "")
        if not work:
            report(t("{field} 필드 없음", field=table.field_task))
        elif work not in statuses:
            report(t("로드맵·이슈에 없는 작업: {work}", work=work))
        registered = item.fields.get(table.field_registered, "")
        if not registered:
            report(t("{field} 필드 없음", field=table.field_registered))
        elif _parse_date(registered) is None:
            report(t("{field} 형식 오류: {value}", field=table.field_registered, value=registered))
        has_decision, has_stop = bool(item.fields.get(table.field_provisional)), bool(item.fields.get(table.stopped))
        if has_decision == has_stop:
            report(t("{provisional}과 {stopped} 중 하나만 있어야 함", provisional=table.field_provisional, stopped=table.stopped))
        result = item.fields.get(table.field_review)
        decided = item.fields.get(table.decision)
        if item.status == "x":
            match = result_re.match(result or "")
            if not match or _parse_date(match.group(1)) is None:
                report(
                    t(
                        "검토됨([x])이면 '{review}: <날짜> {approved}', '{review}: <날짜> {changed}, <이슈 ID>', '{review}: <날짜> {decision}' 중 하나가 있어야 함",
                        review=table.field_review,
                        approved=table.review_approved,
                        changed=table.review_changed,
                        decision=table.decision,
                    )
                )
            elif has_stop and not has_decision and (match.group(2) != table.decision or not decided):
                report(t("{stopped} 항목의 {review}는 '{review}: <날짜> {decision}'과 고른 안을 적은 {decision} 필드여야 함", stopped=table.stopped, review=table.field_review, decision=table.decision))
            elif has_decision and not has_stop and match.group(2) == table.decision:
                report(t("{provisional} 항목의 {review}는 {approved}이나 {changed}이어야 함", provisional=table.field_provisional, review=table.field_review, approved=table.review_approved, changed=table.review_changed))
            elif match.group(3) and match.group(3) not in statuses:
                report(t("로드맵·이슈에 없는 작업: {id}", id=match.group(3)))
        else:
            if result is not None or decided is not None:
                report(t("검토 대기([ ])인데 {review}나 {decision} 필드가 있음", review=table.field_review, decision=table.decision))
            if has_stop and not has_decision and statuses.get(work) in ("~", "x"):
                report(t("멈춘 결정을 검토하기 전에 작업 {work}을(를) 시작함", work=work))
    return problems


def check_review_preservation(project: Project, path: Path, reviews: list[ReviewItem]) -> list[Problem]:
    """Report review items of the last commit that are gone from the review queue.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    text = _head_text(project, path)
    if text is None:
        return []
    current = {item.id for item in reviews}
    return [
        Problem(path, 1, t("마지막 커밋에 있던 검토 항목이 사라짐: {id}", id=item.id))
        for item in parse_reviews(path, text)[0]
        if item.id not in current
    ]


@dataclass(frozen=True)
class AutonomousRun:
    """The current run of the autonomous run log: its range and state.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """

    path: Path
    line: int
    start: str
    end: str
    fields: dict[str, str] = field(default_factory=dict)


def parse_run_log(path: Path) -> tuple[AutonomousRun | None, list[Problem]]:
    """Read the current run of the autonomous run log, or None when there is no run.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    heading = None
    body: list[str] = []
    fields: dict[str, str] = {}
    for number, line in _read_lines(path):
        if line.startswith("## "):
            if heading is not None:
                break
            if line.strip() == f"## {words().section_current_run}":
                heading = number
            continue
        if heading is None or not line.strip():
            continue
        body.append(line.strip())
        match = _DETAIL_RE.match(" " + line)
        if match and line.startswith("- "):
            fields[match.group(1).strip()] = match.group(2).strip()
    if heading is None:
        return None, [Problem(path, 1, t("'## {section}' 절 없음", section=words().section_current_run))]
    if body == [words().none]:
        return None, []
    match = _RUN_RANGE_RE.match(fields.get(words().field_scope, ""))
    start, end = (match.group(1), match.group(2)) if match else ("", "")
    return AutonomousRun(path, heading, start, end, fields), []


def run_tasks(run: AutonomousRun, tasks: list[WorkItem]) -> list[WorkItem] | None:
    """Return the roadmap tasks in the range of a run, or None when the range does not resolve.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    ids = [task.id for task in tasks]
    if run.start not in ids:
        return None
    if "-T" in run.end:
        if run.end not in ids:
            return None
        last = ids.index(run.end)
    else:
        members = [index for index, task_id in enumerate(ids) if task_id.startswith(f"{run.end}-T")]
        if not members:
            return None
        last = members[-1]
    first = ids.index(run.start)
    return tasks[first : last + 1] if first <= last else None


def check_run(run: AutonomousRun, tasks: list[WorkItem]) -> list[Problem]:
    """Report a current run with a wrong range, date, state or a missing stop reason.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    problems = []

    def report(text: str) -> None:
        problems.append(Problem(run.path, run.line, f"{words().section_current_run}: {text}"))

    table = words()
    span = run.fields.get(table.field_scope)
    if not span:
        report(t("{field} 필드 없음", field=table.field_scope))
    elif not run.start:
        report(t("{field} 형식 오류: '<시작 태스크 ID> ~ <끝 태스크 ID 또는 마일스톤 ID>'이어야 함: {span}", field=table.field_scope, span=span))
    elif run_tasks(run, tasks) is None:
        report(t("{field}가 로드맵에 없거나 시작이 끝보다 뒤임: {span}", field=table.field_scope, span=span))
    started = run.fields.get(table.field_started)
    if not started:
        report(t("{field} 필드 없음", field=table.field_started))
    elif _parse_date(started) is None:
        report(t("{field} 형식 오류: {value}", field=table.field_started, value=started))
    state = run.fields.get(table.field_state)
    if state not in table.run_states:
        report(t("{field}는 {states} 중 하나여야 함: {value}", field=table.field_state, states=", ".join(table.run_states), value=state or t("없음")))
    elif state == table.stopped and not run.fields.get(table.field_stop_reason):
        report(t("{field}가 {stopped}이면 {reason} 필드가 있어야 함", field=table.field_state, stopped=table.stopped, reason=table.field_stop_reason))
    return problems


def _read_lines(path: Path, text: str | None = None) -> list[tuple[int, str]]:
    return list(iter_prose_lines(path.read_text(encoding="utf-8") if text is None else text))


def _expect_next(numbers: dict[str, int], key: str, actual: int, first: int) -> int | None:
    """Record the number for a sequence and return the expected one if it is out of order."""
    expected = numbers.get(key, first - 1) + 1
    numbers[key] = actual
    return expected if actual != expected else None


def _split_codes(value: str) -> tuple[str, ...] | None:
    """Return the inline code spans of a comma separated list, or None when anything else is in it."""
    codes = tuple(match.group(2).strip() for match in _CODE_SPAN_RE.finditer(value))
    rest = _CODE_SPAN_RE.sub("\0", value)
    if not all(codes) or any(part.strip() != "\0" for part in rest.split(",")):
        return None
    return codes


def _read_work_field(item: WorkItem, name: str, value: str, number: int) -> tuple[WorkItem, list[Problem]]:
    """Add a dependency, write scope or done criterion line to an item; other fields leave it as it is."""
    if name == words().field_depends:
        ids = tuple(part.strip() for part in value.split(","))
        wrong = [part for part in ids if not _ID_RE.fullmatch(part)]
        if wrong:
            return item, [Problem(item.path, number, t("{id}: {field}은 쉼표로 나눈 작업 ID여야 함: {value}", id=item.id, field=name, value=value or t("(빈 값)")))]
        return replace(item, depends_on=tuple(dict.fromkeys(item.depends_on + ids))), []
    code_fields = _code_fields()
    if name in code_fields:
        codes = _split_codes(value)
        if codes is None:
            return item, [Problem(item.path, number, t("{id}: {name} 값은 쉼표로 나눈 인라인 코드여야 함: {value}", id=item.id, name=name, value=value or t("(빈 값)")))]
        attribute = code_fields[name]
        return replace(item, **{attribute: tuple(dict.fromkeys(getattr(item, attribute) + codes))}), []
    return item, []


def check_dependencies(items: list[WorkItem]) -> list[Problem]:
    """Report dependencies on unknown work, on the work itself and in a cycle.

    @doc: knowledge/semantic/design/Tasks.md#1-필드-읽기와-검사
    """
    problems = []
    by_id = {item.id: item for item in items}
    edges: dict[str, list[str]] = {}
    for item in by_id.values():
        for target in item.depends_on:
            if target == item.id:
                problems.append(Problem(item.path, item.line, t("{id}: 자기 자신에 의존함", id=item.id)))
            elif target not in by_id:
                problems.append(Problem(item.path, item.line, t("{id}: 로드맵·이슈에 없는 의존 작업: {target}", id=item.id, target=target)))
        # A linked issue closes with its task, so it waits for that task too.
        targets = dict.fromkeys([*item.depends_on, *([item.link] if item.link else [])])
        edges[item.id] = [target for target in targets if target != item.id and target in by_id]
    reported: set[str] = set()
    for item in by_id.values():
        cycle = None if item.id in reported else _find_cycle(item.id, edges)
        if cycle is None or not any(target in by_id[source].depends_on for source, target in zip(cycle, cycle[1:])):
            continue
        reported.update(cycle)
        problems.append(Problem(item.path, item.line, t("{id}: 순환 의존: {cycle}", id=item.id, cycle=" → ".join(cycle))))
    return problems


def _find_cycle(start: str, edges: dict[str, list[str]]) -> list[str] | None:
    """Return the shortest path from a work ID back to itself, or None."""
    came_from: dict[str, str] = {}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for target in edges[current]:
            if target == start:
                path = [start, current]
                while path[-1] != start:
                    path.append(came_from[path[-1]])
                return path[::-1]
            if target not in came_from:
                came_from[target] = current
                queue.append(target)
    return None


def parse_roadmap(path: Path) -> tuple[list[WorkItem], list[Problem]]:
    """Read roadmap tasks and report format and numbering problems.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    @doc: knowledge/semantic/design/Tasks.md#1-필드-읽기와-검사
    """
    items, problems = [], []
    numbers: dict[str, int] = {}
    milestone = None
    in_task = False
    for number, line in _read_lines(path):
        if line.startswith("## "):
            in_task = False
            match = _MILESTONE_RE.match(line)
            if not match:
                problems.append(Problem(path, number, t("마일스톤 제목 형식 오류: '## M<n> <이름>'이어야 함")))
                continue
            milestone = int(match.group(1))
            expected = _expect_next(numbers, "M", milestone, first=0)
            if expected is not None:
                problems.append(Problem(path, number, t("마일스톤 번호 차례 오류: M{expected}이어야 함", expected=expected)))
        elif line.startswith("- ["):
            match = _TASK_RE.match(line)
            in_task = match is not None
            if not match:
                problems.append(Problem(path, number, t("태스크 줄 형식 오류: '- [ ] M<n>-T<m> <설명>'이어야 함")))
                continue
            status, task_id = match.group(1), match.group(2)
            task_milestone, task_number = int(match.group(3)), int(match.group(4))
            items.append(WorkItem(task_id, status, path, number, title=line[match.end() - 1 :].strip()))
            if task_milestone != milestone:
                problems.append(Problem(path, number, t("{task_id}가 M{task_milestone} 마일스톤 아래에 있지 않음", task_id=task_id, task_milestone=task_milestone)))
                continue
            expected = _expect_next(numbers, f"M{milestone}", task_number, first=1)
            if expected is not None:
                problems.append(
                    Problem(path, number, t("태스크 번호 차례 오류: M{milestone}-T{expected}이어야 함", milestone=milestone, expected=expected))
                )
        elif in_task and (match := _DETAIL_RE.match(line)):
            items[-1], field_problems = _read_work_field(items[-1], match.group(1).strip(), match.group(2).strip(), number)
            problems += field_problems
    return items, problems


def parse_issues(path: Path) -> tuple[list[WorkItem], list[Problem]]:
    """Read issues with their detail fields and report format and numbering problems.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    @doc: knowledge/semantic/design/Tasks.md#1-필드-읽기와-검사
    """
    items, problems = [], []
    numbers: dict[str, int] = {}
    table = words()
    for number, line in _read_lines(path):
        if line.startswith("- ["):
            match = _ISSUE_RE.match(line)
            if not match:
                problems.append(Problem(path, number, t("이슈 줄 형식 오류: '- [ ] I<n> <제목>' 또는 H<n>이어야 함")))
                continue
            prefix, issue_number = match.group(3), int(match.group(4))
            items.append(WorkItem(match.group(2), match.group(1), path, number, title=line[match.end() - 1 :].strip()))
            expected = _expect_next(numbers, prefix, issue_number, first=1)
            if expected is not None:
                problems.append(Problem(path, number, t("이슈 번호 차례 오류: {prefix}{expected}이어야 함", prefix=prefix, expected=expected)))
            continue
        match = _DETAIL_RE.match(line)
        if not match or not items:
            continue
        name, value = match.group(1).strip(), match.group(2).strip()
        if name == table.field_linked_task:
            if not _ID_RE.fullmatch(value):
                problems.append(Problem(path, number, t("연결 작업이 작업 ID가 아님: {value}", value=value)))
                continue
            items[-1] = replace(items[-1], link=value)
        elif name == table.field_light:
            items[-1] = replace(items[-1], light=value)
        elif name == table.field_finished:
            items[-1] = replace(items[-1], finished=value)
        else:
            items[-1], field_problems = _read_work_field(items[-1], name, value, number)
            problems += field_problems
    return items, problems


def parse_records(path: Path, text: str | None = None) -> tuple[list[Record], list[Problem]]:
    """Read ongoing or done records, from the given text if any, and report malformed or duplicate headings.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    records: list[Record] = []
    problems = []
    seen: set[str] = set()
    current = None
    section = ""
    for number, line in _read_lines(path, text):
        if line.startswith("## "):
            match = _RECORD_RE.match(line)
            current = None
            if not match:
                problems.append(Problem(path, number, t("기록 제목 형식 오류: '## <작업 ID> <제목>'이어야 함")))
                continue
            if match.group(1) in seen:
                problems.append(Problem(path, number, t("중복 기록: {id}", id=match.group(1))))
                continue
            seen.add(match.group(1))
            current = Record(match.group(1), path, number)
            current.lines.append(("", line.rstrip()))
            section = ""
            records.append(current)
        elif current is not None:
            if line.strip():
                current.lines.append((section, line.rstrip()))
            heading = _SECTION_RE.match(line)
            if heading:
                section = heading.group(1)
                current.sections.add(section)
                continue
            field_match = _FIELD_RE.match(line)
            if field_match and not current.sections:
                current.fields[field_match.group(1).strip()] = field_match.group(2).strip()
    return records, problems


def check_states(items: list[WorkItem], ongoing: list[Record], done: list[Record]) -> list[Problem]:
    """Report status marks that disagree with ongoing and done records.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    problems = []
    by_id: dict[str, WorkItem] = {}
    for item in items:
        if item.id in by_id:
            problems.append(Problem(item.path, item.line, t("중복 작업 ID: {id}", id=item.id)))
        else:
            by_id[item.id] = item
    ongoing_ids = {record.id for record in ongoing}
    done_ids = {record.id for record in done}
    for item in by_id.values():
        has_ongoing, has_done = item.id in ongoing_ids, item.id in done_ids
        if item.light is not None:
            problems.extend(_check_light(item, has_ongoing or has_done))
            continue
        if item.link is not None:
            problems.extend(_check_linked(item, by_id, has_ongoing or has_done))
            continue
        label = _STATUS_LABELS[item.status]
        if has_ongoing != (item.status == "~"):
            if has_ongoing:
                message = t("{id}: 상태 {label}인데 진행 중 기록 있음", id=item.id, label=label)
            else:
                message = t("{id}: 상태 {label}인데 진행 중 기록 없음", id=item.id, label=label)
            problems.append(Problem(item.path, item.line, message))
        if has_done != (item.status == "x"):
            if has_done:
                message = t("{id}: 상태 {label}인데 완료 기록 있음", id=item.id, label=label)
            else:
                message = t("{id}: 상태 {label}인데 완료 기록 없음", id=item.id, label=label)
            problems.append(Problem(item.path, item.line, message))
    for record in ongoing + done:
        if record.id not in by_id:
            problems.append(Problem(record.path, record.line, t("로드맵·이슈에 없는 작업의 기록: {id}", id=record.id)))
    return problems


def _check_light(item: WorkItem, has_record: bool) -> list[Problem]:
    problems = []
    if not item.light:
        problems.append(Problem(item.path, item.line, t("{id}: 경량 결과가 비어 있음", id=item.id)))
    if item.status == "~":
        problems.append(Problem(item.path, item.line, t("{id}: 경량 이슈는 [~] 상태를 쓰지 않음", id=item.id)))
    if has_record:
        problems.append(Problem(item.path, item.line, t("{id}: 경량 이슈는 진행 중·완료 기록을 두지 않음", id=item.id)))
    if item.link is not None:
        problems.append(Problem(item.path, item.line, t("{id}: 경량 이슈는 연결 작업을 두지 않음", id=item.id)))
    if item.status == "x" and item.finished is None:
        problems.append(Problem(item.path, item.line, t("{id}: 완료한 경량 이슈에 '{field}' 없음", id=item.id, field=words().field_finished)))
    elif item.finished is not None and _parse_date(item.finished) is None:
        problems.append(Problem(item.path, item.line, t("{id}: '{field}' 날짜 형식 오류: {value}", id=item.id, field=words().field_finished, value=item.finished)))
    return problems


def _check_linked(item: WorkItem, by_id: dict[str, WorkItem], has_record: bool) -> list[Problem]:
    target = by_id.get(item.link)
    if target is None:
        return [Problem(item.path, item.line, t("{id}: 연결 작업 {link}가 없음", id=item.id, link=item.link))]
    problems = []
    if target.link is not None:
        problems.append(Problem(item.path, item.line, t("{id}: 연결 작업 {link}가 다시 다른 작업에 연결됨", id=item.id, link=item.link)))
    if target.status != item.status:
        problems.append(
            Problem(
                item.path,
                item.line,
                t("{id}: 상태 {status}가 연결 작업 {link}의 {linked}와 다름", id=item.id, status=_STATUS_LABELS[item.status], link=item.link, linked=_STATUS_LABELS[target.status]),
            )
        )
    if has_record:
        problems.append(Problem(item.path, item.line, t("{id}: 연결 작업이 있는 이슈는 자체 기록을 두지 않음", id=item.id)))
    return problems


def check_records(
    ongoing_path: Path, ongoing: list[Record], done: list[Record], frozen: dict[Path, set[str]] | None = None
) -> list[Problem]:
    """Report missing fields and sections, bad dates, done order and the ongoing placeholder rule.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    problems = []
    for record in ongoing:
        problems.extend(_check_record(record, (words().field_started,), (words().section_plan,)))
    problems.extend(_check_done(done, frozen or {}))
    placeholders = [number for number, line in _read_lines(ongoing_path) if line.strip() == words().none]
    if not ongoing and not placeholders:
        problems.append(Problem(ongoing_path, 1, t("진행 중 기록이 없으면 '{none}'을 적어야 함", none=words().none)))
    for number in placeholders if ongoing else []:
        problems.append(Problem(ongoing_path, number, t("진행 중 기록이 있는데 '{none}'이 남아 있음", none=words().none)))
    return problems


def _check_done(done: list[Record], frozen: dict[Path, set[str]]) -> list[Problem]:
    problems = []
    previous: date | None = None
    table = words()
    for record in done:
        if not record.lines or record.lines[0][1] not in frozen.get(record.path, set()):
            problems.extend(_check_record(record, (table.field_started, table.field_finished), table.record_sections))
        finished = _parse_date(record.fields.get(table.field_finished, ""))
        if finished is None:
            continue
        if previous is not None and finished > previous:
            problems.append(Problem(record.path, record.line, t("{id}: 완료 기록은 완료일이 늦은 것부터 놓아야 함", id=record.id)))
        previous = finished
    return problems


def _check_record(record: Record, fields: tuple[str, ...], sections: tuple[str, ...]) -> list[Problem]:
    problems = []
    for name in fields:
        value = record.fields.get(name)
        if value is None:
            problems.append(Problem(record.path, record.line, t("{id}: '{name}' 필드 없음", id=record.id, name=name)))
        elif _parse_date(value) is None:
            problems.append(Problem(record.path, record.line, t("{id}: '{name}' 날짜 형식 오류: {value}", id=record.id, name=name, value=value)))
    for name in sections:
        if name not in record.sections:
            problems.append(Problem(record.path, record.line, t("{id}: '{name}' 절 없음", id=record.id, name=name)))
    return problems


def _parse_date(value: str) -> date | None:
    if not _DATE_RE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def check_preservation(
    project: Project, ongoing_path: Path, done_path: Path, ongoing: list[Record], done: list[Record]
) -> list[Problem]:
    """Report lines of records in the last commit that were dropped from the current records.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    problems = []
    current_ongoing = {record.id: record for record in ongoing}
    current_done = {record.id: record for record in done}
    root = project.root
    head_ongoing = _head_records(project, ongoing_path)
    head_done = _head_records(project, done_path) + [
        record for path in _head_archive_paths(project) for record in _head_records(project, path)
    ]
    for old in head_ongoing:
        if old.id in current_ongoing:
            kept = [line for section, line in old.lines if section in _append_only_sections()]
            problems += _missing_lines(old, kept, current_ongoing[old.id], t("진행 중 기록에서 지워진 줄"))
        elif old.id in current_done:
            kept = [line for _, line in old.lines]
            problems += _missing_lines(old, kept, current_done[old.id], t("완료로 옮기며 빠진 줄"))
        else:
            problems.append(Problem(ongoing_path, 1, t("{id}: 진행 중 기록이 완료로 옮겨지지 않고 사라짐", id=old.id)))
    for old in head_done:
        if old.id not in current_done:
            problems.append(Problem(done_path, 1, t("{id}: 완료 기록이 사라짐", id=old.id)))
            continue
        problems += _missing_lines(old, [line for _, line in old.lines], current_done[old.id], t("완료 기록에서 지워진 줄"))
    return problems


# @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
BASE_ENV = "PROJINIT_BASE"


def frozen_ref(project: Project) -> str:
    """Return the commit whose done, archive and event lines are frozen.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    base = os.environ.get(BASE_ENV, "").strip()
    if base:
        merged = subprocess.run(
            ["git", "-C", str(project.root), "merge-base", base, "HEAD"], capture_output=True, encoding="utf-8"
        )
        if merged.returncode == 0 and merged.stdout.strip():
            return merged.stdout.strip()
    return "HEAD"


_HEAD_CACHE: dict[tuple[Path, str, str], str | None] | None = None


def _batch_git_blobs(root: Path, ref: str, relatives: list[str]) -> dict[str, str | None]:
    """Read multiple blobs at ref in one git cat-file --batch call."""
    unique = list(dict.fromkeys(relatives))
    if not unique:
        return {}
    queries = "".join(f"{ref}:{rel}\n" for rel in unique).encode("utf-8")
    done = subprocess.run(["git", "-C", str(root), "cat-file", "--batch"], input=queries, capture_output=True)
    if done.returncode != 0:
        return {}
    data = done.stdout
    pos = 0
    results: dict[str, str | None] = {}
    for rel in unique:
        nl = data.find(b"\n", pos)
        if nl == -1:
            break
        header = data[pos:nl]
        pos = nl + 1
        if header.endswith(b" missing") or header.endswith(b" ambiguous"):
            results[rel] = None
            continue
        parts = header.split()
        if len(parts) < 3 or not parts[2].isdigit():
            break
        kind, size = parts[1], int(parts[2])
        payload = data[pos : pos + size]
        pos += size + 1  # trailing newline after payload
        results[rel] = payload.decode("utf-8") if kind == b"blob" else None
    return results


def _prefetch_head_texts(project: Project, paths: list[Path], ref: str = "HEAD") -> None:
    if _HEAD_CACHE is None:
        return
    root = project.root
    to_fetch: list[str] = []
    for path in paths:
        try:
            relative = path.resolve().relative_to(root).as_posix()
        except ValueError:
            continue
        for candidate in (relative, old_doc_path(relative, project.config.knowledge)):
            if candidate is not None and (root, ref, candidate) not in _HEAD_CACHE:
                to_fetch.append(candidate)
    if not to_fetch:
        return
    for candidate, text in _batch_git_blobs(root, ref, to_fetch).items():
        _HEAD_CACHE[(root, ref, candidate)] = text


def frozen_lines(project: Project, paths: list[Path]) -> dict[Path, set[str]]:
    """Return, for each document, its lines as of the frozen commit.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    ref = frozen_ref(project)
    _prefetch_head_texts(project, paths, ref)
    result = {}
    for path in paths:
        text = _head_text(project, path, ref)
        result[path] = set() if text is None else {line.rstrip() for _, line in _read_lines(path, text)}
    return result


def _head_text(project: Project, path: Path, ref: str = "HEAD") -> str | None:
    """Return a document as of a commit (HEAD by default), or its old docs/ copy when the commit predates the knowledge layout."""
    try:
        relative = path.resolve().relative_to(project.root).as_posix()
    except ValueError:
        return None
    for candidate in (relative, old_doc_path(relative, project.config.knowledge)):
        if candidate is None:
            continue
        key = (project.root, ref, candidate)
        if _HEAD_CACHE is not None and key in _HEAD_CACHE:
            cached = _HEAD_CACHE[key]
            if cached is not None:
                return cached
            continue
        shown = subprocess.run(
            ["git", "-C", str(project.root), "show", f"{ref}:{candidate}"], capture_output=True, encoding="utf-8"
        )
        text = shown.stdout if shown.returncode == 0 else None
        if _HEAD_CACHE is not None:
            _HEAD_CACHE[key] = text
        if text is not None:
            return text
    return None


def _head_records(project: Project, path: Path) -> list[Record]:
    text = _head_text(project, path)
    return [] if text is None else parse_records(path, text)[0]


def _without_link_targets(line: str) -> str:
    return _LINK_TARGET_RE.sub(r"\1", line)


def _head_archive_paths(project: Project, ref: str = "HEAD") -> list[Path]:
    root = project.root
    folder = project.doc_path(DONE_DOC).parent
    for listed_dir in (folder.relative_to(root).as_posix(), OLD_DOCS):
        listed = subprocess.run(
            ["git", "-C", str(root), "ls-tree", "--name-only", ref, f"{listed_dir}/"],
            capture_output=True,
            encoding="utf-8",
        )
        names = [Path(name).name for name in listed.stdout.splitlines() if Path(name).match(DONE_ARCHIVE_GLOB)]
        if listed.returncode == 0 and names:
            return [folder / name for name in names]
    return []


def _head_event_paths(project: Project) -> list[Path]:
    folder = project.doc_path(DONE_DOC).parent
    listed = subprocess.run(
        ["git", "-C", str(project.root), "ls-tree", "--name-only", "HEAD", f"{folder.relative_to(project.root).as_posix()}/"],
        capture_output=True,
        encoding="utf-8",
    )
    if listed.returncode != 0:
        return []
    return [folder / Path(name).name for name in listed.stdout.splitlines() if Path(name).match(EVENTS_GLOB)]


def _missing_lines(old: Record, required: list[str], current: Record, label: str) -> list[Problem]:
    present = {_without_link_targets(line) for _, line in current.lines}
    missing = [
        line for line in required if line.rstrip() not in words().placeholder_lines and _without_link_targets(line) not in present
    ]
    if not missing:
        return []
    return [Problem(current.path, current.line, t("{id}: {label} {count}개, 예: {missing}", id=old.id, label=label, count=len(missing), missing=missing[0]))]


def find_done_archives(project: Project) -> list[Path]:
    """Return the archive documents of closed milestones.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    return sorted(project.doc_path(DONE_DOC).parent.glob(DONE_ARCHIVE_GLOB))


def check_archives(
    tasks: list[WorkItem],
    done: list[Record],
    archives: dict[Path, list[Record]],
    frozen: dict[Path, set[str]] | None = None,
) -> list[Problem]:
    """Report misplaced, duplicate or malformed records across the done document and its archives.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    closed = _closed_milestones(tasks)
    problems = []
    placed = {record.id for record in done}
    for path, records in archives.items():
        name = _ARCHIVE_NAME_RE.fullmatch(path.name)
        milestone = int(name.group(1)) if name else None
        if milestone is None:
            problems.append(Problem(path, 1, t("보관 문서 이름은 'Done-M<n>.md'여야 함")))
        elif milestone not in closed:
            problems.append(Problem(path, 1, t("닫히지 않은 마일스톤 M{milestone}의 보관 문서", milestone=milestone)))
        problems.extend(_check_done(records, frozen or {}))
        for record in records:
            if record.id in placed:
                problems.append(Problem(path, record.line, t("{id}: 완료 기록이 두 곳 이상에 있음", id=record.id)))
            placed.add(record.id)
            task = _TASK_ID_RE.fullmatch(record.id)
            if task and milestone is not None and int(task.group(1)) != milestone:
                problems.append(Problem(path, record.line, t("{id}: M{milestone} 보관 문서에 다른 마일스톤의 태스크 기록", id=record.id, milestone=milestone)))
    for record in done:
        task = _TASK_ID_RE.fullmatch(record.id)
        if task and int(task.group(1)) in closed:
            problems.append(
                Problem(
                    record.path,
                    record.line,
                    t("{id}: 닫힌 마일스톤의 기록은 {archive}(같은 디렉터리)로 옮겨야 함", id=record.id, archive=DONE_ARCHIVE_GLOB.replace("*", task.group(1))),
                )
            )
    return problems


def _closed_milestones(tasks: list[WorkItem]) -> set[int]:
    statuses: dict[int, list[str]] = {}
    for task in tasks:
        match = _TASK_ID_RE.fullmatch(task.id)
        if match:
            statuses.setdefault(int(match.group(1)), []).append(task.status)
    return {milestone for milestone, marks in statuses.items() if all(mark == "x" for mark in marks)}


def check_references(
    paths: list[Path], known: set[str], reviews: set[str] = frozenset(), frozen: dict[Path, set[str]] | None = None
) -> list[Problem]:
    """Report work IDs mentioned in prose that are not defined in the roadmap or issues, and unknown review IDs.

    Lines listed in frozen for their document are not checked for review IDs.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    problems = []
    for path in paths:
        kept = (frozen or {}).get(path, set())
        for number, line in _read_lines(path):
            prose = strip_inline_code(line)
            for match in _ID_REF_RE.finditer(prose):
                if match.group(1) not in known:
                    problems.append(Problem(path, number, t("알 수 없는 작업 ID 참조: {id}", id=match.group(1))))
            if line.rstrip() in kept:
                continue
            for match in _REVIEW_REF_RE.finditer(prose):
                if match.group(1) not in reviews:
                    problems.append(Problem(path, number, t("알 수 없는 검토 항목 참조: {id}", id=match.group(1))))
    return problems



def current_milestones(tasks: list[WorkItem], records: list[Record]) -> set[int]:
    """Return the milestones in progress: those with a [~] task, else those of the tasks started last (all of them on a tie).

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    active = {int(match.group(1)) for task in tasks if task.status == "~" and (match := _TASK_ID_RE.fullmatch(task.id))}
    if active:
        return active
    started_by_milestone: list[tuple[date, int]] = []
    for record in records:
        match = _TASK_ID_RE.fullmatch(record.id)
        started = _parse_date(record.fields.get(words().field_started, ""))
        if match and started:
            started_by_milestone.append((started, int(match.group(1))))
    if not started_by_milestone:
        return set()
    last = max(started for started, _ in started_by_milestone)
    return {milestone for started, milestone in started_by_milestone if started == last}


def apply_fragments(items: list[WorkItem], fragments: list[Fragment]) -> list[WorkItem]:
    """Return the work items with the status of their record fragment, and linked issues following it.

    @doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태
    """
    states = {fragment.id: "~" if fragment.state == words().running else "x" for fragment in fragments}
    items = [replace(item, status=states[item.id]) if item.id in states else item for item in items]
    return [
        replace(item, status=states[item.link]) if item.link in states and item.id not in states and item.status == " " else item
        for item in items
    ]


def read_work_items(project: Project) -> list[WorkItem]:
    """Return the roadmap tasks and issues with the status of their record fragments, skipping missing documents.

    @doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태
    """
    items: list[WorkItem] = []
    for doc, parse in ((ROADMAP_DOC, parse_roadmap), (ISSUE_DOC, parse_issues)):
        path = project.doc_path(doc)
        if path.is_file():
            items += parse(path)[0]
    return apply_fragments(items, list_fragments(project)[0])


# A fragment file holds four header lines before the record heading.
_FRAGMENT_HEADER_LINES = 4


def fragment_record(project: Project, fragment: Fragment) -> Record:
    """Return the record a fragment holds, with its lines as the ongoing or done document would hold them.

    @doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태
    """
    path = fragment_path(project, fragment.id)
    record = parse_records(path, "\n".join(fragment.block))[0][0]
    record.line += _FRAGMENT_HEADER_LINES
    return record


def check_fragments(
    project: Project, fragments: list[Fragment], items: list[WorkItem], records: list[Record]
) -> list[Problem]:
    """Report fragments of work already started by its line, fragments next to a record, and missing fields or sections.

    The items are read from the roadmap and issues, before fragments apply; the records are the ongoing, done and archived ones.

    @doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태
    """
    problems = []
    statuses = {item.id: item.status for item in items}
    recorded = {record.id for record in records}
    table = words()
    for fragment in fragments:
        record = fragment_record(project, fragment)
        path = record.path
        if statuses.get(fragment.id, " ") != " ":
            problems.append(Problem(path, 1, t("{id}: 기록 조각이 있는데 로드맵·이슈 줄이 [ ]가 아님([{statuses}]). task fold로 합친다", id=fragment.id, statuses=statuses[fragment.id])))
        if fragment.id in recorded:
            problems.append(Problem(path, 1, t("{id}: 기록 조각과 진행 중·완료 기록에 함께 있음", id=fragment.id)))
        if fragment.state == table.done:
            problems.extend(_check_record(record, (table.field_started, table.field_finished), table.record_sections))
        else:
            problems.extend(_check_record(record, (table.field_started,), (table.section_plan,)))
    return problems


def _head_fragments(project: Project) -> list[Fragment]:
    folder = fragments_dir(project)
    try:
        relative = folder.relative_to(project.root).as_posix()
    except ValueError:
        return []
    listed = subprocess.run(
        ["git", "-C", str(project.root), "ls-tree", "--name-only", "HEAD", f"{relative}/"], capture_output=True, encoding="utf-8"
    )
    if listed.returncode != 0:
        return []
    found = []
    for name in listed.stdout.splitlines():
        path = folder / Path(name).name
        text = _head_text(project, path) if path.suffix == ".md" else None
        fragment = parse_fragment(path, text)[0] if text is not None else None
        if fragment is not None:
            found.append(fragment)
    return found


def check_fragment_preservation(project: Project, fragments: list[Fragment], records: list[Record]) -> list[Problem]:
    """Report lines of fragments in the last commit that were dropped, from the fragment or from the record it was folded into.

    @doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태
    """
    current = {fragment.id: fragment for fragment in fragments}
    by_id = {record.id: record for record in records}
    problems = []
    for old_fragment in _head_fragments(project):
        old = fragment_record(project, old_fragment)
        everything = [line for _, line in old.lines]
        if old_fragment.id in current:
            kept = everything if old_fragment.state == words().done else [line for section, line in old.lines if section in _append_only_sections()]
            problems += _missing_lines(old, kept, fragment_record(project, current[old_fragment.id]), t("기록 조각에서 지워진 줄"))
        elif old_fragment.id in by_id:
            problems += _missing_lines(old, everything, by_id[old_fragment.id], t("기록 조각을 합치며 빠진 줄"))
        else:
            problems.append(Problem(old.path, 1, t("{id}: 기록 조각이 진행 중·완료 기록에 합쳐지지 않고 사라짐", id=old_fragment.id)))
    return problems


def check_decision_events(
    current: list[Record], head: list[Record], event_ids: set[str]
) -> list[Problem]:
    """Report new user decision lines in records that do not name an existing event.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    old_lines = {record.id: {_without_link_targets(line) for _, line in record.lines} for record in head}
    problems = []
    for record in current:
        before = old_lines.get(record.id, set())
        for section, line in record.lines:
            if section != words().section_decisions or words().kind_user_decision not in line or _without_link_targets(line) in before:
                continue
            named = _EVENT_REF_RE.findall(strip_inline_code(line))
            if not named:
                problems.append(Problem(record.path, record.line, t("{id}: {kind}에 사건 ID(E<n>)가 없음: {line}", id=record.id, kind=words().kind_user_decision, line=line)))
            for event in named:
                if event not in event_ids:
                    problems.append(Problem(record.path, record.line, t("{id}: 없는 사건 ID: {event}", id=record.id, event=event)))
    return problems

def collect_problems(project: Project) -> list[Problem]:
    """Run every task document check on a project and return the problems.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    global _HEAD_CACHE
    previous_cache = _HEAD_CACHE
    _HEAD_CACHE = {}
    try:
        return _collect_problems(project)
    finally:
        _HEAD_CACHE = previous_cache


def _collect_problems(project: Project) -> list[Problem]:
    paths = [project.doc_path(doc) for doc in (ROADMAP_DOC, ISSUE_DOC, ONGOING_DOC, DONE_DOC)]
    missing = [Problem(path, 1, t("작업 관리 문서 없음")) for path in paths if not path.is_file()]
    if missing:
        problems = missing
    else:
        roadmap_path, issue_path, ongoing_path, done_path = paths
        tasks, problems = parse_roadmap(roadmap_path)
        issues, issue_problems = parse_issues(issue_path)
        ongoing, ongoing_problems = parse_records(ongoing_path)
        done, done_problems = parse_records(done_path)
        archives: dict[Path, list[Record]] = {}
        for archive_path in find_done_archives(project):
            archives[archive_path], archive_problems = parse_records(archive_path)
            done_problems += archive_problems
        all_done = done + [record for records in archives.values() for record in records]
        fragments, fragment_problems = list_fragments(project)
        fragment_ongoing = [fragment_record(project, fragment) for fragment in fragments if fragment.state == words().running]
        fragment_done = [fragment_record(project, fragment) for fragment in fragments if fragment.state == words().done]
        fragment_problems += check_fragments(project, fragments, tasks + issues, ongoing + all_done)
        fragment_problems += check_fragment_preservation(project, fragments, ongoing + all_done)
        items = apply_fragments(tasks + issues, fragments)
        current_tasks = items[: len(tasks)]
        review_path = project.doc_path(REVIEW_DOC)
        reviews: list[ReviewItem] = []
        review_problems: list[Problem] = []
        if review_path.is_file():
            reviews, review_problems = parse_reviews(review_path)
            review_problems += check_reviews(reviews, {item.id: item.status for item in items})
            review_problems += check_review_preservation(project, review_path, reviews)
        run_log_path = project.doc_path(RUN_LOG_DOC)
        if run_log_path.is_file():
            run, run_problems = parse_run_log(run_log_path)
            review_problems += run_problems + (check_run(run, tasks) if run else [])
        event_files: dict[Path, list[Event]] = {}
        event_problems: list[Problem] = []
        for event_path in find_event_files(project):
            event_files[event_path], parsed_problems = parse_events(event_path)
            event_problems += parsed_problems
        head_archive_paths = _head_archive_paths(project)
        head_event_paths = _head_event_paths(project)
        facts_path = project.doc_path(FACTS_DOC)
        _prefetch_head_texts(
            project,
            [ongoing_path, done_path, review_path, facts_path, *archives, *head_archive_paths, *event_files, *head_event_paths],
            "HEAD",
        )
        frozen = frozen_lines(project, [done_path, *archives, *event_files])
        head_event_texts = {path: text for path in head_event_paths if (text := _head_text(project, path)) is not None}
        head_event_ids = {event.id for path, text in head_event_texts.items() for event in parse_events(path, text)[0]}
        milestones = {int(match.group(1)) for task in tasks if (match := _TASK_ID_RE.fullmatch(task.id))}
        event_ids = {event.id for events in event_files.values() for event in events}
        head_all = _head_records(project, ongoing_path) + _head_records(project, done_path) + [
            record for path in head_archive_paths for record in _head_records(project, path)
        ] + [fragment_record(project, fragment) for fragment in _head_fragments(project)]
        if facts_path.is_file():
            facts, fact_problems = parse_facts(facts_path)
            known_ids = {item.id for item in items} | event_ids | {item.id for item in reviews} | {fact.id for fact in facts}
            event_problems += fact_problems + check_facts(facts, known_ids) + check_fact_citations(project, facts)
            head_facts = _head_text(project, facts_path)
            if head_facts is not None:
                event_problems += check_fact_preservation(facts, facts_path, head_facts)
        event_problems += (
            check_events(event_files, {item.id for item in items}, milestones, frozen, rule_sections(project))
            + check_event_placement(event_files, head_event_ids, current_milestones(current_tasks, ongoing + all_done + fragment_ongoing + fragment_done))
            + check_event_preservation(event_files, head_event_texts)
            + check_decision_events(ongoing + all_done + fragment_ongoing + fragment_done, head_all, event_ids)
        )
        board_path = project.doc_path(BOARD_DOC)
        if board_path.is_file():
            assignments, board_problems = parse_board(board_path)
            event_problems += board_problems + check_board(
                board_path, assignments, {item.id for item in items}, {role.name for role in project.config.team.roles}
            )
        problems += (
            event_problems
            + issue_problems
            + fragment_problems
            + check_dependencies(items)
            + ongoing_problems
            + done_problems
            + check_states(items, ongoing + fragment_ongoing, all_done + fragment_done)
            + check_records(ongoing_path, ongoing, done, frozen)
            + check_archives(tasks, done, archives, frozen)
            + check_preservation(project, ongoing_path, done_path, ongoing, all_done)
            + review_problems
            + check_references(
                paths + [path for path in (review_path, run_log_path) if path.is_file()] + list(archives) + list(event_files) + [path for path in (facts_path,) if path.is_file()]
                + [fragment_path(project, fragment.id) for fragment in fragments],
                {item.id for item in items},
                {item.id for item in reviews},
                {path: set().union(*(frozen.get(other, set()) for other in [done_path, *archives])) for path in [done_path, *archives]},
            )
        )
    return problems


def main(argv: list[str] | None = None) -> int:
    """Run every task document check and print problems; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    root = parser.parse_args(argv).root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    problems = collect_problems(project)
    for problem in problems:
        print(problem.format(root))
    if problems:
        print(problem_count("check_tasks", len(problems)))
        return 1
    items = parse_roadmap(project.doc_path(ROADMAP_DOC))[0] + parse_issues(project.doc_path(ISSUE_DOC))[0]
    ongoing = parse_records(project.doc_path(ONGOING_DOC))[0]
    done = parse_records(project.doc_path(DONE_DOC))[0]
    print(t("check_tasks: 통과 (작업 {count}개, 진행 중 {ongoing}개, 완료 {done}개)", count=len(items), ongoing=len(ongoing), done=len(done)))
    return 0

if __name__ == "__main__":
    sys.exit(main())
