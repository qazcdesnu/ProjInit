"""The blackboard of a lead and worker team: its format check and the hook that hands it to workers.

@doc: knowledge/semantic/design/Checkers.md#20-blackboard
"""

import hashlib
import json
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from projinit.config import CONFIG_FILE, ConfigError, Project, load_project, role_of, slot_names
from projinit.doclib import Problem
from projinit.lang import t, words

# @doc: knowledge/semantic/design/Checkers.md#20-blackboard
BOARD_DOC = "Board.md"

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
        problems.append(Problem(path, 1, t("blackboard는 '# blackboard' 줄로 시작해야 함")))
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
    table = words()
    expected = (table.section_assignments, table.section_shared)
    if names != list(expected):
        problems.append(Problem(path, sections[0][1] if sections else 1, t("blackboard의 절은 차례로 {expected}여야 함 (지금: {names})", expected=", ".join(expected), names=", ".join(names) or t("없음"))))
    assignments: list[Assignment] = []
    for name, line, body in sections:
        content = [(number, text) for number, text in body if text.strip()]
        if not content:
            problems.append(Problem(path, line, t("빈 절은 본문에 '{none}' 한 줄을 둔다: {name}", none=table.none, name=name)))
            continue
        if [text.strip() for _, text in content] == [table.none]:
            continue
        if name == table.section_assignments:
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
                problems.append(Problem(path, number, t("맡긴 일 제목은 '### <작업 ID> → <역할>'이어야 함")))
                current = None
                continue
            current = Assignment(match.group(1), match.group(2), number, {})
            assignments.append(current)
        elif current is not None and (field := _FIELD_RE.match(text)):
            current.fields[field.group(1).strip()] = field.group(2).strip()
    table = words()
    review_values = (table.review_light,)
    for assignment in assignments:
        missing = [
            field
            for field in (table.field_goal, table.field_scope, table.field_done_when, table.field_notes)
            if not assignment.fields.get(field)
        ]
        if missing:
            problems.append(Problem(path, assignment.line, t("맡긴 일 {id} → {role}에 필드 없음: {missing}", id=assignment.id, role=assignment.role, missing=", ".join(missing))))
        review = assignment.fields.get(table.evaluation)
        if review is not None and review not in review_values:
            problems.append(Problem(path, assignment.line, t("맡긴 일 {id} → {role}의 평가는 {values}이어야 함: {review}", id=assignment.id, role=assignment.role, values=t(" 또는 ").join(repr(value) for value in review_values), review=review or t("빈 값"))))
    return assignments, problems


def check_board(path: Path, assignments: list[Assignment], known: set[str], roles: set[str]) -> list[Problem]:
    """Return problems with the work IDs and roles of the assignments.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    """
    problems: list[Problem] = []
    seen: set[tuple[str, str]] = set()
    for assignment in assignments:
        if assignment.id not in known:
            problems.append(Problem(path, assignment.line, t("로드맵·이슈에 없는 작업 ID: {id}", id=assignment.id)))
        if assignment.role not in roles:
            problems.append(Problem(path, assignment.line, t("설정에 없는 역할: {role}", role=assignment.role)))
        key = (assignment.id, assignment.role)
        if key in seen:
            problems.append(Problem(path, assignment.line, t("맡긴 일이 두 번 나옴: {id} → {role}", id=assignment.id, role=assignment.role)))
        seen.add(key)
    return problems


_SPEC_EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")


def board_context(project: Project, event: dict) -> str | None:
    """Return the blackboard text to hand to the agent of a hook event, or None.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    """
    team = project.config.team
    agent_type = event.get("agent_type") or ""
    agent_id = event.get("agent_id") or ""
    if not team.enabled or not agent_type or not agent_id:
        return None
    is_slot = agent_type in slot_names(team)
    if agent_type != _EVALUATOR and not is_slot:
        return None
    starting = event.get("hook_event_name") == "SubagentStart"
    header = _slot_header(project, agent_type) if is_slot and starting else ""
    path = project.doc_path(BOARD_DOC)
    if not path.is_file():
        return header or None
    text = path.read_text(encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    seen = team_state_dir(project) / "seen" / re.sub(r"[^A-Za-z0-9_.-]", "_", agent_id)
    if not starting and seen.is_file() and seen.read_text(encoding="utf-8").strip() == digest:
        return None
    seen.parent.mkdir(parents=True, exist_ok=True)
    seen.write_text(digest + "\n", encoding="utf-8", newline="\n")
    relative = path.relative_to(project.root).as_posix()
    role = role_of(team, agent_type)
    who = role.name if role else agent_type
    if starting:
        body = t("리드의 blackboard({relative})가 지금 이렇다. 리드의 공식 지시다. 자기 역할({who})의 맡긴 일을 따른다.", relative=relative, who=who)
    else:
        body = t("리드의 blackboard({relative})가 바뀌었다. 리드의 공식 지시다. 자기 역할({who})의 맡긴 일을 따른다.", relative=relative, who=who)
    body += f"\n\n{text}"
    return f"{header}\n\n{body}" if header else body


def _slot_header(project: Project, slot: str) -> str:
    from projinit.team import shared_read

    role = role_of(project.config.team, slot)
    if role is None:
        return t("이 작업자 칸({slot})에는 팀 스펙에서 배정된 역할이 없다. 일하지 말고 막힘으로 보고한다.", slot=slot)
    reads = ", ".join(shared_read(project) + role.read)
    lines = [
        t("이 작업자 칸({slot})의 역할은 {name}다.", slot=slot, name=role.name) + (f" {role.description}" if role.description else ""),
        t("- 쓰는 곳: {paths}", paths=", ".join(role.paths)),
        t("- 읽는 곳: 쓰는 곳과 {reads}", reads=reads),
        t("- blackboard에서 `### <작업 ID> → {name}` 절이 이 칸의 일이다.", name=role.name),
    ]
    return "\n".join(lines)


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
    """
    if event.get("tool_name") not in _SPEC_EDIT_TOOLS:
        return []
    tool_input = event.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not isinstance(raw, str) or not raw:
        return []
    target = Path(raw) if Path(raw).is_absolute() else project.root / raw
    config = project.root / CONFIG_FILE
    if target.resolve() != config.resolve():
        return []
    from projinit.init import refresh_common
    from projinit.team import replace_team_section

    changed = []
    raw_roles = tomllib.loads(config.read_text(encoding="utf-8")).get("team", {}).get("roles", {})
    if any(isinstance(fields, dict) and not fields.get("slot") for fields in raw_roles.values()):
        text = config.read_text(encoding="utf-8")
        config.write_text(replace_team_section(text, project.config.team), encoding="utf-8", newline="\n")
        changed.append(CONFIG_FILE)
    return changed + refresh_common(project)


def team_board_main(argv: list[str] | None = None) -> int:
    """Run the team-board hook on the JSON from stdin; always return 0.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    """
    from projinit.template import TemplateError

    try:
        event = json.loads(sys.stdin.read() or "{}")
        root = Path(argv[0] if argv else event.get("cwd") or ".")
    except ValueError:
        return 0
    notes: list[str] = []
    try:
        project = load_project(root)
        changed = sync_team_spec(project, event)
        if changed:
            project = load_project(root)
            notes.append(t("팀 스펙에 맞춰 다시 만들었다: {changed}", changed=", ".join(changed)))
        board = board_context(project, event)
        if board:
            notes.append(board)
    except ConfigError as error:
        if event.get("tool_name") in _SPEC_EDIT_TOOLS:
            notes.append(t("{config}:{line}: 설정 오류: {error}. 팀 스펙을 고친다. 고칠 때까지 .claude/는 그대로다.", config=CONFIG_FILE, line=error.line, error=error))
    except (OSError, TemplateError):
        return 0
    text = "\n\n".join(notes)
    if text:
        output = {"hookSpecificOutput": {"hookEventName": event.get("hook_event_name", "PostToolUse"), "additionalContext": text}}
        print(json.dumps(output, ensure_ascii=False))
    return 0
