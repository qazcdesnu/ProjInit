"""Tell which coding agent runs a command, and warn when the project's settings leave that agent out.

@doc: knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78
"""

import os
from collections.abc import Mapping

from projinit.agents import ADAPTERS
from projinit.config import AGENTS, Config
from projinit.lang import t

# @doc: knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78
# Claude Code's variable is most often inherited by an agent started from its terminal, so check it last.
AGENT_ENV = tuple(
    (name, adapter.env_vars)
    for name, adapter in sorted(ADAPTERS.items(), key=lambda item: item[0] == "claude")
    if adapter.env_vars
)
# @doc: knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78
AGENT_NAMES = {name: adapter.display_name for name, adapter in ADAPTERS.items()}


def current_agent(environ: Mapping[str, str] | None = None) -> str | None:
    """Return the agent whose environment variable is set, or None when the command runs outside an agent.

    Claude Code's variable comes last: it is the one most often inherited by an agent started from its terminal.

    @doc: knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78
    @doc: knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3
    """
    env = os.environ if environ is None else environ
    for agent, names in AGENT_ENV:
        if any(env.get(name) for name in names):
            return agent
    return None


def unlisted_agent(config: Config, environ: Mapping[str, str] | None = None) -> str | None:
    """Return the agent running the command when the settings' agents leave it out, else None.

    @doc: knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78
    """
    agent = current_agent(environ)
    return agent if agent is not None and agent not in config.agents else None


def unlisted_agent_note(config: Config, environ: Mapping[str, str] | None = None) -> str | None:
    """Return the one-line warning about an unlisted agent with the command that adds it, or None.

    @doc: knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78
    @doc: knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3
    """
    agent = unlisted_agent(config, environ)
    if agent is None:
        return None
    from projinit.help import run_command

    wanted = [name for name in AGENTS if name in config.agents or name == agent]
    command = f"{run_command(config)} init --refresh-common " + " ".join(f"--agent {name}" for name in wanted)
    return t(
        "에이전트 목록: 지금 {name}로 일하는데 설정 projinit.agents에 {agent}가 없어 이 에이전트의 hook과 skill이 없다. 사용자에게 알리고, 더하려면 {command}를 실행한다.",
        name=AGENT_NAMES[agent],
        agent=agent,
        command=command,
    )
