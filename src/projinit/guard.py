"""The team-guard hook: keep the lead, the workers and the evaluator inside their scopes.

@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
"""

import json
import os
import re
import sys
from pathlib import Path

from projinit.config import ConfigError, Project, load_project, role_of, slot_names
from projinit.team import EVALUATOR, lead_paths, matches, shared_read

_READ_TOOLS = ("Read", "Grep", "Glob")
_WRITE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
_PATH_KEYS = ("file_path", "notebook_path", "path")
_GIT_WRITE_RE = re.compile(
    r"(?:^|[;&|()\s])git(?:\s+-C\s+\S+|\s+-c\s+\S+)*\s+(commit|push|checkout|switch|reset|rebase|merge|stash|add)\b"
)


def guard(project: Project, event: dict) -> str | None:
    """Return why a tool call must be blocked, or None to allow it.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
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
    if not has_agent:
        if tool in _WRITE_TOOLS:
            relative = _relative(project, tool_input)
            if relative is not None and not matches(relative, lead_paths(project)):
                return f"리드는 리드 쓰기 범위({', '.join(lead_paths(project))})만 쓴다: {relative}. 이 일은 역할에 맡긴다(team-assign)."
        return None
    if tool == "Bash":
        if is_slot or agent_type == EVALUATOR:
            found = _GIT_WRITE_RE.search(tool_input.get("command") or "")
            if found:
                return f"{agent_type}는 git {found.group(1)}을 하지 않는다. 커밋과 브랜치는 리드가 한다."
        return None
    if tool not in _READ_TOOLS + _WRITE_TOOLS:
        return None
    relative = _relative(project, tool_input)
    target = relative if relative is not None else "."
    if agent_type == EVALUATOR:
        if tool in _WRITE_TOOLS:
            return "평가자는 아무것도 쓰지 않는다. 고칠 점은 평가의 '고칠 점'에 적는다."
        if relative is None or project.in_private(project.root / relative):
            return f"평가자는 프로젝트 안에서 private/ 밖만 읽는다: {target}"
        return None
    if not is_slot:
        return f"작업자 칸이 아닌 서브에이전트({agent_type})는 쓰지 않는다." if tool in _WRITE_TOOLS else None
    role = role_of(team, agent_type)
    if role is None:
        if tool in _WRITE_TOOLS:
            return f"작업자 칸 {agent_type}에 배정된 역할이 없어 쓰지 않는다. 막힘으로 보고한다."
        if relative is None or relative == "." or not _readable(relative, shared_read(project)):
            return f"작업자 칸 {agent_type}에 배정된 역할이 없어 공통 읽기만 읽는다: {target}"
        return None
    who = f"{role.name}({agent_type})"
    if tool in _WRITE_TOOLS:
        if relative is None or not matches(relative, role.paths):
            return f"{who}는 자기 범위({', '.join(role.paths)})만 쓴다: {target}. 범위 밖이 필요하면 막힘으로 보고한다."
        return None
    readable = shared_read(project) + role.paths + role.read
    if relative is None or relative == "." or not _readable(relative, readable):
        return (
            f"{who}는 공통 읽기와 자기 범위({', '.join(role.paths + role.read)})만 읽는다: {target}. "
            "Grep·Glob은 path로 범위를 정한다. 다른 범위의 내용이 필요하면 막힘으로 보고한다."
        )
    return None


def _relative(project: Project, tool_input: dict) -> str | None:
    """Return the root-relative path of a tool call, '.' for the root, or None when it points outside the root."""
    raw = next((tool_input[key] for key in _PATH_KEYS if isinstance(tool_input.get(key), str) and tool_input[key]), None)
    if raw is None:
        return "."
    path = Path(raw)
    absolute = Path(os.path.normpath(path if path.is_absolute() else project.root / path))
    if not absolute.is_relative_to(project.root):
        return None
    relative = absolute.relative_to(project.root).as_posix()
    return relative or "."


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
