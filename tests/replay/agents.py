"""Call a coding agent without a person and read back what it said, spent and was refused.

@doc: knowledge/semantic/design/Replay.md#3-실행
"""

import json
import shutil
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from tests.replay.process import Finished, clean_env, run_process

DONE = "끝남"
TIMED_OUT = "시간 초과"
OVER_BUDGET = "예산 초과"
NOT_RUN = "실행 못 함"

_CLAUDE_TOOLS = ("Read", "Edit", "Write", "Glob", "Grep", "Skill", "TodoWrite")
_CLAUDE_READ_TOOLS = ("Read", "Glob", "Grep", "Skill")
_CLAUDE_COMMANDS = ("git", "python3", "python", "mkdir")
_REASON_CHARS = 500
# Antigravity asks for every other command, and print mode cannot ask: the first refusal ends the turn. The terminal sandbox
# keeps writes in the project, so tools that run any program (sh, env, xargs) or delete files stay out.
_ANTIGRAVITY_COMMANDS = (
    "git", "uv", "uvx", "python3", "python", "mkdir", "cd", "ls", "cat", "head", "tail", "grep", "rg", "find", "wc", "diff",
    "echo", "printf", "pwd", "date", "sed", "awk", "sort", "uniq", "tr", "cut", "test", "true", "basename", "dirname",
    "realpath", "which", "touch", "cp", "mv", "tee",
)


@dataclass(frozen=True)
class Request:
    """What an agent is asked to do and within which limits.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    prompt: str
    root: Path
    projinit: str
    timeout: int
    budget: float
    model: str | None = None
    team: bool = False
    as_agent: str | None = None


@dataclass(frozen=True)
class AgentRun:
    """How an agent ended: its state, last answer and usage.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    state: str
    answer: str = ""
    reason: str = ""
    model: str = ""
    seconds: float = 0.0
    tokens: dict[str, int] = field(default_factory=dict)
    cost: float | None = None
    notes: tuple[str, ...] = ()
    output: str = ""
    errors: str = ""


def _not_run(reason: str) -> AgentRun:
    return AgentRun(NOT_RUN, reason=reason.strip()[-_REASON_CHARS:])


def _numbers(usage: object) -> dict[str, int]:
    if not isinstance(usage, dict):
        return {}
    return {key: value for key, value in usage.items() if key.endswith("tokens") and isinstance(value, int)}


class ClaudeAdapter:
    """Claude Code in print mode, with the settings and hooks of the project only.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    program = "claude"

    def command(self, request: Request) -> list[str]:
        """Return the arguments; the prompt goes to standard input."""
        if request.as_agent:
            # The definition already limits the tools; leaving the write tools out keeps a mistake there from passing unseen.
            tools = [*_CLAUDE_READ_TOOLS]
        else:
            tools = [*_CLAUDE_TOOLS, *(["Agent"] if request.team else [])]
        tools += [f"Bash({name} *)" for name in (request.projinit, *_CLAUDE_COMMANDS)]
        return [
            "-p",
            "--output-format", "json",
            "--setting-sources", "project",
            "--strict-mcp-config",
            "--no-session-persistence",
            "--max-budget-usd", str(request.budget),
            *(["--agent", request.as_agent] if request.as_agent else []),
            *(["--model", request.model] if request.model else []),
            "--allowedTools", *tools,
        ]

    def prompt(self, text: str) -> str:
        return text

    def env(self) -> Mapping[str, str]:
        # What an earlier run remembered must not reach this one. Print mode waits only 10 minutes for background
        # work such as team workers after its last turn (I62); 0 waits for it and leaves the limit to the scenario's timeout.
        return {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS": "0"}

    def read(self, finished: Finished) -> AgentRun:
        """Read the result object; anything but an answer or the budget limit means the agent could not run."""
        try:
            result = json.loads(finished.stdout)
        except json.JSONDecodeError:
            result = None
        if isinstance(result, list):
            result = next((item for item in reversed(result) if isinstance(item, dict) and item.get("type") == "result"), None)
        if not isinstance(result, dict) or result.get("type") != "result":
            return _not_run(f"결과를 읽을 수 없음 (종료 코드 {finished.returncode}): {finished.stderr or finished.stdout}")
        answer = result.get("result") if isinstance(result.get("result"), str) else ""
        subtype = result.get("subtype")
        if subtype == "error_max_budget_usd":
            state = OVER_BUDGET
        elif subtype == "success" and not result.get("is_error"):
            state = DONE
        else:
            state = NOT_RUN
        denied = [item for item in result.get("permission_denials") or [] if isinstance(item, dict)]
        cost = result.get("total_cost_usd")
        models = result.get("modelUsage")
        return AgentRun(
            state,
            answer=answer,
            reason="" if state == DONE else (answer or str(result.get("errors") or subtype))[-_REASON_CHARS:],
            model=", ".join(models) if isinstance(models, dict) else "",
            tokens=_numbers(result.get("usage")),
            cost=float(cost) if isinstance(cost, (int, float)) else None,
            notes=tuple(f"도구 거부: {_denied(item)}" for item in denied),
        )


def _denied(item: dict) -> str:
    detail = item.get("tool_input")
    return f"{item.get('tool_name')} {json.dumps(detail, ensure_ascii=False)[:200] if detail else ''}".strip()


class CodexAdapter:
    """Codex exec in its workspace sandbox; hooks stay off because nobody trusted them.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    program = "codex"

    def command(self, request: Request) -> list[str]:
        """Return the arguments; the prompt goes to standard input."""
        return [
            "exec",
            "--sandbox", "workspace-write",
            "--json",
            "--ephemeral",
            "--ignore-user-config",
            *(["--model", request.model] if request.model else []),
            "-",
        ]

    def prompt(self, text: str) -> str:
        return "$" + text[1:] if text.startswith("/") else text

    def env(self) -> Mapping[str, str]:
        return {}

    def read(self, finished: Finished) -> AgentRun:
        """Read the event lines; without a completed turn the agent could not run."""
        answer, error, completed = "", "", False
        tokens: dict[str, int] = {}
        for line in finished.stdout.splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(event, dict):
                continue
            kind, item = event.get("type"), event.get("item")
            if kind == "item.completed" and isinstance(item, dict) and item.get("type") == "agent_message":
                answer = str(item.get("text") or "")
            elif kind == "turn.completed":
                completed = True
                for key, value in _numbers(event.get("usage")).items():
                    tokens[key] = tokens.get(key, 0) + value
            elif kind in ("turn.failed", "error"):
                detail = event.get("error")
                error = str(detail.get("message") if isinstance(detail, dict) else event.get("message") or detail)
                completed = completed and kind != "turn.failed"
        if not completed:
            return _not_run(error or f"끝난 턴이 없음 (종료 코드 {finished.returncode}): {finished.stderr or finished.stdout}")
        return AgentRun(DONE, answer=answer, tokens=tokens, notes=("Codex의 hook은 돌지 않았다",))


class AntigravityAdapter:
    """The Antigravity CLI in print mode, with the project's hooks and its terminal sandbox.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    program = "agy"

    def settings(self, request: Request) -> dict[str, object]:
        """Return the settings of this run only; agy never saves them."""
        commands = (request.projinit, *_ANTIGRAVITY_COMMANDS)
        return {"permissions": {"allow": [f"command({name})" for name in commands]}}

    def command(self, request: Request) -> list[str]:
        """Return the arguments; the prompt is one of them and standard input stays empty."""
        return [
            "-p", request.prompt,
            # Unlike json, the event lines name each command that was refused.
            "--output-format", "stream-json",
            "--print-timeout", f"{request.timeout}s",
            "--mode", "accept-edits",
            "--sandbox",
            "--settings", json.dumps(self.settings(request), ensure_ascii=False),
            *(["--model", request.model] if request.model else []),
        ]

    def prompt(self, text: str) -> str:
        # The prompt goes in the arguments, and `/<name>` calls the skill as it is.
        return ""

    def env(self) -> Mapping[str, str]:
        return {}

    def read(self, finished: Finished) -> AgentRun:
        """Read the event lines up to the result; a refused command still ends with SUCCESS, so it goes to the notes."""
        result, refused = None, []
        for line in finished.stdout.splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(event, dict):
                continue
            if event.get("event") == "result" and isinstance(event.get("result"), dict):
                result = event["result"]
            step = event.get("step_update")
            info = step.get("tool_info") if isinstance(step, dict) else None
            error = info.get("error") if isinstance(info, dict) else None
            if isinstance(error, dict) and str(error.get("message", "")).startswith("permission check failed"):
                parameters = info.get("parameters")
                command = parameters.get("CommandLine") if isinstance(parameters, dict) else None
                refused.append(f"명령 거부: {str(command or info.get('name'))[:200]}")
        if result is None or not isinstance(result.get("status"), str):
            return _not_run(f"결과를 읽을 수 없음 (종료 코드 {finished.returncode}): {finished.stderr or finished.stdout}")
        answer = result.get("response") if isinstance(result.get("response"), str) else ""
        denied = [item for item in result.get("denied_actions") or [] if isinstance(item, dict)]
        notes = refused or [f"도구 거부: {item.get('action')} ({item.get('display_name')})" for item in denied]
        notes += [line.strip() for line in finished.stderr.splitlines() if line.startswith("agy:")]
        if result["status"] == "SUCCESS":
            state, reason = DONE, ""
        else:
            state = TIMED_OUT if result.get("finished_reason") == "print_timeout" else NOT_RUN
            reason = str(result.get("error") or result["status"])[-_REASON_CHARS:]
        return AgentRun(state, answer=answer, reason=reason, tokens=_numbers(result.get("usage")), notes=tuple(notes))


ADAPTERS = {"claude": ClaudeAdapter(), "codex": CodexAdapter(), "antigravity": AntigravityAdapter()}


def agent_version(agent: str) -> str:
    """Return the version line of an installed agent, or an empty text.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    program = shutil.which(ADAPTERS[agent].program)
    if program is None:
        return ""
    try:
        return run_process([program, "--version"], Path.home(), clean_env(), 60).stdout.strip()
    except OSError:
        return ""


def run_agent(agent: str, request: Request) -> AgentRun:
    """Run an agent on a project and return how it ended.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    adapter = ADAPTERS[agent]
    program = shutil.which(adapter.program)
    if program is None:
        return _not_run(f"실행 파일 없음: {adapter.program}")
    try:
        finished = run_process(
            [program, *adapter.command(request)],
            request.root,
            clean_env(adapter.env()),
            request.timeout,
            adapter.prompt(request.prompt),
        )
    except OSError as error:
        return _not_run(f"시작하지 못함: {error}")
    if finished.returncode is None:
        run = AgentRun(TIMED_OUT, reason=f"{request.timeout}초를 넘김")
    else:
        run = adapter.read(finished)
    return AgentRun(**{**vars(run), "seconds": finished.seconds, "output": finished.stdout, "errors": finished.stderr,
                       "model": run.model or request.model or "기본값"})
