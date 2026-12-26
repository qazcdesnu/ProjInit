"""List work with its fields, find what can start now and run done criteria.

@doc: knowledge/semantic/design/Tasks.md#4-projinit-tasks
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

from projinit.check_tasks import (
    ISSUE_DOC,
    REVIEW_DOC,
    ROADMAP_DOC,
    WorkItem,
    apply_fragments,
    check_dependencies,
    parse_issues,
    parse_reviews,
    parse_roadmap,
)
from projinit.config import ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem, display_path, problem_count
from projinit.fragments import list_fragments
from projinit.lang import t, words
from projinit.system import end_process_tree, shell_arguments

# @doc: knowledge/semantic/design/Tasks.md#5-완료-조건-실행
CRITERION_TIMEOUT = 600
_OUTPUT_BYTES = 8000
_OUTPUT_LINES = 12
_MILESTONE_ID_RE = re.compile(r"(M\d+)-T\d+")


class TaskDocsError(Exception):
    """The roadmap, issues or review queue cannot be read without problems.

    @doc: knowledge/semantic/design/Tasks.md#4-projinit-tasks
    """

    def __init__(self, problems: list[Problem]):
        super().__init__("; ".join(problem.message for problem in problems))
        self.problems = problems


@dataclass(frozen=True)
class TaskView:
    """A work item with its dependencies resolved and its write scope compared to work in progress.

    @doc: knowledge/semantic/design/Tasks.md#4-projinit-tasks
    """

    item: WorkItem
    waiting_for: tuple[str, ...] = ()
    stopped_by: tuple[str, ...] = ()
    conflicts_with: tuple[str, ...] = ()

    @property
    def scope_known(self) -> bool:
        return bool(self.item.write_scope)

    @property
    def ready(self) -> bool:
        startable = self.item.status == " " and self.item.light is None and self.item.link is None
        return startable and not (self.waiting_for or self.stopped_by or self.conflicts_with)

    def as_json(self) -> dict[str, object]:
        milestone = _MILESTONE_ID_RE.fullmatch(self.item.id)
        return {
            "id": self.item.id,
            "title": self.item.title,
            "status": self.item.status,
            "milestone": milestone.group(1) if milestone else None,
            "depends_on": list(self.item.depends_on),
            "write_scope": list(self.item.write_scope),
            "scope_known": self.scope_known,
            "done_criteria": list(self.item.done_criteria),
            "branch": f"{self.item.id.lower()}-work",
            "conflicts_with": list(self.conflicts_with),
        }

    def describe(self) -> str:
        notes = []
        if self.waiting_for:
            notes.append(t("기다리는 의존 {ids}", ids=", ".join(self.waiting_for)))
        if self.stopped_by:
            notes.append(f"{words().stopped} {', '.join(self.stopped_by)}")
        if self.conflicts_with:
            notes.append(t("쓰기 범위 겹침 {ids}", ids=", ".join(self.conflicts_with)))
        if self.item.status != "x" and not self.scope_known:
            notes.append(t("쓰기 범위 모름"))
        return f"- [{self.item.status}] {self.item.id} {self.item.title}" + (f" ({'; '.join(notes)})" if notes else "")


def _read_items(project: Project) -> tuple[list[WorkItem], list[Problem]]:
    items: list[WorkItem] = []
    problems: list[Problem] = []
    for name, parse in ((ROADMAP_DOC, parse_roadmap), (ISSUE_DOC, parse_issues)):
        path = project.doc_path(name)
        if not path.is_file():
            problems.append(Problem(path, 1, t("작업 관리 문서 없음")))
            continue
        found, found_problems = parse(path)
        items += found
        problems += found_problems
    fragments, fragment_problems = list_fragments(project)
    return apply_fragments(items, fragments), problems + fragment_problems


def _stopped_work(project: Project) -> tuple[dict[str, list[str]], list[Problem]]:
    """Return the IDs of unreviewed stop items by the work they stop."""
    path = project.doc_path(REVIEW_DOC)
    if not path.is_file():
        return {}, []
    reviews, problems = parse_reviews(path)
    stopped: dict[str, list[str]] = {}
    for review in reviews:
        if review.status == " " and review.fields.get(words().stopped):
            stopped.setdefault(review.fields.get(words().field_task, ""), []).append(review.id)
    return stopped, problems


def unfinished_dependencies(project: Project, item: WorkItem) -> list[tuple[str, str]]:
    """Return the dependencies of a work item that are not done, with their status marks.

    @doc: knowledge/semantic/design/Tasks.md#2-의존과-시작
    """
    if not item.depends_on:
        return []
    return _unfinished(item, {other.id: other.status for other in _read_items(project)[0]})


def _unfinished(item: WorkItem, statuses: dict[str, str]) -> list[tuple[str, str]]:
    return [(target, statuses.get(target, t("없음"))) for target in item.depends_on if statuses.get(target) != "x"]


def load_tasks(project: Project) -> list[TaskView]:
    """Return every roadmap task and issue in document order with what keeps it from starting.

    @doc: knowledge/semantic/design/Tasks.md#4-projinit-tasks
    """
    items, problems = _read_items(project)
    stopped, review_problems = _stopped_work(project)
    problems += check_dependencies(items) + review_problems
    if problems:
        raise TaskDocsError(problems)
    statuses = {item.id: item.status for item in items}
    running = [item for item in items if item.status == "~"]
    views = []
    for item in items:
        if item.status == "x":
            views.append(TaskView(item))
            continue
        conflicts = [
            other.id for other in running if other.id != item.id and scopes_overlap(item.write_scope, other.write_scope)
        ]
        waiting = [target for target, _ in _unfinished(item, statuses)]
        views.append(TaskView(item, tuple(waiting), tuple(stopped.get(item.id, ())), tuple(conflicts)))
    return views


def ready_tasks(project: Project) -> list[TaskView]:
    """Return the work that can start now.

    @doc: knowledge/semantic/design/Tasks.md#4-projinit-tasks
    """
    return [view for view in load_tasks(project) if view.ready]


def scopes_overlap(first: tuple[str, ...], second: tuple[str, ...]) -> bool:
    """Return whether some path may match a glob of both scopes; false only when that is certain.

    @doc: knowledge/semantic/design/Tasks.md#3-쓰기-범위-겹침
    """
    return any(_globs_meet(one, other) for left in first for right in second for one in _widen(left) for other in _widen(right))


def _widen(glob: str) -> list[str | None]:
    """Return the globs to compare for one glob; None stands for a glob that may match anything."""
    parts = [part for part in glob.strip().casefold().split("/") if part not in ("", ".")]
    if not parts or ".." in parts:
        return [None]
    path = "/".join(parts)
    # A name with an extension is a file; any other plain name may be a folder written without "/**".
    folder = not re.search(r"[*?]|.\.", parts[-1])
    return [path, f"{path}/**"] if folder else [path]


# One step of a glob automaton: the symbol it reads ("" any, "^" any but "/", else that character) and the next state.
_Step = tuple[str, int]


def _automaton(glob: str) -> tuple[list[list[_Step]], list[list[int]]]:
    """Return, for each state, its reading steps and the states it reaches without reading."""
    steps: list[list[_Step]] = []
    jumps: list[list[int]] = []

    def add(step: list[_Step], jump: list[int]) -> None:
        steps.append(step)
        jumps.append(jump)

    index = 0
    while index < len(glob):
        state = len(steps)
        if glob.startswith("**/", index):
            # (?:.*/)? takes two states: skip it, or read anything up to a slash.
            add([], [state + 1, state + 2])
            add([("", state + 1), ("/", state + 2)], [])
            index += 3
        elif glob.startswith("**", index):
            add([("", state)], [state + 1])
            index += 2
        elif glob[index] == "*":
            add([("^", state)], [state + 1])
            index += 1
        else:
            add([("^" if glob[index] == "?" else glob[index], state + 1)], [])
            index += 1
    add([], [])
    return steps, jumps


def _symbols_meet(first: str, second: str) -> bool:
    if not first or not second or first == second:
        return True
    return "^" in (first, second) and "/" not in (first, second)


def _globs_meet(first: str | None, second: str | None) -> bool:
    """Return whether one path can match both globs."""
    if first is None or second is None:
        return True
    (steps_a, jumps_a), (steps_b, jumps_b) = _automaton(first), _automaton(second)
    goal = (len(steps_a) - 1, len(steps_b) - 1)
    seen = {(0, 0)}
    stack = [(0, 0)]
    while stack:
        a, b = stack.pop()
        if (a, b) == goal:
            return True
        reached = [(jump, b) for jump in jumps_a[a]] + [(a, jump) for jump in jumps_b[b]]
        reached += [
            (next_a, next_b)
            for symbol_a, next_a in steps_a[a]
            for symbol_b, next_b in steps_b[b]
            if _symbols_meet(symbol_a, symbol_b)
        ]
        for pair in reached:
            if pair not in seen:
                seen.add(pair)
                stack.append(pair)
    return False


@dataclass(frozen=True)
class CriterionResult:
    """The outcome of one done criterion command.

    @doc: knowledge/semantic/design/Tasks.md#5-완료-조건-실행
    """

    command: str
    returncode: int | None
    output: str = ""
    timed_out: bool = False

    @property
    def passed(self) -> bool:
        return self.returncode == 0 and not self.timed_out

    def describe(self) -> str:
        reason = t("시간 초과") if self.timed_out else t("종료 코드 {returncode}", returncode=self.returncode)
        tail = "\n".join(self.output.rstrip().splitlines()[-_OUTPUT_LINES:])
        return t("완료 조건 실패({reason}): {command}", reason=reason, command=self.command) + (f"\n{tail}" if tail else "")


def work_criteria(project: Project, work_id: str) -> list[str]:
    """Return the commands that must pass to finish a work item and the issues that close with it.

    @doc: knowledge/semantic/design/Tasks.md#5-완료-조건-실행
    """
    items = _read_items(project)[0]
    own = [item for item in items if item.id == work_id]
    if not own:
        raise ValueError(t("로드맵이나 이슈에 없는 작업 ID: {work_id}", work_id=work_id))
    linked = [item for item in items if item.link == work_id and item.status != "x"]
    return list(dict.fromkeys(command for item in own + linked for command in item.done_criteria))


def run_criteria(project: Project, work_id: str, timeout: float = CRITERION_TIMEOUT) -> list[CriterionResult]:
    """Run every done criterion of a work item at the repository root, continuing past failures.

    @doc: knowledge/semantic/design/Tasks.md#5-완료-조건-실행
    """
    return [_run_command(command, project.root, timeout) for command in work_criteria(project, work_id)]


def _run_command(command: str, root: Path, timeout: float) -> CriterionResult:
    with tempfile.TemporaryFile() as output:
        process = subprocess.Popen(
            **shell_arguments(command),
            cwd=root,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            process.wait(timeout)
        except subprocess.TimeoutExpired:
            end_process_tree(process)
            return CriterionResult(command, None, _tail(output), timed_out=True)
        except BaseException:
            # The command runs in its own session, so Ctrl-C does not reach it.
            end_process_tree(process)
            raise
        return CriterionResult(command, process.returncode, _tail(output))


def _tail(output: BinaryIO) -> str:
    size = output.seek(0, os.SEEK_END)
    output.seek(max(0, size - _OUTPUT_BYTES))
    return output.read().decode("utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    """Print the work list, or only what can start now; return the exit code.

    @doc: knowledge/semantic/design/Tasks.md#4-projinit-tasks
    """
    parser = argparse.ArgumentParser(prog="projinit tasks", description=t("작업의 상태, 의존, 쓰기 범위, 완료 조건을 보여 준다"))
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--ready", action="store_true", help=t("지금 시작할 수 있는 작업만"))
    parser.add_argument("--json", action="store_true", help=t("기계가 읽는 JSON으로 출력"))
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    try:
        views = load_tasks(project)
    except TaskDocsError as error:
        if args.json:
            problems = [{"path": display_path(problem.path, root), "line": problem.line, "message": problem.message} for problem in error.problems]
            print(json.dumps({"ok": False, "problems": problems}, ensure_ascii=False))
        else:
            for problem in error.problems:
                print(problem.format(root))
            print(problem_count("tasks", len(error.problems)))
        return 1
    unknown = [view.item.id for view in views if view.item.status == "~" and view.item.link is None and not view.scope_known]
    shown = [view for view in views if view.ready] if args.ready else views
    if args.json:
        print(json.dumps({"ok": True, "result": [view.as_json() for view in shown], "unknown_scopes": unknown}, ensure_ascii=False))
        return 0
    for view in shown:
        print(view.describe())
    print(t("tasks: 시작할 수 있는 작업 {count}개", count=len(shown)) if args.ready else t("tasks: 작업 {count}개", count=len(shown)))
    if unknown:
        print(t("tasks: 쓰기 범위를 모르는 진행 중 작업: {unknown}. 다른 작업과 겹칠 수 있다", unknown=", ".join(unknown)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
