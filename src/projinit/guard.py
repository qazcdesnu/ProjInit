"""The team-guard hook: keep the lead, the workers and the evaluator inside their scopes.

@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
"""

import re
import subprocess
from pathlib import Path

from projinit.agents import get_adapter
from projinit.config import ConfigError, Project, load_project, role_of, slot_names
from projinit.git_writes import find_git_write
from projinit.team import EVALUATOR, lead_paths, matches, shared_read
from projinit.lang import t, words
from projinit.team_events import TeamCall, hold_back, let_through, run_team_hook
from projinit.team_state import mark_working, team_state_dir

_READ_TOOLS = ("Read", "Grep", "Glob")
_WRITE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
_PATH_KEYS = ("file_path", "notebook_path", "path")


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
    if isinstance(tool_input.get("file_paths"), list):
        # One patch may write several files; any of them outside the scope blocks it all.
        targets = [{"file_path": path} for path in tool_input["file_paths"]] or ([{}] if has_agent else [])
        return next((reason for target in targets if (reason := guard(project, {**event, "tool_input": target}))), None)
    if has_agent and not agent_type:
        if event.get("unnamed") and tool in _WRITE_TOOLS:
            return t("어느 작업자인지 알 수 없는 서브에이전트는 쓰지 않는다. 리드에게 막힘으로 보고한다.")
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
            found = find_git_write(tool_input.get("command") or "")
            if found:
                return t("{agent_type}는 git {command}을 하지 않는다. 커밋과 브랜치는 리드가 한다.", agent_type=agent_type, command=found)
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


def _judge_tool(call: TeamCall) -> int:
    name = call.event.get("hook_event_name")
    try:
        project = load_project(call.root)
        reason = guard(project, call.event)
        # Before the tool runs, so that what it writes counts as written by this worker.
        mark_working(project, call.event)
    except ConfigError:
        raise
    except Exception as error:  # noqa: BLE001 - an agent that ignores a failed hook must not write unjudged
        if not get_adapter(call.agent).json_only_protocol or "agent_id" not in call.event or call.event.get("tool_name") not in _WRITE_TOOLS:
            raise
        reason = t("범위를 판정하지 못해 쓰지 못하게 한다: {error}. 막힘으로 보고한다.", error=error)
    return hold_back(call.agent, name, f"team-guard: {reason}") if reason else let_through(call.agent, name)


def team_guard_main(argv: list[str] | None = None) -> int:
    """Run the team-guard hook on the JSON from stdin; block in the agent's own form.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @doc: knowledge/semantic/design/Team.md#183-구현-m28-t7
    """
    return run_team_hook(argv, _judge_tool)
