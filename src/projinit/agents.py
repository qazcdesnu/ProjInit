"""Agent adapter registry: per-agent paths, hook formats, protocols and environment variables.

@doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol


class _HookSpecLike(Protocol):
    event: str
    args: str
    timeout: int
    matchers: tuple[tuple[str, str], ...]
    status: str


@dataclass(frozen=True)
class TeamHook:
    """One team hook of an agent: its event in the agent's names, the subcommand, its tools and its time limit.

    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """

    event: str
    name: str
    matcher: str | None = None
    timeout: int = 60


# @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
TEAM_REPORT_TIMEOUT = 1800

_GIT_ROOT = 'cd "$(git rev-parse --show-toplevel)"'
_BASE_SKILLS = ("start", "workflow", "review", "facts", "events", "recall", "feedback", "guide")
_TEAM_SKILLS = ("start", "workflow", "review", "facts", "events", "recall", "team-setup", "feedback", "guide")


@dataclass(frozen=True)
class AgentAdapter:
    """Per-agent settings and helpers for one coding agent.

    @doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4
    """

    name: str
    display_name: str
    hook_file: str
    hook_root: str
    post_edit_matcher: str
    skill_dir: str
    skill_call: str
    uses_shared_skills: bool
    extra_files: tuple[str, ...]
    hook_top_key: str
    hook_flat_unmatched: bool
    hook_supports_status: bool
    hook_agent_arg_events: tuple[str, ...]
    json_on_ok: bool
    json_only_protocol: bool
    env_vars: tuple[str, ...]
    supports_team: bool
    # The agent asks the user to approve a hook again whenever its command changes.
    hook_version_from_settings: bool = False
    # The path of a role definition, with {name} for the slot or the evaluator.
    team_agent_file: str = ""
    team_hooks: tuple[TeamHook, ...] = ()
    team_hook_argument: str = ""

    def matcher_for(self, event: str) -> str | None:
        """Return the tool matcher for a canonical hook event, or None."""
        return self.post_edit_matcher or None if event == "post_edit" else None

    def hook_command(self, event: str, args: str, command: str, version_free: str | None = None) -> str:
        """Return the shell command this agent's hook runs for one canonical event, from the version-free command if given."""
        suffix = f" --agent {self.name}" if event in self.hook_agent_arg_events else ""
        if version_free is not None:
            # The agent runs hooks in the user's shell, which may not read sh syntax (fish).
            return f"sh -c '{self.hook_root} && {version_free} {args}{suffix}'"
        return f"{self.hook_root} && {command} {args}{suffix}"

    def build_hooks(
        self,
        specs: Sequence[_HookSpecLike],
        events: Mapping[str, str],
        command: str,
        status_for: Callable[[str], str] | None = None,
        version_free: str | None = None,
    ) -> dict[str, list[dict[str, object]]]:
        """Return this agent's hook table built from the canonical hook specs."""
        hooks: dict[str, list[dict[str, object]]] = {}
        for spec in specs:
            entry: dict[str, object] = {
                "type": "command",
                "command": self.hook_command(spec.event, spec.args, command, version_free),
                "timeout": spec.timeout,
            }
            if version_free is not None:
                entry["commandWindows"] = self.hook_command(spec.event, spec.args, command)
            if spec.status and self.hook_supports_status and status_for is not None:
                entry["statusMessage"] = status_for(spec.status)
            matcher = dict(spec.matchers).get(self.name) or self.matcher_for(spec.event)
            # Agents with flat unmatched handlers list them directly under the event, not inside a group.
            group: dict[str, object] = entry if self.hook_flat_unmatched and not matcher else {"hooks": [entry]}
            if matcher:
                group = {"matcher": matcher, **group}
            hooks.setdefault(events[spec.event], []).append(group)
        return hooks

    def team_hook_group(self, hook: TeamHook, command: str, version_free: str | None = None) -> dict[str, object]:
        """Return the hook table entry of one team hook, from the version-free command if given."""

        def line(run: str) -> str:
            return f"{self.hook_root} && {run} {hook.name} {self.team_hook_argument or f'--agent {self.name}'}"

        entry: dict[str, object] = {"type": "command", "command": line(command) if version_free is None else f"sh -c '{line(version_free)}'", "timeout": hook.timeout}
        if version_free is not None:
            entry["commandWindows"] = line(command)
        if hook.matcher is not None:
            return {"matcher": hook.matcher, "hooks": [entry]}
        return entry if self.hook_flat_unmatched else {"hooks": [entry]}

    def wrap_hooks(self, hooks: dict[str, list[dict[str, object]]]) -> dict[str, object]:
        """Wrap a hook table under this agent's top-level JSON key."""
        return {self.hook_top_key: hooks}

    def extract_hook_commands(self, settings: object, event: str, windows: bool = False) -> list[object]:
        """Return the command strings registered for one hook event in this agent's JSON format, or those Windows runs."""
        if self.hook_flat_unmatched:
            commands: list[object] = []
            entries = settings.values() if isinstance(settings, dict) else ()
            for entry in entries:
                if not isinstance(entry, dict) or entry.get("enabled", True) is False:
                    continue
                items = entry.get(event, [])
                if not isinstance(items, list):
                    continue
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    handlers = item.get("hooks") if isinstance(item.get("hooks"), list) else [item]
                    commands += [
                        handler.get("command")
                        for handler in handlers
                        if isinstance(handler, dict) and handler.get("type", "command") == "command"
                    ]
            return commands
        table = settings.get(self.hook_top_key, {}) if isinstance(settings, dict) else {}
        groups = table.get(event, []) if isinstance(table, dict) else []
        if not isinstance(groups, list):
            return []
        return [
            (windows and hook.get("commandWindows")) or hook.get("command")
            for group in groups
            if isinstance(group, dict)
            for hook in (group.get("hooks", []) if isinstance(group.get("hooks"), list) else [])
            if isinstance(hook, dict) and hook.get("type") == "command"
        ]

    def common_files(self) -> tuple[str, ...]:
        """Return the common files managed for this agent."""
        return adapter_files(self)


# @doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4
ADAPTERS: dict[str, AgentAdapter] = {
    "claude": AgentAdapter(
        name="claude",
        display_name="Claude Code",
        hook_file=".claude/settings.json",
        hook_root='cd "$CLAUDE_PROJECT_DIR"',
        post_edit_matcher="Edit|Write|MultiEdit",
        skill_dir=".claude/skills",
        skill_call="/",
        uses_shared_skills=False,
        extra_files=("CLAUDE.md",),
        hook_top_key="hooks",
        hook_flat_unmatched=False,
        hook_supports_status=True,
        hook_agent_arg_events=(),
        json_on_ok=False,
        json_only_protocol=False,
        env_vars=("CLAUDECODE",),
        supports_team=True,
        team_agent_file=".claude/agents/{name}.md",
        team_hooks=(
            TeamHook("PreToolUse", "team-guard", "Read|Grep|Glob|Edit|Write|MultiEdit|NotebookEdit|Bash"),
            TeamHook("PostToolUse", "team-board", "*"),
            TeamHook("SubagentStart", "team-board"),
            TeamHook("SubagentStart", "team-report"),
            # The report hook runs the task's done criteria; a hook that times out lets the worker through unchecked.
            TeamHook("SubagentStop", "team-report", timeout=TEAM_REPORT_TIMEOUT),
        ),
        team_hook_argument='"$CLAUDE_PROJECT_DIR"',
    ),
    "codex": AgentAdapter(
        name="codex",
        display_name="Codex",
        hook_file=".codex/hooks.json",
        hook_root=_GIT_ROOT,
        post_edit_matcher="apply_patch",
        skill_dir=".agents/skills",
        skill_call="$",
        uses_shared_skills=True,
        extra_files=(".agents/skills/start/agents/openai.yaml",),
        hook_top_key="hooks",
        hook_flat_unmatched=False,
        hook_supports_status=True,
        hook_agent_arg_events=("post_edit", "stop"),
        json_on_ok=True,
        json_only_protocol=False,
        env_vars=("CODEX_THREAD_ID",),
        supports_team=True,
        hook_version_from_settings=True,
        team_agent_file=".codex/agents/{name}.toml",
        team_hooks=(
            TeamHook("PreToolUse", "team-guard", "apply_patch|Bash"),
            TeamHook("PostToolUse", "team-board", "*"),
            TeamHook("SubagentStart", "team-board"),
            TeamHook("SubagentStart", "team-report"),
            TeamHook("SubagentStop", "team-report", timeout=TEAM_REPORT_TIMEOUT),
        ),
    ),
    "antigravity": AgentAdapter(
        name="antigravity",
        display_name="Antigravity",
        hook_file=".agents/hooks.json",
        hook_root=_GIT_ROOT,
        post_edit_matcher="edit_file|write_file",
        skill_dir=".agents/skills",
        skill_call="/",
        uses_shared_skills=True,
        extra_files=(".agents/skills/start/agents/openai.yaml",),
        hook_top_key="projinit",
        hook_flat_unmatched=True,
        hook_supports_status=False,
        hook_agent_arg_events=("session_start", "post_edit", "stop"),
        json_on_ok=True,
        json_only_protocol=True,
        env_vars=("ANTIGRAVITY_AGENT", "ANTIGRAVITY_CONVERSATION_ID"),
        supports_team=True,
        team_agent_file=".agents/agents/{name}.md",
        team_hooks=(
            TeamHook("PreToolUse", "team-guard", "edit_file|write_file|run_command"),
            # A worker's report is a message to the lead, there before the worker stops.
            TeamHook("PreToolUse", "team-report", "send_message", TEAM_REPORT_TIMEOUT),
            TeamHook("PostToolUse", "team-board", "*"),
            TeamHook("Stop", "team-report"),
        ),
    ),
}


def get_adapter(agent: str) -> AgentAdapter:
    """Return the registered adapter for a coding agent, raising KeyError when unknown.

    @doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4
    """
    return ADAPTERS[agent]


def adapter_files(adapter: AgentAdapter) -> tuple[str, ...]:
    """Return the common files managed for one agent in canonical order.

    @doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4
    """
    skill_prefix = f"{adapter.skill_dir}/"
    files: list[str] = [path for path in adapter.extra_files if not path.startswith(skill_prefix)]
    files.append(adapter.hook_file)
    placed: set[str] = set(files)
    skills = _TEAM_SKILLS if adapter.supports_team else _BASE_SKILLS
    for skill in skills:
        files.append(f"{skill_prefix}{skill}/SKILL.md")
        prefix = f"{skill_prefix}{skill}/"
        for extra in adapter.extra_files:
            if extra.startswith(prefix) and extra not in placed:
                files.append(extra)
                placed.add(extra)
    for extra in adapter.extra_files:
        if extra not in placed:
            files.append(extra)
            placed.add(extra)
    return tuple(files)


def hook_files() -> dict[str, str]:
    """Return the hook settings path of every registered agent, mapped to its agent name.

    @doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4
    """
    return {adapter.hook_file: name for name, adapter in ADAPTERS.items()}


def skill_dirs() -> dict[str, str]:
    """Return the unique skill folders of the registered agents, mapped to their primary call prefix.

    @doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4
    """
    dirs: dict[str, str] = {}
    for adapter in ADAPTERS.values():
        dirs.setdefault(adapter.skill_dir, adapter.skill_call)
    return dirs
