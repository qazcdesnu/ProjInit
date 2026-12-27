"""Write task management records with commands instead of editing them by hand.

@doc: knowledge/semantic/design/Checkers.md#25-기록-명령
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from projinit.check_tasks import (
    apply_fragments,
    current_milestones,
    fragment_record,
    find_done_archives,
    DONE_ARCHIVE_GLOB,
    DONE_DOC,
    ISSUE_DOC,
    ONGOING_DOC,
    RUN_LOG_DOC,
    ROADMAP_DOC,
    collect_problems,
    parse_issues,
    parse_records,
    parse_roadmap,
)
from projinit.config import INDEX_NAME, ConfigError, Project, load_project, report_config_error
from urllib.parse import unquote

from projinit.doclib import Problem, display_path, is_external, iter_prose_lines, section_anchor
from projinit.events import EVENTS_GLOB, event_milestone, find_event_files, parse_events
from projinit.lang import match_word, t, words
from projinit.rule_ids import rule_problem, rule_sections
from projinit.facts import FACTS_DOC, parse_facts
from projinit.fragments import (
    Fragment,
    FragmentError,
    fragment_path,
    fragments_dir,
    list_fragments,
    parse_fragment,
    read_fragment,
    render_fragment,
    uses_fragments,
)
from projinit.tasks import run_criteria, unfinished_dependencies, work_criteria

_TASK_ID_RE = re.compile(r"M(\d+)-T\d+")
_STATUS_LINE_RE = re.compile(r"^- \[([ ~x])\] (\S+) (.*)$")
_MILESTONE_LINE_RE = re.compile(r"^## M(\d+) (.+)$")
_ARCHIVE_LINK_RE = re.compile(r"\[M\d+ [^\]]*\]\(Done-M\d+\.md\)")
_EVENT_ID_RE = re.compile(r"E\d+")
_MD_LINK_RE = re.compile(r'(?<!!)(\[[^\]]*\])\(([^)\s]+)((?:\s+"[^"]*")?)\)')


class RecordError(Exception):
    """A record command stopped without writing.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """

    def __init__(self, problems: list[Problem]):
        super().__init__("; ".join(problem.message for problem in problems))
        self.problems = problems


@dataclass
class Change:
    """The new contents of the files that one command changes; None removes the file.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @doc: knowledge/semantic/design/Records.md#91-조각-모드의-기록-명령
    """

    files: dict[Path, str | None] = field(default_factory=dict)
    id: str = ""
    notes: list[str] = field(default_factory=list)


def _stop(path: Path, message: str, line: int = 1) -> RecordError:
    return RecordError([Problem(path, line, message)])


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _lines(text: str) -> list[str]:
    return text.splitlines()


def _text(lines: list[str]) -> str:
    return "\n".join(lines).rstrip("\n") + "\n"


def apply_change(project: Project, change: Change) -> list[str]:
    """Write a change after checking before and after, undoing it if the after check fails.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @doc: knowledge/semantic/design/Records.md#91-조각-모드의-기록-명령
    """
    before = collect_problems(project)
    if before:
        raise RecordError(before)
    old = {path: (path.read_text(encoding="utf-8") if path.is_file() else None) for path in change.files}
    for path, text in change.files.items():
        if text is None:
            path.unlink(missing_ok=True)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    after = collect_problems(project)
    if after:
        for path, text in old.items():
            if text is None:
                path.unlink(missing_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8", newline="\n")
        raise RecordError(after)
    return [path.relative_to(project.root).as_posix() for path in change.files]


def append_to_section(lines: list[str], section: str, line: str) -> list[str]:
    """Append a line to a section of one record, creating the section in record order if needed.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    lines = list(lines)
    order = words().record_sections
    headings = {text[4:].strip(): index for index, text in enumerate(lines) if text.startswith("### ")}
    if section in headings:
        start = headings[section] + 1
        end = next((index for index in range(start, len(lines)) if lines[index].startswith("### ")), len(lines))
        body = [text for text in lines[start:end] if text.strip() and text.rstrip() not in words().placeholder_lines]
        trailing = [""] if end < len(lines) else []
        return lines[:start] + body + [line] + trailing + lines[end:]
    rank = order.index(section) if section in order else len(order)
    later = [index for name, index in headings.items() if name in order and order.index(name) > rank]
    if later:
        at = min(later)
        return lines[:at] + [f"### {section}", line, ""] + lines[at:]
    while lines and not lines[-1].strip():
        lines.pop()
    return lines + ["", f"### {section}", line]


def _split_records(path: Path, text: str) -> tuple[list[str], dict[str, list[str]], list[str]]:
    """Return the header lines, the record blocks by ID and the IDs in document order."""
    lines = _lines(text)
    records, problems = parse_records(path, text)
    if problems:
        raise RecordError(problems)
    starts = [record.line - 1 for record in records]
    header = lines[: starts[0]] if starts else lines
    blocks: dict[str, list[str]] = {}
    for index, record in enumerate(records):
        end = starts[index + 1] if index + 1 < len(starts) else len(lines)
        block = lines[starts[index] : end]
        while block and not block[-1].strip():
            block.pop()
        blocks[record.id] = block
    return header, blocks, [record.id for record in records]


def _join_records(header: list[str], blocks: list[list[str]], empty: str | None) -> str:
    header = list(header)
    while header and not header[-1].strip():
        header.pop()
    if not blocks:
        return _text(header + ([""] + [empty] if empty else []))
    out = header + ["", ""]
    for index, block in enumerate(blocks):
        out += block + (["", ""] if index + 1 < len(blocks) else [])
    return _text(out)


def _ongoing_header(lines: list[str]) -> list[str]:
    return [line for line in lines if line.strip() != words().none]


def _work_doc(project: Project, work_id: str) -> Path:
    return project.doc_path(ROADMAP_DOC if _TASK_ID_RE.fullmatch(work_id) else ISSUE_DOC)


def _find_item(project: Project, work_id: str):
    path = _work_doc(project, work_id)
    items = (parse_roadmap(path) if path.name == ROADMAP_DOC else parse_issues(path))[0] if path.is_file() else []
    for item in items:
        if item.id == work_id:
            return path, item
    raise _stop(path, t("{work_id}: 로드맵이나 이슈에 없는 작업 ID", work_id=work_id))


def _set_status(text: str, work_id: str, status: str, suffix: str = "") -> str:
    lines = _lines(text)
    for index, line in enumerate(lines):
        match = _STATUS_LINE_RE.match(line)
        if match and match.group(2) == work_id:
            lines[index] = f"- [{status}] {work_id} {match.group(3)}{suffix}"
            return _text(lines)
    return text


def _item_title(text: str, work_id: str) -> str:
    for line in _lines(text):
        match = _STATUS_LINE_RE.match(line)
        if match and match.group(2) == work_id:
            return match.group(3).strip()
    return work_id


def _event_ids(project: Project) -> set[str]:
    return {event.id for path in find_event_files(project) for event in parse_events(path)[0]}


def _fragment_of(project: Project, work_id: str) -> Fragment | None:
    """Return the fragment of a work item; outside fragment mode a fragment means it must be folded first."""
    try:
        fragment = read_fragment(project, work_id)
    except FragmentError as error:
        raise RecordError(error.problems) from error
    if fragment is not None and not uses_fragments(project):
        raise _stop(fragment_path(project, work_id), t("{work_id}: 기록 조각에 있는 작업이다. 먼저 task fold로 합친다", work_id=work_id))
    return fragment


def _fragment_file(project: Project, fragment: Fragment) -> tuple[Path, str]:
    """Return the path and text of a fragment after checking that it reads back."""
    path = fragment_path(project, fragment.id)
    text = render_fragment(fragment)
    problems = parse_fragment(path, text)[1]
    if problems:
        raise RecordError(problems)
    return path, text


def _started_fragment(project: Project, work_id: str) -> Fragment:
    """Return the in-progress fragment a fragment mode command writes to, refusing work without one."""
    fragment = _fragment_of(project, work_id)
    path = fragment_path(project, work_id)
    if fragment is None:
        raise _stop(path, t("{work_id}: 이 worktree에는 기록 조각이 없음. 여기서 task start로 시작한 작업만 기록하고, 주 작업 트리에서 시작한 작업은 주 작업 트리에서 기록한다", work_id=work_id))
    if fragment.state != words().running:
        raise _stop(path, t("{work_id}: 기록 조각이 이미 완료 상태임", work_id=work_id))
    return fragment


def task_start(project: Project, work_id: str, today: str, **options: object) -> Change:
    """Mark a task or issue in progress and add its ongoing record.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    path, item = _find_item(project, work_id)
    if _fragment_of(project, work_id) is not None:
        raise _stop(fragment_path(project, work_id), t("{work_id}: 기록 조각이 이미 있음", work_id=work_id))
    if item.light is not None:
        raise _stop(path, t("{work_id}: 경량 이슈는 시작하지 않는다. 끝나면 issue done을 쓴다", work_id=work_id), item.line)
    if item.status != " ":
        raise _stop(path, t("{work_id}: 상태가 [ ]가 아니라 시작할 수 없음([{status}])", work_id=work_id, status=item.status), item.line)
    waiting = unfinished_dependencies(project, item)
    if waiting:
        shown = ", ".join(f"{target}([{status}])" for target, status in waiting)
        raise _stop(path, t("{work_id}: 의존 작업이 끝나지 않아 시작할 수 없음: {shown}", work_id=work_id, shown=shown), item.line)
    work_text = _read(path)
    title = str(options.get("title") or _item_title(work_text, work_id))
    plans = [str(plan) for plan in (options.get("plan") or [])]
    issues = [str(issue) for issue in (options.get("issue") or [])]
    table = words()
    block = [
        f"## {work_id} {title}",
        "",
        f"- {table.field_started}: {today}",
        f"- {table.field_basis_docs}: {options.get('basis') or table.none}",
        f"- {table.field_references}: {options.get('refs') or table.none}",
        f"- {table.field_related_issues}: {', '.join(issues) or table.none}",
        "",
        f"### {table.section_plan}",
        *([f"- {plan}" for plan in plans] or [f"- {table.not_yet}"]),
        "",
        f"### {table.section_progress}",
        f"- {today}: {table.log_started}",
    ]
    if uses_fragments(project):
        return Change(dict([_fragment_file(project, Fragment(work_id, table.running, tuple(block)))]), work_id)
    ongoing_path = project.doc_path(ONGOING_DOC)
    header, blocks, order = _split_records(ongoing_path, _read(ongoing_path))
    ongoing = _join_records(_ongoing_header(header), [blocks[key] for key in order] + [block], table.none)
    files: dict[Path, str | None] = {path: _set_status(work_text, work_id, "~"), ongoing_path: ongoing}
    issue_path = project.doc_path(ISSUE_DOC)
    issue_text = files.get(issue_path) or _read(issue_path)
    linked = _linked_issues(issue_text, work_id, " ")
    for issue in linked:
        issue_text = _set_status(issue_text, issue, "~")
    if linked:
        files[issue_path] = issue_text
    return Change(files, work_id)


def task_append(project: Project, work_id: str, section: str, line: str) -> Change:
    """Append a line to a section of an ongoing record.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    ongoing_path = project.doc_path(ONGOING_DOC)
    event = _EVENT_ID_RE.search(line) if section == words().section_decisions and f"({words().kind_user_decision}," in line else None
    if event and event.group(0) not in _event_ids(project):
        raise _stop(ongoing_path, t("{work_id}: 사건 기록에 없는 사건 {event}. 먼저 event add로 적는다", work_id=work_id, event=event.group(0)))
    if uses_fragments(project):
        fragment = _started_fragment(project, work_id)
        block = append_to_section(list(fragment.block), section, line)
        return Change(dict([_fragment_file(project, Fragment(work_id, words().running, tuple(block)))]), work_id)
    _fragment_of(project, work_id)
    header, blocks, order = _split_records(ongoing_path, _read(ongoing_path))
    if work_id not in blocks:
        raise _stop(ongoing_path, t("{work_id}: 진행 중 기록이 없음. 먼저 task start를 쓴다", work_id=work_id))
    blocks[work_id] = append_to_section(blocks[work_id], section, line)
    return Change({ongoing_path: _join_records(header, [blocks[key] for key in order], words().none)}, work_id)


def _record_docs(project: Project) -> set[str]:
    folder = project.doc_path(DONE_DOC).parent
    names = {project.doc_path(name) for name in (ROADMAP_DOC, ISSUE_DOC, ONGOING_DOC, DONE_DOC, FACTS_DOC, RUN_LOG_DOC)}
    names |= set(folder.glob(DONE_ARCHIVE_GLOB)) | set(folder.glob(EVENTS_GLOB)) | set(fragments_dir(project).glob("*.md"))
    return {path.relative_to(project.root).as_posix() for path in names}


def _git(project: Project, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(project.root), *args], capture_output=True, encoding="utf-8")


_REVIEW_LIMIT = 20


def work_base(project: Project, work_id: str) -> str:
    """Return the commit a task started from: the parent of the commit that first added its record or fragment, or HEAD.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @doc: knowledge/semantic/design/Records.md#91-조각-모드의-기록-명령
    """
    ongoing = project.doc_path(ONGOING_DOC).relative_to(project.root).as_posix()
    try:
        fragment = fragment_path(project, work_id).relative_to(project.root).as_posix()
    except FragmentError:
        fragment = ongoing
    found = _git(project, "log", "--format=%H", "--reverse", "-S", f"## {work_id} ", "--", ongoing, fragment)
    first = found.stdout.split()[0] if found.returncode == 0 and found.stdout.split() else None
    if first and _git(project, "rev-parse", "--verify", "--quiet", f"{first}^").returncode == 0:
        return f"{first}^"
    return "HEAD"


def review_sections(project: Project, work_id: str) -> list[str]:
    """Return the pointer pairs a task changed on one side only, as lines to re-read.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    from projinit.trace import suspects

    return [suspect.describe(project.root) for suspect in suspects(project, work_base(project, work_id))]


def changed_files(project: Project, work_id: str) -> list[str]:
    """Return the files changed since the record of a task was first committed.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    base = work_base(project, work_id)
    staged = _git(project, "diff", "--name-only", "--cached", base)
    if staged.returncode == 0 and staged.stdout.strip():
        names = set(staged.stdout.split("\n"))
    else:
        diff = _git(project, "diff", "--name-only", base)
        untracked = _git(project, "ls-files", "--others", "--exclude-standard")
        names = set(diff.stdout.split("\n") if diff.returncode == 0 else []) | set(untracked.stdout.split("\n"))
    return sorted(name for name in names if name and name not in _record_docs(project))


def _closed_milestone(roadmap_text: str, work_id: str) -> int | None:
    match = _TASK_ID_RE.fullmatch(work_id)
    if not match:
        return None
    milestone = int(match.group(1))
    statuses = [
        found.group(1)
        for line in _lines(roadmap_text)
        if (found := _STATUS_LINE_RE.match(line)) and (task := _TASK_ID_RE.fullmatch(found.group(2))) and int(task.group(1)) == milestone
    ]
    return milestone if statuses and all(status == "x" for status in statuses) else None


def _with_finish_date(block: list[str], today: str) -> list[str]:
    table = words()
    if any(line.startswith(f"- {table.field_finished}:") for line in block):
        return block
    at = next((index + 1 for index, line in enumerate(block) if line.startswith(f"- {table.field_started}:")), 1)
    return block[:at] + [f"- {table.field_finished}: {today}"] + block[at:]


def _finish(project: Project, work_id: str, block: list[str], today: str, suffix: str = "") -> Change:
    """Move a finished record to the top of the done document, mark the work done and archive."""
    block = _with_finish_date(block, today)
    if uses_fragments(project):
        return Change(dict([_fragment_file(project, Fragment(work_id, words().done, tuple(block)))]), work_id)
    files: dict[Path, str] = {}
    ongoing_path = project.doc_path(ONGOING_DOC)
    header, blocks, order = _split_records(ongoing_path, _read(ongoing_path))
    files[ongoing_path] = _join_records(header, [blocks[key] for key in order if key != work_id], words().none)
    done_path = project.doc_path(DONE_DOC)
    done_header, done_blocks, done_order = _split_records(done_path, _read(done_path))
    done_text = _join_records(done_header, [block] + [done_blocks[key] for key in done_order], None)
    work_path = _work_doc(project, work_id)
    work_text = _set_status(_read(work_path), work_id, "x", suffix)
    files[work_path] = work_text
    issue_path = project.doc_path(ISSUE_DOC)
    issue_text = files.get(issue_path, _read(issue_path))
    linked = _linked_issues(issue_text, work_id)
    for issue in linked:
        issue_text = _set_status(issue_text, issue, "x")
    if linked:
        files[issue_path] = issue_text
    change = Change(files, work_id)
    milestone = _closed_milestone(work_text, work_id) if work_path.name == ROADMAP_DOC else None
    if milestone is not None:
        archive_path = done_path.parent / f"Done-M{milestone}.md"
        if archive_path.exists():
            raise _stop(archive_path, t("M{milestone}: 보관 문서가 이미 있음", milestone=milestone))
        done_text, archive_text = archive_milestone(done_text, work_text, milestone)
        files[archive_path] = archive_text
        change.notes.append(t("M{milestone}이 닫혀 완료 기록을 {name}로 보관했다", milestone=milestone, name=archive_path.name))
    files[done_path] = done_text
    return change


def _linked_issues(issue_text: str, work_id: str, statuses: str = " ~") -> list[str]:
    linked, current = [], None
    detail_re = re.compile(rf"^\s+- {re.escape(words().field_linked_task)}:\s*(\S+)\s*$")
    for line in _lines(issue_text):
        match = _STATUS_LINE_RE.match(line)
        if match:
            current = match.group(2) if match.group(1) in statuses else None
            continue
        detail = detail_re.match(line)
        if detail and current and detail.group(1) == work_id:
            linked.append(current)
    return linked


def _fill_empty(block: list[str], section: str, lines: list[str]) -> list[str]:
    headings = [index for index, line in enumerate(block) if line == f"### {section}"]
    if headings:
        start = headings[0] + 1
        end = next((index for index in range(start, len(block)) if block[index].startswith("### ")), len(block))
        if any(line.strip() and line.rstrip() not in words().placeholder_lines for line in block[start:end]):
            return block
    for line in lines:
        block = append_to_section(block, section, line)
    return block


def _run_check(project: Project) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "projinit.cli", "check", "--root", str(project.root)],
        capture_output=True,
        encoding="utf-8",
    )


def _current_blocks(project: Project, work_id: str) -> dict[str, list[str]]:
    """Return the ongoing record blocks, or in fragment mode the block of the work's in-progress fragment."""
    if uses_fragments(project):
        return {work_id: list(_started_fragment(project, work_id).block)}
    ongoing_path = project.doc_path(ONGOING_DOC)
    return _split_records(ongoing_path, _read(ongoing_path))[1]


def _code_span(text: str) -> str:
    """Quote a command as inline code with more backticks than it holds in a row."""
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    if not longest:
        return f"`{text}`"
    fence = "`" * (longest + 1)
    return f"{fence} {text} {fence}"


def _check_criteria(project: Project, work_id: str, path: Path, line: int) -> list[str]:
    """Run the done criteria of a task and return their verification lines, stopping on any failure."""
    if not work_criteria(project, work_id):
        return []
    problems = collect_problems(project)
    if problems:
        raise RecordError(problems)
    results = run_criteria(project, work_id)
    failed = [Problem(path, line, f"{work_id}: {result.describe()}") for result in results if not result.passed]
    if failed:
        raise RecordError(failed)
    return [f"- {words().verify_criterion_text.format(command=_code_span(result.command))}" for result in results]


def task_done(
    project: Project, work_id: str, today: str, result: str, facts: str, verify: str | None, canon: str = ""
) -> Change:
    """Complete a task: fill its record, move it to the done document, mark it done and archive.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    path, item = _find_item(project, work_id)
    fragments = uses_fragments(project)
    if not fragments:
        _fragment_of(project, work_id)
        if item.status != "~":
            raise _stop(path, t("{work_id}: 상태가 [~]가 아니라 완료할 수 없음([{status}])", work_id=work_id, status=item.status), item.line)
    ongoing_path = project.doc_path(ONGOING_DOC)
    blocks = _current_blocks(project, work_id)
    if work_id not in blocks:
        raise _stop(ongoing_path, t("{work_id}: 진행 중 기록이 없음", work_id=work_id))
    if not facts.strip():
        raise _stop(ongoing_path, t("{work_id}: --facts가 비어 있음. 올린 사실·결정 ID나 올리지 않은 이유를 적는다", work_id=work_id))
    if not canon.strip():
        raise _stop(ongoing_path, t("{work_id}: --canon이 비어 있음. 정본(설계·규칙 문서)에 병합한 문서나 고칠 것이 없는 이유를 적는다", work_id=work_id))
    if verify is None:
        checked = _run_check(project)
        if checked.returncode != 0:
            tail = [line for line in checked.stdout.splitlines() if line.strip()][-12:]
            raise RecordError([Problem(project.root, 1, "\n".join([t("일괄 검사가 실패해 완료하지 않았다:"), *tail]))])
        verify = words().verify_check
    criteria = _check_criteria(project, work_id, path, item.line)
    if criteria:
        # The commands may have written to the record.
        blocks = _current_blocks(project, work_id)
        if work_id not in blocks:
            raise _stop(ongoing_path, t("{work_id}: 완료 조건을 돌리는 사이 진행 중 기록이 사라짐", work_id=work_id))
    block = blocks[work_id]
    table = words()
    facts_line = facts if facts.startswith(table.log_facts_start) else table.log_facts_text.format(facts=facts)
    block = append_to_section(block, table.section_progress, f"- {today}: {facts_line}")
    block = append_to_section(block, table.section_progress, f"- {today}: {table.log_canon_text.format(canon=canon)}")
    block = _fill_empty(block, table.section_decisions, [f"- {table.none}"])
    found = changed_files(project, work_id)
    block = _fill_empty(block, table.section_files, [("- " + ", ".join(f"`{name}`" for name in found)) if found else f"- {table.none}"])
    block = append_to_section(block, table.section_result, f"- {result}")
    review = review_sections(project, work_id)
    if review:
        shown = review[:_REVIEW_LIMIT] + ([table.more_text.format(count=len(review) - _REVIEW_LIMIT)] if len(review) > _REVIEW_LIMIT else [])
        block = append_to_section(block, table.section_result, f"- {table.result_review_text.format(sections='; '.join(shown))}")
    for line in [f"- {verify}", *criteria]:
        block = append_to_section(block, table.section_verification, line)
    change = _finish(project, work_id, block, today)
    if review:
        change = Change(change.files, change.id, [*change.notes, t("한쪽만 바뀐 포인터가 있다. 문서 절이나 구현이 아직 맞는지 다시 본다:"), *review])
    return change


def task_cancel(project: Project, work_id: str, today: str, reason: str) -> Change:
    """Cancel a task and move its record to the done document.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    path, item = _find_item(project, work_id)
    if item.status == "x":
        raise _stop(path, t("{work_id}: 이미 [x]라 취소할 수 없음", work_id=work_id), item.line)
    fragment = _fragment_of(project, work_id)
    table = words()
    if fragment is not None and fragment.state != table.running:
        raise _stop(fragment_path(project, work_id), t("{work_id}: 기록 조각이 이미 완료 상태임", work_id=work_id))
    if uses_fragments(project) and fragment is None and item.status != " ":
        raise _stop(path, t("{work_id}: 주 작업 트리에서 시작한 작업은 주 작업 트리에서 취소한다", work_id=work_id), item.line)
    if fragment is not None:
        blocks = {work_id: list(fragment.block)}
    else:
        ongoing_path = project.doc_path(ONGOING_DOC)
        _, blocks, _ = _split_records(ongoing_path, _read(ongoing_path))
    block = blocks.get(work_id) or [
        f"## {work_id} {_item_title(_read(path), work_id)}",
        "",
        f"- {table.field_started}: {today}",
        "",
        f"### {table.section_plan}",
        f"- {table.none}",
    ]
    block = append_to_section(block, table.section_progress, f"- {today}: {table.log_cancelled_text.format(reason=reason)}")
    block = _fill_empty(block, table.section_decisions, [f"- {table.none}"])
    block = _fill_empty(block, table.section_files, [f"- {table.none}"])
    block = append_to_section(block, table.section_result, f"- {table.cancelled}: {reason}")
    block = append_to_section(block, table.section_verification, f"- {table.verify_cancelled}")
    return _finish(project, work_id, block, today, f" ({table.cancelled})")


def archive_milestone(done_text: str, roadmap_text: str, milestone: int) -> tuple[str, str]:
    """Return the done document without a closed milestone's records and the archive document.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    name = next(
        (match.group(2).strip() for line in _lines(roadmap_text) if (match := _MILESTONE_LINE_RE.match(line)) and int(match.group(1)) == milestone),
        "",
    )
    header, blocks, order = _split_records(Path(DONE_DOC), done_text)

    def archived(record_id: str) -> bool:
        task = _TASK_ID_RE.fullmatch(record_id)
        return int(task.group(1)) == milestone if task else True

    moved = [blocks[key] for key in order if archived(key)]
    kept = [blocks[key] for key in order if not archived(key)]
    link = f"[M{milestone} {name}](Done-M{milestone}.md)"
    table = words()
    links_text = table.archive_links_text.format(link=link)
    paragraph = next((index for index, line in enumerate(header) if line.startswith(table.doc_intro_start)), None)
    if paragraph is not None:
        line = header[paragraph]
        links = list(_ARCHIVE_LINK_RE.finditer(line))
        if links:
            end = links[-1].end()
            line = f"{line[:end]}, {link}{line[end:]}"
        elif table.doc_list_start in line:
            at = line.index(table.doc_list_start)
            line = f"{line[:at]}{links_text}{line[at:]}"
        else:
            line = f"{line}{links_text}"
        header = header[:paragraph] + [line] + header[paragraph + 1 :]
    archive_header = [
        table.archive_title.format(milestone=milestone, name=name),
        "",
        table.archive_intro.format(milestone=milestone),
    ]
    return _join_records(header, kept, None), _join_records(archive_header, moved, None)


def task_show(project: Project, work_id: str | None) -> str:
    """Return the list of ongoing records or one record.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    ongoing_path = project.doc_path(ONGOING_DOC)
    _, blocks, order = _split_records(ongoing_path, _read(ongoing_path))
    fragments, problems = list_fragments(project)
    if problems:
        raise RecordError(problems)
    if work_id is None:
        rows = []
        for key in order:
            rows.append(t("{blocks} (시작 {started})", blocks=blocks[key][0][3:], started=_started(blocks[key])))
        for fragment in fragments:
            if fragment.state == words().running:
                rows.append(t("{block} (시작 {started}, 기록 조각)", block=fragment.block[0][3:], started=_started(list(fragment.block))))
        return "\n".join(rows) if rows else t("진행 중인 작업 없음")
    if work_id in blocks:
        return _text(blocks[work_id]).rstrip("\n")
    for fragment in fragments:
        if fragment.id == work_id:
            return _text([t("(기록 조각, {field}: {state})", field=words().field_state, state=fragment.state), *fragment.block]).rstrip("\n")
    done_path = project.doc_path(DONE_DOC)
    for path in [done_path, *sorted(done_path.parent.glob(DONE_ARCHIVE_GLOB))]:
        _, done_blocks, _ = _split_records(path, _read(path))
        if work_id in done_blocks:
            return _text(done_blocks[work_id]).rstrip("\n")
    raise _stop(ongoing_path, t("{work_id}: 진행 중·완료 기록이 없음", work_id=work_id))


def _started(block: list[str]) -> str:
    return next((line.split(":", 1)[1].strip() for line in block if line.startswith(f"- {words().field_started}:")), "")


def _closed_set(roadmap_text: str) -> set[int]:
    statuses: dict[int, list[str]] = {}
    for line in _lines(roadmap_text):
        found = _STATUS_LINE_RE.match(line)
        task = _TASK_ID_RE.fullmatch(found.group(2)) if found else None
        if task:
            statuses.setdefault(int(task.group(1)), []).append(found.group(1))
    return {milestone for milestone, marks in statuses.items() if all(mark == "x" for mark in marks)}


def _is_cancelled(block: list[str]) -> bool:
    headings = [index for index, line in enumerate(block) if line == f"### {words().section_result}"]
    if not headings:
        return False
    end = next((index for index in range(headings[0] + 1, len(block)) if block[index].startswith("### ")), len(block))
    return any(line.startswith(f"- {words().cancelled}: ") for line in block[headings[0] + 1 : end])


def _insert_done(blocks: dict[str, list[str]], order: list[str], block: list[str], work_id: str) -> None:
    """Put a done record before the first one finished on its date or earlier, keeping the latest first."""
    mine = _finished_on(block)
    at = len(order)
    if mine:
        at = next((index for index, key in enumerate(order) if (other := _finished_on(blocks[key])) and other <= mine), len(order))
    blocks[work_id] = block
    order.insert(at, work_id)


def _finished_on(block: list[str]) -> date | None:
    value = next((line.split(":", 1)[1].strip() for line in block if line.startswith(f"- {words().field_finished}:")), "")
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def task_fold(project: Project, work_ids: list[str]) -> Change:
    """Fold record fragments into the ongoing and done records and the roadmap and issue lines, then remove them.

    @doc: knowledge/semantic/design/Records.md#93-task-fold
    """
    folder = fragments_dir(project)
    if uses_fragments(project):
        raise _stop(folder, t("task fold는 주 작업 트리에서 한다. 이 worktree는 기록 조각을 쓴다"))
    fragments, problems = list_fragments(project)
    if problems:
        raise RecordError(problems)
    known = {fragment.id for fragment in fragments}
    missing = [work_id for work_id in work_ids if work_id not in known]
    if missing:
        raise _stop(folder, t("기록 조각이 없는 작업: {missing}", missing=", ".join(missing)))
    chosen = [fragment for fragment in fragments if not work_ids or fragment.id in work_ids]
    if not chosen:
        raise _stop(folder, t("합칠 기록 조각이 없음"))
    roadmap_path, issue_path = project.doc_path(ROADMAP_DOC), project.doc_path(ISSUE_DOC)
    ongoing_path, done_path = project.doc_path(ONGOING_DOC), project.doc_path(DONE_DOC)
    texts = {path: _read(path) for path in (roadmap_path, issue_path)}
    closed_before = _closed_set(texts[roadmap_path])
    header, blocks, order = _split_records(ongoing_path, _read(ongoing_path))
    done_header, done_blocks, done_order = _split_records(done_path, _read(done_path))
    files: dict[Path, str | None] = {}
    table = words()
    for fragment in chosen:
        work_path = _work_doc(project, fragment.id)
        block = list(fragment.block)
        if fragment.state == table.running:
            texts[work_path] = _set_status(texts[work_path], fragment.id, "~")
            for issue in _linked_issues(texts[issue_path], fragment.id, " "):
                texts[issue_path] = _set_status(texts[issue_path], issue, "~")
            blocks[fragment.id] = block
            order.append(fragment.id)
        else:
            texts[work_path] = _set_status(texts[work_path], fragment.id, "x", f" ({table.cancelled})" if _is_cancelled(block) else "")
            for issue in _linked_issues(texts[issue_path], fragment.id):
                texts[issue_path] = _set_status(texts[issue_path], issue, "x")
            _insert_done(done_blocks, done_order, block, fragment.id)
        files[fragment_path(project, fragment.id)] = None
    files[ongoing_path] = _join_records(_ongoing_header(header), [blocks[key] for key in order], table.none)
    done_text = _join_records(done_header, [done_blocks[key] for key in done_order], None)
    change = Change(files, ", ".join(fragment.id for fragment in chosen))
    for milestone in sorted(_closed_set(texts[roadmap_path]) - closed_before):
        archive_path = done_path.parent / f"Done-M{milestone}.md"
        if archive_path.exists():
            raise _stop(archive_path, t("M{milestone}: 보관 문서가 이미 있음", milestone=milestone))
        done_text, files[archive_path] = archive_milestone(done_text, texts[roadmap_path], milestone)
        change.notes.append(t("M{milestone}이 닫혀 완료 기록을 {name}로 보관했다", milestone=milestone, name=archive_path.name))
    files[done_path] = done_text
    for path, text in texts.items():
        if text != _read(path):
            files[path] = text
    written = {path: text for path, text in files.items() if text is not None}
    places: dict[Path, tuple[Path, str]] = {}
    for fragment in chosen:
        for path in (ongoing_path, done_path, *sorted(path for path in written if path.name.startswith("Done-M"))):
            number = next((number for number, line in iter_prose_lines(written.get(path, "")) if line == fragment.block[0]), None)
            if number is not None:
                places[fragment_path(project, fragment.id)] = (path, section_anchor(written[path], number))
                break
    files.update(relink_fragments(project, places, written))
    return change


def relink_fragments(project: Project, places: dict[Path, tuple[Path, str]], pending: dict[Path, str]) -> dict[Path, str]:
    """Return the knowledge documents whose links to folded fragments now point at the records they went into.

    places maps a fragment file to the document and heading anchor of its folded record; pending holds new texts not yet written.

    @doc: knowledge/semantic/design/Records.md#93-task-fold
    """
    targets = {path.resolve(): place for path, place in places.items()}
    if not targets:
        return {}
    skip = fragments_dir(project).resolve()
    documents = {path for path in project.knowledge_dir.rglob("*.md") if not path.resolve().is_relative_to(skip)}
    documents |= {path for path in pending if path.suffix == ".md" and not path.resolve().is_relative_to(skip)}
    changed: dict[Path, str] = {}
    for document in sorted(documents):
        text = pending[document] if document in pending else _read(document)
        prose = {number for number, _ in iter_prose_lines(text)}

        def relink(match: re.Match[str], folder: Path = document.parent) -> str:
            target = match.group(2)
            if is_external(target) or target.startswith("#"):
                return match.group(0)
            place = targets.get(Path(os.path.normpath(folder / unquote(target.partition("#")[0]))).resolve())
            if place is None:
                return match.group(0)
            relative = Path(os.path.relpath(place[0], folder)).as_posix()
            return f"{match.group(1)}({relative}#{place[1]}{match.group(3)})"

        lines = text.split("\n")
        new = [_MD_LINK_RE.sub(relink, line) if number in prose else line for number, line in enumerate(lines, start=1)]
        if new != lines:
            changed[document] = "\n".join(new)
    return changed


def _parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", type=Path, default=Path("."))
    common.add_argument("--date", default=None, help=t("기록에 쓸 날짜(YYYY-MM-DD), 기본은 오늘"))
    common.add_argument("--json", action="store_true", help=t("기계가 읽는 JSON으로 출력"))
    parser = argparse.ArgumentParser(prog="projinit task", description=t("작업의 진행 중·완료 기록을 쓴다"))
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start", parents=[common], help=t("작업을 시작한다: [~]로 바꾸고 진행 중 기록을 만든다"))
    start.add_argument("id")
    start.add_argument("--title")
    start.add_argument("--basis", help=t("근거 문서 링크"))
    start.add_argument("--refs", help=t("참고 자료"))
    start.add_argument("--issue", action="append", default=[], help=t("관련 이슈 ID"))
    start.add_argument("--plan", action="append", default=[], help=t("계획 한 줄(여러 번)"))
    log = commands.add_parser("log", parents=[common], help=t("진행 기록에 한 줄을 덧붙인다"))
    log.add_argument("id")
    log.add_argument("text")
    decide = commands.add_parser("decide", parents=[common], help=t("결정 사항에 한 줄을 덧붙인다"))
    decide.add_argument("id")
    decide.add_argument("text")
    decide.add_argument("--event", help=t("사용자 결정의 사건 ID(E<n>)"))
    files = commands.add_parser("files", parents=[common], help=t("변경 파일을 덧붙인다"))
    files.add_argument("id")
    files.add_argument("paths", nargs="*")
    files.add_argument("--from-git", action="store_true", help=t("그 기록이 처음 커밋된 뒤 바뀐 파일을 넣는다"))
    done = commands.add_parser("done", parents=[common], help=t("작업을 완료한다: 검사, 기록 채우기, 완료로 옮기기, [x], 보관"))
    done.add_argument("id")
    done.add_argument("--result", required=True, help=t("결과 한 줄"))
    done.add_argument("--facts", required=True, help=t("사실·결정 목록 절차: 올린 S ID나 올리지 않은 이유"))
    done.add_argument("--canon", required=True, help=t("정본 병합: 고친 설계·규칙 문서나 고칠 것이 없는 이유"))
    done.add_argument("--verify", help=t("이미 돌린 검증 결과. 없으면 일괄 검사를 돌린다"))
    cancel = commands.add_parser("cancel", parents=[common], help=t("작업을 취소한다"))
    cancel.add_argument("id")
    cancel.add_argument("--reason", required=True)
    show = commands.add_parser("show", parents=[common], help=t("진행 중인 작업이나 기록 하나를 보여 준다"))
    show.add_argument("id", nargs="?")
    fold = commands.add_parser("fold", parents=[common], help=t("주 작업 트리에서 기록 조각을 진행 중·완료 기록과 로드맵·이슈에 합친다"))
    fold.add_argument("ids", nargs="*", help=t("합칠 작업 ID(없으면 모든 조각)"))
    return parser


def _build(project: Project, args: argparse.Namespace, today: str) -> Change:
    if args.command == "start":
        return task_start(project, args.id, today, title=args.title, basis=args.basis, refs=args.refs, issue=args.issue, plan=args.plan)
    if args.command == "log":
        return task_append(project, args.id, words().section_progress, f"- {today}: {args.text}")
    if args.command == "decide":
        suffix = f" ({words().kind_user_decision}, {args.event})" if args.event else ""
        return task_append(project, args.id, words().section_decisions, f"- {args.text}{suffix}")
    if args.command == "files":
        names = list(args.paths) + (changed_files(project, args.id) if args.from_git else [])
        if not names:
            raise _stop(project.doc_path(ONGOING_DOC), t("{id}: 넣을 파일이 없음", id=args.id))
        return task_append(project, args.id, words().section_files, "- " + ", ".join(f"`{name}`" for name in names))
    if args.command == "done":
        return task_done(project, args.id, today, args.result, args.facts, args.verify, args.canon)
    if args.command == "fold":
        return task_fold(project, args.ids)
    return task_cancel(project, args.id, today, args.reason)


def main(argv: list[str] | None = None) -> int:
    """Run a task record command and print the result; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    args = _parser().parse_args(argv)
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    today = args.date or date.today().isoformat()
    try:
        if args.command == "show":
            shown = task_show(project, args.id)
            print(json.dumps({"ok": True, "result": {"text": shown}}, ensure_ascii=False) if args.json else shown)
            return 0
        change = _build(project, args, today)
        changed = apply_change(project, change)
    except RecordError as error:
        if args.json:
            problems = [{"path": display_path(problem.path, root), "line": problem.line, "message": problem.message} for problem in error.problems]
            print(json.dumps({"ok": False, "problems": problems}, ensure_ascii=False))
        else:
            for problem in error.problems:
                print(problem.format(root))
            print(t("task: 쓰지 않았다"))
        return 1
    if args.json:
        print(json.dumps({"ok": True, "result": {"id": change.id, "changed": changed, "notes": change.notes}}, ensure_ascii=False))
    else:
        print(f"{change.id}: {', '.join(changed)}")
        for note in change.notes:
            print(note)
    return 0


def issue_add(project: Project, title: str, today: str, light: str | None, link: str | None, hotfix: bool) -> Change:
    """Append the next issue.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    path = project.doc_path(ISSUE_DOC)
    prefix = "H" if hotfix else "I"
    items = parse_issues(path)[0] if path.is_file() else []
    number = max((int(item.id[1:]) for item in items if item.id[0] == prefix), default=0) + 1
    issue_id = f"{prefix}{number}"
    status = " "
    if link:
        if light:
            raise _stop(path, t("경량 이슈에는 연결 작업을 두지 않는다"))
        status = _find_item(project, link)[1].status
    table = words()
    lines = [f"- [{status}] {issue_id} {title}", f"  - {table.field_registered}: {today}"]
    if light:
        lines.append(f"  - {table.field_light}: {light}")
    if link:
        lines.append(f"  - {table.field_linked_task}: {link}")
    text = _read(path)
    before = _lines(text)
    if not items:
        empty = {number for number, line in iter_prose_lines(text) if line.strip() == table.no_issues}
        before = [line for number, line in enumerate(before, 1) if number not in empty]
    return Change({path: _text(before + lines)}, issue_id)


def issue_done(project: Project, issue_id: str, today: str) -> Change:
    """Close a light issue.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    path, item = _find_item(project, issue_id)
    if item.light is None:
        raise _stop(path, t("{issue_id}: 경량 이슈가 아니다. task start와 task done을 쓴다", issue_id=issue_id), item.line)
    if item.status == "x":
        raise _stop(path, t("{issue_id}: 이미 [x]", issue_id=issue_id), item.line)
    lines = _lines(_set_status(_read(path), issue_id, "x"))
    at = item.line
    while at < len(lines) and lines[at].startswith("  "):
        at += 1
    return Change({path: _text(lines[:at] + [f"  - {words().field_finished}: {today}"] + lines[at:])}, issue_id)


def _index_row(index_text: str, row: str) -> str:
    lines = _lines(index_text)
    rows = [number for number, line in enumerate(lines) if "](episodic/Events-M" in line]
    guide = [number for number, line in enumerate(lines) if line.startswith(words().events_index_start)]
    at = (rows or guide or [len(lines) - 1])[-1] + 1
    return _text(lines[:at] + [row] + lines[at:])


def event_add(project: Project, kind: str, summary: str, today: str, **options: str | None) -> Change:
    """Append the next event to the event record of the milestone in progress, or of the later milestone its task belongs to.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태
    @doc: knowledge/semantic/design/Learning.md#105-사건과-검토-대기-목록
    """
    roadmap_path = project.doc_path(ROADMAP_DOC)
    table = words()
    given, kind = kind, match_word(kind, table.event_kinds)
    if kind is None:
        raise _stop(roadmap_path, t("모르는 사건 종류: {given} ({event_kinds} 중 하나)", given=given, event_kinds=", ".join(table.event_kinds)))
    task = options.get("task") or ""
    _find_item(project, task)
    fragments = list_fragments(project)[0]
    tasks = apply_fragments(parse_roadmap(roadmap_path)[0], fragments)
    records = parse_records(project.doc_path(ONGOING_DOC))[0] + parse_records(project.doc_path(DONE_DOC))[0]
    records += [record for path in find_done_archives(project) for record in parse_records(path)[0]]
    records += [fragment_record(project, fragment) for fragment in fragments]
    milestone = event_milestone(task, current_milestones(tasks, records))
    if milestone is None:
        raise _stop(roadmap_path, t("진행 중인 마일스톤이 없어 사건을 적을 곳을 정할 수 없음"))
    by, to = options.get("by"), options.get("to")
    if kind in (table.kind_user_request, table.kind_user_decision):
        by, to = by or table.actor_user, to or table.actor_lead
    if not by or not to:
        raise _stop(roadmap_path, t("{kind}: --by와 --to가 있어야 함", kind=kind))
    lines = [
        f"- E{0} {kind}: {summary}",
        f"  - {table.field_date}: {today}",
        f"  - {table.field_task}: {task}",
        f"  - {table.field_parties}: {by} → {to}",
    ]
    if options.get("basis"):
        lines.append(f"  - {table.field_basis}: {options['basis']}")
    rule = options.get("rule")
    if rule:
        problem = rule_problem(rule, rule_sections(project))
        if problem:
            raise _stop(roadmap_path, problem)
        lines.append(f"  - {table.field_rule}: {rule.strip()}")
    if kind == table.kind_rejected:
        criterion, fix = match_word(options.get("criterion") or "", table.reject_criteria), options.get("fix")
        if criterion is None or not fix:
            raise _stop(roadmap_path, t("{kind}에는 --criterion({criteria} 중 하나)과 --fix가 있어야 함", kind=table.kind_rejected, criteria=", ".join(table.reject_criteria)))
        lines += [f"  - {table.field_reject_reason}: {criterion}", f"  - {table.field_to_fix}: {fix}"]
    number = max((event.number for path in find_event_files(project) for event in parse_events(path)[0]), default=0) + 1
    lines[0] = f"- E{number} {kind}: {summary}"
    path = project.doc_path(DONE_DOC).parent / f"Events-M{milestone}.md"
    files: dict[Path, str] = {}
    if path.is_file():
        files[path] = _text(_lines(_read(path)) + lines)
    else:
        name = _milestone_name(_read(roadmap_path), milestone)
        index = project.doc_path(INDEX_NAME)
        back = Path(os.path.relpath(index, path.parent)).as_posix()
        header = [
            table.events_title.format(milestone=milestone, name=name),
            "",
            table.events_intro.format(milestone=milestone, index=back),
            "",
        ]
        files[path] = _text(header + lines)
        if index.is_file():
            link = Path(os.path.relpath(path, index.parent)).as_posix()
            files[index] = _index_row(_read(index), table.events_index_row.format(milestone=milestone, link=link, name=name))
    return Change(files, f"E{number}")


def _milestone_name(roadmap_text: str, milestone: int) -> str:
    return next(
        (match.group(2).strip() for line in _lines(roadmap_text) if (match := _MILESTONE_LINE_RE.match(line)) and int(match.group(1)) == milestone),
        "",
    )


def _fact_lines(project: Project, kind: str, content: str, basis: list[str], today: str) -> tuple[Path, list[str], str]:
    path = project.doc_path(FACTS_DOC)
    table = words()
    given, kind = kind, match_word(kind, table.fact_kinds)
    if kind is None:
        raise _stop(path, t("모르는 사실 종류: {given} ({fact_kinds} 중 하나)", given=given, fact_kinds=", ".join(table.fact_kinds)))
    if not basis:
        raise _stop(path, t("--basis가 있어야 함(작업 ID, 사건 ID, 검토 항목 ID)"))
    if kind == table.kind_preference and not any(_EVENT_ID_RE.fullmatch(item) for item in basis):
        raise _stop(path, t("{kind}의 {field}에는 사건 ID(E<n>)가 있어야 함", kind=words().kind_preference, field=words().field_basis))
    if path.is_file():
        lines = _lines(_read(path))
        number = max((int(fact.id[1:]) for fact in parse_facts(path)[0]), default=0) + 1
    else:
        index = project.doc_path(INDEX_NAME)
        back = Path(os.path.relpath(index, path.parent)).as_posix()
        rule = Path(os.path.relpath(project.doc_path("TaskRule.md"), path.parent)).as_posix()
        lines = [table.facts_title, "", table.facts_intro.format(rule=rule, index=back), ""]
        number = 1
    fact_id = f"S{number}"
    lines += [
        f"- {fact_id} {kind}: {content}",
        f"  - {table.field_registered}: {today}",
        f"  - {table.field_basis}: {', '.join(basis)}",
        f"  - {table.field_state}: {table.valid}",
    ]
    return path, lines, fact_id


def fact_add(project: Project, kind: str, content: str, basis: list[str], today: str) -> Change:
    """Append the next item of the facts list.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    path, lines, fact_id = _fact_lines(project, kind, content, basis, today)
    return Change({path: _text(lines)}, fact_id)


def fact_replace(project: Project, old_id: str, kind: str, content: str, basis: list[str], today: str) -> Change:
    """Append a new item and mark the old one replaced by it.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    path = project.doc_path(FACTS_DOC)
    old = next((fact for fact in (parse_facts(path)[0] if path.is_file() else []) if fact.id == old_id), None)
    if old is None:
        raise _stop(path, t("{old_id}: 사실·결정 목록에 없음", old_id=old_id))
    path, lines, fact_id = _fact_lines(project, kind, content, basis, today)
    at = old.line
    table = words()
    while at < len(lines) and lines[at].startswith("  "):
        if lines[at].strip().startswith(f"- {table.field_state}:"):
            if lines[at].strip() != f"- {table.field_state}: {table.valid}":
                raise _stop(path, t("{old_id}: {field}가 {valid}가 아니라 대체할 수 없음", old_id=old_id, field=words().field_state, valid=words().valid), at + 1)
            lines[at] = f"  - {table.field_state}: {table.replaced}, {fact_id}"
        at += 1
    return Change({path: _text(lines)}, fact_id)


def _run_sections(lines: list[str]) -> tuple[int, int, int]:
    """Return the indexes of the current run heading, the end of its body and the past runs heading."""
    current = next((number for number, line in enumerate(lines) if line.strip() == f"## {words().section_current_run}"), None)
    if current is None:
        raise RecordError([Problem(Path(RUN_LOG_DOC), 1, t("'## {section}' 절 없음", section=words().section_current_run))])
    end = next((number for number in range(current + 1, len(lines)) if lines[number].startswith("## ")), len(lines))
    past = next((number for number, line in enumerate(lines) if line.strip() == f"## {words().section_past_runs}"), len(lines))
    return current, end, past


def run_command(project: Project, action: str, today: str, **options: str | None) -> Change:
    """Start, stop, resume or end the current autonomous run.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    path = project.doc_path(RUN_LOG_DOC)
    table = words()
    state, reason = f"- {table.field_state}:", f"- {table.field_stop_reason}:"
    if path.is_file():
        lines = _lines(_read(path))
    else:
        index = project.doc_path(INDEX_NAME)
        back = Path(os.path.relpath(index, path.parent)).as_posix()
        rule = Path(os.path.relpath(project.doc_path("TaskRule.md"), path.parent)).as_posix()
        lines = [
            table.run_log_title,
            "",
            table.run_log_intro.format(rule=rule, index=back),
            "",
            f"## {table.section_current_run}",
            "",
            table.none,
            "",
            f"## {table.section_past_runs}",
        ]
    current, end, past = _run_sections(lines)
    body = [line for line in lines[current + 1 : end] if line.strip()]
    fields = {line[2:].split(":", 1)[0]: line.split(":", 1)[1].strip() for line in body if line.startswith("- ") and ":" in line}
    running = body != [table.none] and bool(body)
    if action == "start":
        if running:
            raise _stop(path, t("이미 {section}이 있음. run end로 마치거나 run resume으로 잇는다", section=words().section_current_run), current + 1)
        new_body = [
            f"- {table.field_scope}: {options.get('start')} ~ {options.get('end')}",
            f"- {table.field_started}: {today}",
            f"{state} {table.running}",
        ]
    elif not running:
        raise _stop(path, t("{section}이 없음. run start로 시작한다", section=words().section_current_run), current + 1)
    elif action == "stop":
        if fields.get(table.field_state) != table.running:
            raise _stop(path, t("{section}이 {running} 상태가 아님", section=words().section_current_run, running=words().running), current + 1)
        new_body = [line for line in body if not line.startswith((state, reason))] + [f"{state} {table.stopped}", f"{reason} {options.get('reason')}"]
    elif action == "resume":
        if fields.get(table.field_state) != table.stopped:
            raise _stop(path, t("{section}이 {stopped} 상태가 아님", section=words().section_current_run, stopped=words().stopped), current + 1)
        new_body = [line for line in body if not line.startswith((state, reason))] + [f"{state} {table.running}"]
    else:
        note = f" {options['note']}" if options.get("note") else ""
        summary = f"- {fields.get(table.field_started, today)} ~ {today}, {fields.get(table.field_scope, '')}: {table.run_finished}.{note}"
        new_lines = lines[: current + 1] + ["", table.none, ""] + lines[end:]
        _, _, past = _run_sections(new_lines)
        if past >= len(new_lines):
            new_lines += [f"## {table.section_past_runs}"]
            past = len(new_lines) - 1
        rest = new_lines[past + 1 :]
        while rest and not rest[0].strip():
            rest.pop(0)
        new_lines = new_lines[: past + 1] + ["", summary] + rest
        return Change({path: _text(new_lines)}, "")
    return Change({path: _text(lines[: current + 1] + [""] + new_body + [""] + lines[end:])}, "")


def _command_parser(group: str) -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", type=Path, default=Path("."))
    common.add_argument("--date", default=None, help=t("기록에 쓸 날짜(YYYY-MM-DD), 기본은 오늘"))
    common.add_argument("--json", action="store_true", help=t("기계가 읽는 JSON으로 출력"))
    titles = {"issue": t("이슈를 등록하고 경량 이슈를 닫는다"), "event": t("사건 기록에 사건을 적는다"), "fact": t("사실·결정 목록에 항목을 올린다"), "run": t("자율 실행 기록을 쓴다")}
    parser = argparse.ArgumentParser(prog=f"projinit {group}", description=titles[group])
    commands = parser.add_subparsers(dest="command", required=True)
    if group == "issue":
        add = commands.add_parser("add", parents=[common], help=t("다음 번호의 이슈를 등록한다"))
        add.add_argument("title")
        add.add_argument("--light", help=t("경량 이슈의 결과 한 줄"))
        add.add_argument("--link", help=t("연결 작업 ID"))
        add.add_argument("--hotfix", action="store_true", help=t("H 이슈로 등록한다"))
        done = commands.add_parser("done", parents=[common], help=t("경량 이슈를 닫는다"))
        done.add_argument("id")
    elif group == "event":
        add = commands.add_parser("add", parents=[common], help=t("다음 번호의 사건을 적는다"))
        add.add_argument("kind", help=", ".join(words().event_kinds))
        add.add_argument("summary")
        add.add_argument("--task", required=True, help=t("관련 작업 ID"))
        add.add_argument("--by", help=t("누가(사용자 요청·결정은 기본 사용자)"))
        add.add_argument("--to", help=t("누구에게(사용자 요청·결정은 기본 리드)"))
        add.add_argument("--basis", help=t("근거 링크"))
        add.add_argument("--criterion", help=t("반려 기준"))
        add.add_argument("--fix", help=t("반려의 고칠 점"))
        add.add_argument("--rule", help=t("규칙과 다르게 정했거나 규칙 때문에 우회한 사건의 규칙 항목 ID(예: TaskRule#4.10)"))
    elif group == "fact":
        add = commands.add_parser("add", parents=[common], help=t("다음 번호의 항목을 올린다"))
        add.add_argument("kind", help=", ".join(words().fact_kinds))
        add.add_argument("content")
        add.add_argument("--basis", nargs="+", required=True, help=t("작업 ID, 사건 ID, 검토 항목 ID"))
        replace = commands.add_parser("replace", parents=[common], help=t("새 항목을 올리고 옛 항목을 대체됨으로 바꾼다"))
        replace.add_argument("old")
        replace.add_argument("kind", help=", ".join(words().fact_kinds))
        replace.add_argument("content")
        replace.add_argument("--basis", nargs="+", required=True)
    else:
        start = commands.add_parser("start", parents=[common], help=t("지금 실행을 적는다"))
        start.add_argument("start")
        start.add_argument("end")
        stop = commands.add_parser("stop", parents=[common], help=t("지금 실행을 멈춘다"))
        stop.add_argument("--reason", required=True)
        commands.add_parser("resume", parents=[common], help=t("멈춘 실행을 다시 진행한다"))
        end = commands.add_parser("end", parents=[common], help=t("지금 실행을 지난 실행으로 옮긴다"))
        end.add_argument("--note")
    return parser


def _build_command(project: Project, group: str, args: argparse.Namespace, today: str) -> Change:
    if group == "issue":
        if args.command == "add":
            return issue_add(project, args.title, today, args.light, args.link, args.hotfix)
        return issue_done(project, args.id, today)
    if group == "event":
        return event_add(project, args.kind, args.summary, today, task=args.task, by=args.by, to=args.to, basis=args.basis, criterion=args.criterion, fix=args.fix, rule=args.rule)
    if group == "fact":
        if args.command == "add":
            return fact_add(project, args.kind, args.content, args.basis, today)
        return fact_replace(project, args.old, args.kind, args.content, args.basis, today)
    return run_command(project, args.command, today, start=getattr(args, "start", None), end=getattr(args, "end", None), reason=getattr(args, "reason", None), note=getattr(args, "note", None))


def _report(project_root: Path, args: argparse.Namespace, run: Callable[[], Change], label: str) -> int:
    try:
        change = run()
        changed = apply_change(load_project(project_root), change)
    except RecordError as error:
        if args.json:
            problems = [{"path": display_path(problem.path, project_root), "line": problem.line, "message": problem.message} for problem in error.problems]
            print(json.dumps({"ok": False, "problems": problems}, ensure_ascii=False))
        else:
            for problem in error.problems:
                print(problem.format(project_root))
            print(t("{label}: 쓰지 않았다", label=label))
        return 1
    if args.json:
        print(json.dumps({"ok": True, "result": {"id": change.id, "changed": changed, "notes": change.notes}}, ensure_ascii=False))
    else:
        print(f"{change.id + ': ' if change.id else ''}{', '.join(changed)}")
        for note in change.notes:
            print(note)
    return 0


def command_main(group: str, argv: list[str] | None = None) -> int:
    """Run an issue, event, fact or run command and print the result; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    """
    args = _command_parser(group).parse_args(argv)
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    today = args.date or date.today().isoformat()
    return _report(root, args, lambda: _build_command(project, group, args, today), group)


if __name__ == "__main__":
    sys.exit(main())
