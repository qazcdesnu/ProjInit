"""Read the team hook input of each coding agent into one form and write the answer back in the agent's form.

@doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
"""

import json
import re
import sys
import traceback
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from projinit.agents import ADAPTERS, get_adapter
from projinit.config import ConfigError, load_config
from projinit.team_state import find_conversation

_WAIT_SECONDS = 2.0
_PATCH_PATH_RE = re.compile(r"^[ \t]*\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.MULTILINE)
_ANTIGRAVITY_EDIT_TOOLS = {"write_file": "Write", "edit_file": "Edit"}


@dataclass(frozen=True)
class TeamCall:
    """One call of a team hook: the agent program, the project root, the event in Claude Code's names, and the input as given.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """

    agent: str
    root: Path
    event: dict
    payload: dict


def patch_paths(patch: str) -> list[str]:
    """Return the paths an apply_patch text names, also where Codex takes the line with spaces before it.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    """
    return [match.group(1).strip() for match in _PATCH_PATH_RE.finditer(patch)]


def _text(value: object) -> str:
    if isinstance(value, list):
        return "\n".join(str(part) for part in value)
    return value if isinstance(value, str) else ""


def _codex_event(root: Path, payload: dict) -> dict:
    if payload.get("agent_id") and not payload.get("agent_type"):
        payload = {**payload, "agent_type": "", "unnamed": True}
    tool, given = payload.get("tool_name"), payload.get("tool_input")
    command = _text(given.get("command")) if isinstance(given, dict) else ""
    if tool == "apply_patch":
        folder = Path(payload["cwd"]) if isinstance(payload.get("cwd"), str) else root
        return {**payload, "tool_name": "Edit", "tool_input": {"file_paths": [str(folder / path) for path in patch_paths(command)]}}
    # Only writing is judged in Codex, so its other tools have no name here.
    return {**payload, "tool_name": "Bash" if tool == "Bash" else "", "tool_input": {"command": command}}


def _antigravity_event(root: Path, payload: dict, wait: float) -> tuple[Path, dict]:
    call = payload.get("toolCall")
    call = call if isinstance(call, dict) else {}
    name = call.get("name")
    args = call.get("args")
    args = args if isinstance(args, dict) else {}
    event: dict = {"hook_event_name": payload.get("hookEventName"), "stop_hook_active": bool(payload.get("continuationActive"))}
    if isinstance(payload.get("cwd"), str):
        event["cwd"] = payload["cwd"]
    if name in _ANTIGRAVITY_EDIT_TOOLS:
        path = args.get("Path")
        event |= {"tool_name": _ANTIGRAVITY_EDIT_TOOLS[name], "tool_input": {"file_paths": [path] if isinstance(path, str) and path else []}}
    elif name == "run_command":
        event |= {"tool_name": "Bash", "tool_input": {"command": _text(args.get("CommandLine"))}}
    if is_antigravity_subagent(payload):
        conversation = str(payload["conversationId"])
        found = _find(root, conversation, wait)
        event |= {"agent_id": conversation, "agent_type": found["agent_type"] if found else "", "unnamed": found is None}
        if found and Path(found["root"]).is_dir():
            root = Path(found["root"])
    return root, event


def _find(root: Path, conversation: str, wait: float) -> dict[str, str] | None:
    try:
        found = find_conversation(root, conversation)
        if found is None and wait and load_config(root).team.enabled:
            # The hook that writes the record is another process and may still be at it.
            found = find_conversation(root, conversation, wait)
        return found
    except OSError:
        return None


def is_antigravity_subagent(payload: dict) -> bool:
    """Return whether an Antigravity hook input comes from a subagent: its conversation is not the root one.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    @doc: knowledge/semantic/design/Team.md#183-구현-m28-t7
    """
    conversation, lead = payload.get("conversationId"), payload.get("rootConversationId")
    return bool(conversation and lead and conversation != lead)


def _arguments(argv: list[str] | None) -> tuple[str, Path | None]:
    agent, root = "claude", None
    rest = iter(argv or ())
    for argument in rest:
        if argument == "--agent":
            agent = next(rest, agent)
        elif argument.startswith("--agent="):
            agent = argument.partition("=")[2]
        elif root is None:
            root = Path(argument)
    return agent if agent in ADAPTERS else "claude", root


def _read_call(agent: str, root: Path | None) -> TeamCall:
    payload = json.loads(sys.stdin.read() or "{}")
    if not isinstance(payload, dict):
        raise ValueError("not an object")
    if agent == "claude":
        return TeamCall(agent, root or Path(payload.get("cwd") or "."), payload, payload)
    # These hooks change to the root of the repository first.
    root = (root or Path(".")).resolve()
    if agent == "antigravity":
        root, event = _antigravity_event(root, payload, _WAIT_SECONDS if payload.get("hookEventName") == "PreToolUse" else 0.0)
        return TeamCall(agent, root, event, payload)
    return TeamCall(agent, root, _codex_event(root, payload), payload)


def run_team_hook(argv: list[str] | None, judge: Callable[[TeamCall], int]) -> int:
    """Run a team hook on the JSON from stdin; input or settings that cannot be read let the agent go on.

    An agent that reads only JSON with exit code 0 gets that whatever goes wrong.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    agent, root = _arguments(argv)
    try:
        return judge(_read_call(agent, root))
    except (ConfigError, OSError, ValueError):
        return let_through(agent)
    except Exception:  # noqa: BLE001 - see above
        if not get_adapter(agent).json_only_protocol:
            raise
        traceback.print_exc()
        return let_through(agent)


def _answer(output: dict[str, object]) -> int:
    print(json.dumps(output, ensure_ascii=False))
    return 0


def let_through(agent: str, event_name: object = None) -> int:
    """Let the agent go on, in its form; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    # Codex reads the output of a stop as JSON; its other events take none.
    if get_adapter(agent).json_only_protocol or (agent == "codex" and event_name == "SubagentStop"):
        return _answer({})
    return 0


def hold_back(agent: str, event_name: object, reason: str) -> int:
    """Block a tool call or a stop with a reason, in the agent's form; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    if get_adapter(agent).json_only_protocol:
        return _answer({"decision": "continue" if event_name == "Stop" else "deny", "reason": reason})
    if agent == "codex" and event_name == "SubagentStop":
        return _answer({"decision": "block", "reason": reason})
    print(reason, file=sys.stderr)
    return 2


def hand_text(call: TeamCall, text: str) -> int:
    """Put a text into the agent's context, in its form; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    if not text:
        return let_through(call.agent)
    if get_adapter(call.agent).json_only_protocol:
        result = call.payload.get("result")
        shown = result if isinstance(result, str) else "" if result is None else json.dumps(result, ensure_ascii=False)
        return _answer({"overwriteResult": f"{shown}\n\n{text}"})
    name = call.event.get("hook_event_name", "PostToolUse")
    return _answer({"hookSpecificOutput": {"hookEventName": name, "additionalContext": text}})
