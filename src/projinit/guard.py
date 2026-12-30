"""The team-guard hook: keep the lead, the workers and the evaluator inside their scopes.

@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
"""

import json
import re
import subprocess
import sys
from pathlib import Path

from projinit.board import team_state_dir
from projinit.config import ConfigError, Project, load_project, role_of, slot_names
from projinit.team import EVALUATOR, lead_paths, matches, shared_read
from projinit.lang import t, words

_READ_TOOLS = ("Read", "Grep", "Glob")
_WRITE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
_PATH_KEYS = ("file_path", "notebook_path", "path")
# Words of one command: a newline ends the command unless a backslash continues the line.
_GAP = r"(?:[ \t]|\\\r?\n)+"
# The alternatives never overlap, so long inputs cannot backtrack exponentially.
_VALUE = r"""(?:"(?:\\.|[^"\\])*"|'[^']*'|\$\([^()]*\)|\\.|[^\s;&|()<>'"\\])+"""
_GIT_VALUE_OPTIONS = r"(?:git-dir|work-tree|namespace|config-env|attr-source|super-prefix)"
# --help and --version only print, whatever follows them.
_GIT_OPTION = (
    rf"(?:-[Cc]{_GAP}{_VALUE}|-[pP]|--{_GIT_VALUE_OPTIONS}(?:=|{_GAP}){_VALUE}"
    rf"|--(?!(?:help|version|{_GIT_VALUE_OPTIONS})\b)[a-z-]+(?:={_VALUE})?)"
)
# Display options and redirections do not decide the mode: `git tag --sort=x v1` still creates a tag.
_TAG_NEUTRAL = (
    rf"(?:{_GAP}(?:--(?:sort|format)(?:=|{_GAP}){_VALUE}|--(?:no-)?(?:column|color)(?:={_VALUE})?|--ignore-case|--omit-empty|-i)(?![\w-])"
    rf"|(?:{_GAP}\d*)?[<>]+&?(?:{_GAP})?{_VALUE})"
)
_TAG_READ = (
    rf"{_TAG_NEUTRAL}*(?:{_GAP}(?:-i?[hlnv]|--(?:list|(?:no-)?(?:contains|merged)|points-at|verify|help)\b)"
    rf"|(?:{_GAP})?(?:[;&|()\r\n]|$)|{_GAP}#)"
)
_GIT_WRITE_RE = re.compile(
    rf"(?:^|[;&|()\s])(?:/[^\s;&|()]+/)?git(?:{_GAP}{_GIT_OPTION})*{_GAP}"
    r"(commit|push|checkout|switch|reset|rebase|merge|stash|add|restore|clean|cherry-pick|apply|am|mv|rm"
    rf"|branch(?={_GAP}(?:-[dDmMf]|--(?:delete|move|force)\b))"
    rf"|tag(?={_GAP})(?!{_TAG_READ}))\b"
)


def guard(project: Project, event: dict) -> str | None:
    """Return why a tool call must be blocked, or None to allow it.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    @doc: knowledge/semantic/design/Team.md#162-worktree-격리
    """
    team = project.config.team
    if not team.enabled:
        return None
    tool = event.get("tool_name") or ""
    tool_input = event.get("tool_input") or {}
    agent_type = event.get("agent_type")
    has_agent = "agent_id" in event or "agent_type" in event
    if has_agent and not agent_type:
        return None
    is_slot = agent_type in slot_names(team)
    if is_slot and team.isolation == "worktree":
        _remember_worktree(project, event, tool_input)
    if not has_agent:
        if tool in _WRITE_TOOLS:
            relative = _relative(project, tool_input)
            if relative is not None and not matches(relative, lead_paths(project)):
                return t("리드는 리드 쓰기 범위({lead_paths})만 쓴다: {relative}. 이 일은 역할에 맡긴다(team-assign).", lead_paths=', '.join(lead_paths(project)), relative=relative)
        return None
    if tool == "Bash":
        if is_slot or agent_type == EVALUATOR:
            found = _GIT_WRITE_RE.search(tool_input.get("command") or "")
            if found:
                return t("{agent_type}는 git {command}을 하지 않는다. 커밋과 브랜치는 리드가 한다.", agent_type=agent_type, command=found.group(1))
        return None
    if tool not in _READ_TOOLS + _WRITE_TOOLS:
        return None
    relative = _relative(project, tool_input)
    target = relative if relative is not None else "."
    if agent_type == EVALUATOR:
        if tool in _WRITE_TOOLS:
            return t("평가자는 아무것도 쓰지 않는다. 고칠 점은 평가의 '{field}'에 적는다.", field=words().field_to_fix)
        if relative is None:
            return t("평가자는 프로젝트 안만 읽는다: {target}", target=target)
        return None
    if not is_slot:
        return t("작업자 칸이 아닌 서브에이전트({agent_type})는 쓰지 않는다.", agent_type=agent_type) if tool in _WRITE_TOOLS else None
    role = role_of(team, agent_type)
    if role is None:
        if tool in _WRITE_TOOLS:
            return t("작업자 칸 {agent_type}에 배정된 역할이 없어 쓰지 않는다. 막힘으로 보고한다.", agent_type=agent_type)
        if relative is None or relative == "." or not _readable(relative, shared_read(project)):
            return t("작업자 칸 {agent_type}에 배정된 역할이 없어 공통 읽기만 읽는다: {target}", agent_type=agent_type, target=target)
        return None
    who = f"{role.name}({agent_type})"
    if tool in _WRITE_TOOLS:
        if relative is None or not matches(relative, role.paths):
            return t("{who}는 자기 범위({paths})만 쓴다: {target}. 범위 밖이 필요하면 막힘으로 보고한다.", who=who, paths=', '.join(role.paths), target=target)
        return None
    readable = shared_read(project) + role.paths + role.read
    if relative is None or relative == "." or not _readable(relative, readable):
        return (
            t("{who}는 공통 읽기와 자기 범위({paths})만 읽는다: {target}. Grep·Glob은 path로 범위를 정한다. 다른 범위의 내용이 필요하면 막힘으로 보고한다.", who=who, paths=', '.join(role.paths + role.read), target=target)
        )
    return None


def _relative(project: Project, tool_input: dict) -> str | None:
    """Return the root-relative path of a tool call, '.' for the root, or None when it points outside the root.

    With worktree isolation, a path inside a linked worktree is relative to that worktree's root.
    Symlinks are resolved so a link inside the scope cannot target a file outside it.
    """
    raw = _raw_path(tool_input)
    if raw is None:
        return "."
    try:
        absolute = _resolve_path(project.root, raw)
    except (OSError, RuntimeError):
        return None
    found = locate(project, absolute)
    if found is not None:
        return found[1]
    root = project.root.resolve()
    if not absolute.is_relative_to(root):
        return None
    relative = absolute.relative_to(root).as_posix()
    return relative or "."


def _raw_path(tool_input: dict) -> str | None:
    return next((tool_input[key] for key in _PATH_KEYS if isinstance(tool_input.get(key), str) and tool_input[key]), None)


def _resolve_path(root: Path, raw: str) -> Path:
    path = Path(raw)
    return (path if path.is_absolute() else root / path).resolve()


def _absolute(project: Project, tool_input: dict) -> Path | None:
    raw = _raw_path(tool_input)
    if raw is None:
        return None
    try:
        return _resolve_path(project.root, raw)
    except (OSError, RuntimeError):
        return None


def linked_worktrees(project: Project) -> list[Path]:
    """Return the roots of this repository's git worktrees other than the project root, deepest first.

    @doc: knowledge/semantic/design/Team.md#164-구현
    """
    listed = subprocess.run(
        ["git", "-C", str(project.root), "worktree", "list", "--porcelain"], capture_output=True, encoding="utf-8"
    )
    if listed.returncode != 0:
        return []
    own = {project.root, project.root.resolve()}
    roots = [Path(line[len("worktree ") :]) for line in listed.stdout.splitlines() if line.startswith("worktree ")]
    roots = [root for root in roots if root not in own and root.resolve() not in own]
    return sorted(roots, key=lambda root: len(root.parts), reverse=True)


def locate(project: Project, absolute: Path) -> tuple[Path, str] | None:
    """Return the linked worktree holding an absolute path and the path relative to it, or None.

    Only looks with worktree isolation on.

    @doc: knowledge/semantic/design/Team.md#164-구현
    """
    if project.config.team.isolation != "worktree":
        return None
    try:
        resolved = absolute.resolve()
    except (OSError, RuntimeError):
        return None
    for root in linked_worktrees(project):
        base = root.resolve()
        if resolved.is_relative_to(base):
            return root, resolved.relative_to(base).as_posix() or "."
    return None


def _worktree_record(project: Project, agent_id: str) -> Path:
    return team_state_dir(project) / "worktree" / re.sub(r"[^A-Za-z0-9_.-]", "_", agent_id)


def _remember_worktree(project: Project, event: dict, tool_input: dict) -> None:
    agent_id = event.get("agent_id")
    if not agent_id:
        return
    found = None
    absolute = _absolute(project, tool_input)
    if absolute is not None:
        found = locate(project, absolute)
    if found is None and isinstance(event.get("cwd"), str) and event["cwd"]:
        found = locate(project, Path(event["cwd"]))
    if found is None:
        return
    record = _worktree_record(project, agent_id)
    try:
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(found[0].as_posix() + "\n", encoding="utf-8", newline="\n")
    except OSError:
        pass


def agent_worktree(project: Project, event: dict) -> Path | None:
    """Return the linked worktree a worker works in: the hook input's cwd, else the one the guard recorded.

    @doc: knowledge/semantic/design/Team.md#164-구현
    """
    if project.config.team.isolation != "worktree":
        return None
    cwd = event.get("cwd")
    if isinstance(cwd, str) and cwd:
        found = locate(project, Path(cwd))
        if found is not None:
            return found[0]
    agent_id = event.get("agent_id")
    record = _worktree_record(project, agent_id) if agent_id else None
    if record is None or not record.is_file():
        return None
    root = Path(record.read_text(encoding="utf-8").strip())
    return root if root.is_dir() else None


def _readable(relative: str, globs: tuple[str, ...]) -> bool:
    """Return whether a file, or a folder searched by Grep or Glob, lies inside the readable globs."""
    if matches(relative, globs):
        return True
    folder = relative.rstrip("/") + "/"
    return any(matches(folder + "x", (glob,)) for glob in globs if "**" in glob)


def team_guard_main(argv: list[str] | None = None) -> int:
    """Run the team-guard hook on the JSON from stdin; return 2 to block.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    """
    try:
        event = json.loads(sys.stdin.read() or "{}")
        root = Path(argv[0] if argv else event.get("cwd") or ".")
        reason = guard(load_project(root), event)
    except (ConfigError, OSError, ValueError):
        return 0
    if reason:
        print(f"team-guard: {reason}", file=sys.stderr)
        return 2
    return 0
