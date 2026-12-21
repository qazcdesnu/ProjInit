"""Read and write the record fragments that linked worktrees use instead of the shared record documents.

This module must not import check_tasks or records, because both of them use it.

@doc: knowledge/semantic/design/Orca.md#4-작업별-기록-조각
"""

import posixpath
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from projinit.config import Project
from projinit.doclib import Problem, is_external, iter_prose_lines
from projinit.managed import git_env

# @doc: knowledge/semantic/design/Orca.md#42-형식
FRAGMENT_DIR = "tasks"
# @doc: knowledge/semantic/design/Orca.md#42-형식
IN_PROGRESS = "진행"
# @doc: knowledge/semantic/design/Orca.md#42-형식
FINISHED = "완료"

_ID_RE = re.compile(r"M(\d+)-T(\d+)|([IH])(\d+)")
_HEADING_RE = re.compile(r"^## (\S+) \S")
_STATE_RE = re.compile(r"^- 상태:\s*(.*?)\s*$")
# Inline code comes first so that a link shown inside it is left alone.
_LINK_RE = re.compile(r"(?P<code>(?P<tick>`+).+?(?P=tick))|(?P<head>\[[^\]]*\]\()(?P<target>[^)\s]+)")


class FragmentError(Exception):
    """A fragment that cannot be read or written, with its problems.

    @doc: knowledge/semantic/design/Orca.md#43-함수
    """

    def __init__(self, problems: list[Problem]) -> None:
        super().__init__("; ".join(problem.message for problem in problems))
        self.problems = problems


@dataclass(frozen=True)
class Fragment:
    """The record of one task: its state, and the same lines the ongoing or done document would hold.

    @doc: knowledge/semantic/design/Orca.md#42-형식
    """

    id: str
    state: str
    block: tuple[str, ...]


def is_linked_worktree(root: Path) -> bool:
    """Return whether a folder is in a linked git worktree, not in the main working tree.

    @doc: knowledge/semantic/design/Orca.md#41-쓰는-곳
    """
    try:
        shown = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--git-dir", "--git-common-dir"],
            capture_output=True,
            encoding="utf-8",
            env=git_env(),
        )
    except OSError:
        return False
    paths = shown.stdout.splitlines()
    if shown.returncode != 0 or len(paths) != 2:
        return False
    own, common = ((root / path).resolve() for path in paths)
    return own != common


def uses_fragments(project: Project) -> bool:
    """Return whether records of this working tree go to fragments: Orca is on and the worktree is linked.

    @doc: knowledge/semantic/design/Orca.md#41-쓰는-곳
    """
    return project.config.orca and is_linked_worktree(project.root)


def fragments_dir(project: Project) -> Path:
    """Return the folder of the fragments.

    @doc: knowledge/semantic/design/Orca.md#42-형식
    """
    return project.knowledge_dir / "episodic" / FRAGMENT_DIR


def fragment_path(project: Project, work_id: str) -> Path:
    """Return the fragment file of a work ID, refusing anything that is not one.

    @doc: knowledge/semantic/design/Orca.md#43-함수
    """
    folder = fragments_dir(project)
    if not _ID_RE.fullmatch(work_id):
        raise FragmentError([Problem(folder, 1, f"작업 ID 형식 오류: {work_id}")])
    return folder / f"{work_id}.md"


def _rebase_links(lines: list[str], base: str) -> list[str]:
    """Return the lines with relative link targets joined to a base, leaving code alone."""

    def moved(match: re.Match[str]) -> str:
        target = match.group("target")
        if target is None or is_external(target) or target.startswith(("#", "/")):
            return match.group(0)
        path, mark, anchor = target.partition("#")
        slash = "/" if path.endswith("/") else ""
        return f"{match.group('head')}{posixpath.normpath(posixpath.join(base, path))}{slash}{mark}{anchor}"

    prose = {number for number, _ in iter_prose_lines("\n".join(lines))}
    return [_LINK_RE.sub(moved, line) if number in prose else line for number, line in enumerate(lines, 1)]


def _trimmed(lines: list[str]) -> list[str]:
    lines = list(lines)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def render_fragment(fragment: Fragment) -> str:
    """Return the file text of a fragment, with links rewritten for the fragment folder.

    @doc: knowledge/semantic/design/Orca.md#42-형식
    """
    block = _rebase_links(_trimmed(list(fragment.block)), "..")
    body = block[1:]
    while body and not body[0].strip():
        body.pop(0)
    head = [
        f"# {fragment.id} 작업 기록 조각",
        "",
        "이 문서는 worktree에서 한 작업 하나의 기록이다. 병합한 뒤 기록 명령이 진행 중·완료 기록에 합치고 지운다. "
        "전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.",
        "",
    ]
    return "\n".join([*head, *block[:1], "", f"- 상태: {fragment.state}", *body]) + "\n"


def parse_fragment(path: Path, text: str | None = None) -> tuple[Fragment | None, list[Problem]]:
    """Read a fragment, from the given text if any; return None with the problems when it is malformed.

    @doc: knowledge/semantic/design/Orca.md#43-함수
    """
    if not _ID_RE.fullmatch(path.stem):
        return None, [Problem(path, 1, f"기록 조각의 파일 이름이 작업 ID가 아님: {path.name}")]
    if text is None:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            return None, [Problem(path, 1, f"기록 조각을 읽을 수 없음: {error}")]
    headings = [(number, line) for number, line in iter_prose_lines(text) if line.startswith("## ")]
    if len(headings) != 1:
        return None, [Problem(path, 1, f"기록 조각에는 '## <작업 ID> <제목>' 기록이 하나여야 함 ({len(headings)}개)")]
    start, heading = headings[0]
    match = _HEADING_RE.match(heading)
    if not match or match.group(1) != path.stem:
        return None, [Problem(path, start, f"기록 조각의 제목이 파일 이름과 다름: '## {path.stem} <제목>'이어야 함")]
    lines = text.splitlines()
    at = next((index for index in range(start, len(lines)) if lines[index].strip()), start)
    state = _STATE_RE.match(lines[at]) if at < len(lines) else None
    if not state or state.group(1) not in (IN_PROGRESS, FINISHED):
        return None, [Problem(path, start, f"기록 조각의 첫 필드는 '- 상태: {IN_PROGRESS}'이나 '- 상태: {FINISHED}'여야 함")]
    block = _rebase_links(_trimmed([lines[start - 1], "", *lines[at + 1 :]]), FRAGMENT_DIR)
    return Fragment(path.stem, state.group(1), tuple(block)), []


def read_fragment(project: Project, work_id: str) -> Fragment | None:
    """Return the fragment of a work ID, or None when there is none; raise when it is malformed.

    @doc: knowledge/semantic/design/Orca.md#43-함수
    """
    path = fragment_path(project, work_id)
    if not path.is_file():
        return None
    fragment, problems = parse_fragment(path)
    if fragment is None:
        raise FragmentError(problems)
    return fragment


def write_fragment(project: Project, fragment: Fragment) -> Path:
    """Write a fragment after checking that it can be read back; return its path.

    @doc: knowledge/semantic/design/Orca.md#43-함수
    """
    path = fragment_path(project, fragment.id)
    text = render_fragment(fragment)
    _, problems = parse_fragment(path, text)
    if problems:
        raise FragmentError(problems)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def _order(path: Path) -> tuple[int, str, int, int, str]:
    match = _ID_RE.fullmatch(path.stem)
    if not match:
        return 2, "", 0, 0, path.stem
    if match.group(3):
        return 1, match.group(3), int(match.group(4)), 0, path.stem
    return 0, "", int(match.group(1)), int(match.group(2)), path.stem


def list_fragments(project: Project) -> tuple[list[Fragment], list[Problem]]:
    """Return the readable fragments in work ID order, and the problems of the others.

    @doc: knowledge/semantic/design/Orca.md#43-함수
    """
    fragments: list[Fragment] = []
    problems: list[Problem] = []
    for path in sorted(fragments_dir(project).glob("*.md"), key=_order):
        fragment, found = parse_fragment(path)
        problems += found
        if fragment is not None:
            fragments.append(fragment)
    return fragments, problems
