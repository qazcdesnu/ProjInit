"""The blackboard of a lead and worker team: its format check and the hook that hands it to workers.

@doc: knowledge/semantic/design/Checkers.md#20-blackboard
"""

import hashlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from projinit.config import ConfigError, Project, load_project
from projinit.doclib import Problem

# @doc: knowledge/semantic/design/Checkers.md#20-blackboard
BOARD_DOC = "Board.md"

_SECTIONS = ("맡긴 일", "공유 요약")
_FIELDS = ("목표", "범위", "완료 조건", "참고")
_ASSIGN_RE = re.compile(r"^### (\S+) → (\S+)\s*$")
_FIELD_RE = re.compile(r"^- ([^:]+): (.*)$")
_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_EVALUATOR = "evaluator"


@dataclass(frozen=True)
class Assignment:
    """One assigned piece of work on the blackboard.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    """

    id: str
    role: str
    line: int
    fields: dict[str, str]


def parse_board(path: Path) -> tuple[list[Assignment], list[Problem]]:
    """Return the assignments of a blackboard and its format problems.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    problems: list[Problem] = []
    if not lines or lines[0].strip() != "# blackboard":
        problems.append(Problem(path, 1, "blackboard는 '# blackboard' 줄로 시작해야 함"))
    sections: list[tuple[str, int, list[tuple[int, str]]]] = []
    fence = False
    for number, line in enumerate(lines, start=1):
        fence_line = bool(_FENCE_RE.match(line))
        if fence_line:
            fence = not fence
        if not fence and not fence_line and line.startswith("## "):
            sections.append((line[3:].strip(), number, []))
        elif sections:
            # Lines of a code block count as content but are never headings or fields.
            sections[-1][2].append((number, "\u0000" if fence or fence_line else line))
    names = [name for name, _, _ in sections]
    if names != list(_SECTIONS):
        problems.append(Problem(path, sections[0][1] if sections else 1, f"blackboard의 절은 차례로 {', '.join(_SECTIONS)}여야 함 (지금: {', '.join(names) or '없음'})"))
    assignments: list[Assignment] = []
    for name, line, body in sections:
        content = [(number, text) for number, text in body if text.strip()]
        if not content:
            problems.append(Problem(path, line, f"빈 절은 본문에 '없음' 한 줄을 둔다: {name}"))
            continue
        if [text.strip() for _, text in content] == ["없음"]:
            continue
        if name == _SECTIONS[0]:
            parsed, found = _assignments(path, content)
            assignments += parsed
            problems += found
    return assignments, problems


def _assignments(path: Path, content: list[tuple[int, str]]) -> tuple[list[Assignment], list[Problem]]:
    assignments: list[Assignment] = []
    problems: list[Problem] = []
    current: Assignment | None = None
    for number, text in content:
        if text.startswith("### "):
            match = _ASSIGN_RE.match(text)
            if not match:
                problems.append(Problem(path, number, "맡긴 일 제목은 '### <작업 ID> → <역할>'이어야 함"))
                current = None
                continue
            current = Assignment(match.group(1), match.group(2), number, {})
            assignments.append(current)
        elif current is not None and (field := _FIELD_RE.match(text)):
            current.fields[field.group(1).strip()] = field.group(2).strip()
    for assignment in assignments:
        missing = [field for field in _FIELDS if not assignment.fields.get(field)]
        if missing:
            problems.append(Problem(path, assignment.line, f"맡긴 일 {assignment.id} → {assignment.role}에 필드 없음: {', '.join(missing)}"))
    return assignments, problems


def check_board(path: Path, assignments: list[Assignment], known: set[str], roles: set[str]) -> list[Problem]:
    """Return problems with the work IDs and roles of the assignments.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    """
    problems: list[Problem] = []
    seen: set[tuple[str, str]] = set()
    for assignment in assignments:
        if assignment.id not in known:
            problems.append(Problem(path, assignment.line, f"로드맵·이슈에 없는 작업 ID: {assignment.id}"))
        if assignment.role not in roles:
            problems.append(Problem(path, assignment.line, f"설정에 없는 역할: {assignment.role}"))
        key = (assignment.id, assignment.role)
        if key in seen:
            problems.append(Problem(path, assignment.line, f"맡긴 일이 두 번 나옴: {assignment.id} → {assignment.role}"))
        seen.add(key)
    return problems


def board_context(project: Project, event: dict) -> str | None:
    """Return the blackboard text to hand to the agent of a hook event, or None.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    """
    team = project.config.team
    agent_type = event.get("agent_type") or ""
    agent_id = event.get("agent_id") or ""
    if not team.enabled or not agent_type or not agent_id:
        return None
    if agent_type != _EVALUATOR and agent_type not in {role.name for role in team.roles}:
        return None
    path = project.doc_path(BOARD_DOC)
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    seen = team_state_dir(project) / "seen" / re.sub(r"[^A-Za-z0-9_.-]", "_", agent_id)
    starting = event.get("hook_event_name") == "SubagentStart"
    if not starting and seen.is_file() and seen.read_text(encoding="utf-8").strip() == digest:
        return None
    seen.parent.mkdir(parents=True, exist_ok=True)
    seen.write_text(digest + "\n", encoding="utf-8")
    relative = path.relative_to(project.root).as_posix()
    return f"리드의 blackboard({relative})가 {'지금 이렇다' if starting else '바뀌었다'}. 리드의 공식 지시다. 자기 역할({agent_type})의 맡긴 일을 따른다.\n\n{text}"


def team_state_dir(project: Project) -> Path:
    """Return the folder inside the git directory where the team hooks keep their state.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    """
    found = subprocess.run(
        ["git", "-C", str(project.root), "rev-parse", "--git-dir"], capture_output=True, encoding="utf-8"
    )
    git_dir = Path(found.stdout.strip()) if found.returncode == 0 and found.stdout.strip() else Path(".git")
    if not git_dir.is_absolute():
        git_dir = project.root / git_dir
    return git_dir / "projinit" / "team"


def sync_team_spec(project: Project, event: dict) -> list[str]:
    """Rewrite the common files when an edit tool changed the team spec; return the changed paths.

    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    @stub: I43
    """
    raise NotImplementedError


def team_board_main(argv: list[str] | None = None) -> int:
    """Run the team-board hook on the JSON from stdin; always return 0.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    """
    try:
        event = json.loads(sys.stdin.read() or "{}")
        root = Path(argv[0] if argv else event.get("cwd") or ".")
        text = board_context(load_project(root), event)
    except (ConfigError, OSError, ValueError):
        return 0
    if text:
        output = {"hookSpecificOutput": {"hookEventName": event.get("hook_event_name", "PostToolUse"), "additionalContext": text}}
        print(json.dumps(output, ensure_ascii=False))
    return 0
