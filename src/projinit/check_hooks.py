"""Verify that the hooks which run the checks automatically are installed.

@doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
"""

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from projinit import system
from projinit.agents import ADAPTERS, AgentAdapter, TeamHook, get_adapter
from projinit.config import CONFIG_FILE, Config, ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem, problem_count
from projinit.lang import t, words

# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
CLAUDE_SETTINGS = ADAPTERS["claude"].hook_file
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
PRE_COMMIT_HOOK = ".githooks/pre-commit"
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
COMMIT_MSG_HOOK = ".githooks/commit-msg"
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
HOOKS_PATH = ".githooks"
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
CODEX_HOOKS = ADAPTERS["codex"].hook_file
# @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
ANTIGRAVITY_HOOKS = ADAPTERS["antigravity"].hook_file
# @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
ANTIGRAVITY_ENTRY = ADAPTERS["antigravity"].hook_top_key


@dataclass(frozen=True)
class HookCommands:
    """The commands that the Stop, SessionStart, pre-commit and commit-msg hooks run.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """

    stop: str
    session_start: str
    post_edit: str
    pre_commit: str
    commit_msg: str
    codex_stop: str
    codex_session_start: str
    codex_post_edit: str
    antigravity_stop: str = ""
    antigravity_session_start: str = ""
    antigravity_post_edit: str = ""
    extra_agents: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = ()

    def for_agent(self, agent: str) -> dict[str, str]:
        """Return the expected hook commands of one agent keyed by canonical event name."""
        if agent == "claude":
            return {"stop": self.stop, "session_start": self.session_start, "post_edit": self.post_edit}
        if agent == "codex":
            return {"stop": self.codex_stop, "session_start": self.codex_session_start, "post_edit": self.codex_post_edit}
        if agent == "antigravity":
            return {
                "stop": self.antigravity_stop,
                "session_start": self.antigravity_session_start,
                "post_edit": self.antigravity_post_edit,
            }
        extra = dict(self.extra_agents)
        if agent in extra:
            return dict(extra[agent])
        raise KeyError(agent)


@dataclass(frozen=True)
class HookSpec:
    """One agent hook in the agent-neutral list: what it runs, when, and how each agent matches it.

    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    """

    event: str
    args: str
    timeout: int
    matchers: tuple[tuple[str, str], ...] = ()
    status: str = ""


# @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
HOOK_SPECS = (
    HookSpec("session_start", "context", 120),
    HookSpec(
        "post_edit",
        "check --hook post-edit",
        60,
        tuple((name, adapter.post_edit_matcher) for name, adapter in ADAPTERS.items() if adapter.post_edit_matcher),
    ),
    HookSpec("stop", "check --hook stop", 180, status="hook_stop_status"),
)
# @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
HOOK_EVENTS = {"session_start": "SessionStart", "post_edit": "PostToolUse", "stop": "Stop"}
# @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
HOOK_ROOTS = {name: adapter.hook_root for name, adapter in ADAPTERS.items()}

_RELEASE_RE = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
# Takes only digits and dots from [projinit] version, so nothing else in the settings can reach the command.
# The C locale makes the last .* match any byte; elsewhere GNU sed stops at an invalid one and keeps the rest.
# It stands inside the single quotes of sh -c, so it has none itself.
_READ_VERSION = (
    r'v=$(LC_ALL=C sed -n "/^\[projinit\]/,/^\[/s/^ *version *= *.\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)[^0-9A-Za-z.+-].*/\1/p" '
    + f"{CONFIG_FILE} || :)"
)


def agent_hook_command(agent: str, spec: HookSpec, command: str, version_free: str | None = None) -> str:
    """Return the shell command an agent's hook runs for one entry of the hook list.

    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    """
    return get_adapter(agent).hook_command(spec.event, spec.args, command, version_free)


def agent_hooks(agent: str, command: str, config: Config | None = None) -> dict:
    """Return the hooks table of an agent built from the hook list.

    With settings, an agent that approves hooks by their command gets one that reads the version from the settings.

    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    version_free = _version_free_command(agent, config) if config is not None else None
    return get_adapter(agent).build_hooks(
        HOOK_SPECS,
        HOOK_EVENTS,
        command,
        lambda key: getattr(words(), key),
        version_free,
    )


def agent_team_hooks(agent: str, command: str, config: Config | None = None) -> list[tuple[TeamHook, dict[str, object]]]:
    """Return the team hooks of an agent, each with its entry in the agent's hook table.

    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    adapter = get_adapter(agent)
    version_free = _version_free_command(agent, config) if config is not None else None
    return [(hook, adapter.team_hook_group(hook, command, version_free)) for hook in adapter.team_hooks]


def projinit_command(config: Config) -> str | None:
    """Return the command that runs projinit for a project, or None when the settings cannot make one.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    if config.command:
        return config.command
    if not config.source or not config.version:
        return None
    return f"uvx --from {config.source}@v{config.version} projinit"


def _version_free_command(agent: str, config: Config) -> str | None:
    """Return the projinit command that reads its version when it runs, or None when the version is written in."""
    if not get_adapter(agent).hook_version_from_settings:
        return None
    if config.command or not config.source or "'" in config.source or not _RELEASE_RE.fullmatch(config.version):
        return None
    return f'{_READ_VERSION} && [ -n "$v" ] && uvx --from "{config.source}@v$v" projinit'


def hook_commands(config: Config) -> HookCommands | None:
    """Return the hook commands built from the settings, or None when they cannot be built.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    command = projinit_command(config)
    if command is None:
        return None
    specs = {spec.event: spec for spec in HOOK_SPECS}

    def expected(agent: str, event: str) -> str:
        return agent_hook_command(agent, specs[event], command, _version_free_command(agent, config))

    extra = tuple(
        (name, tuple((event, expected(name, event)) for event in ("stop", "session_start", "post_edit")))
        for name in ADAPTERS
        if name not in ("claude", "codex", "antigravity")
    )
    return HookCommands(
        stop=expected("claude", "stop"),
        session_start=expected("claude", "session_start"),
        post_edit=expected("claude", "post_edit"),
        pre_commit=f"{command} check --hook pre-commit",
        commit_msg=f'{command} commit-msg "$1"',
        codex_stop=expected("codex", "stop"),
        codex_session_start=expected("codex", "session_start"),
        codex_post_edit=expected("codex", "post_edit"),
        antigravity_stop=expected("antigravity", "stop"),
        antigravity_session_start=expected("antigravity", "session_start"),
        antigravity_post_edit=expected("antigravity", "post_edit"),
        extra_agents=extra,
    )


def check_stop_hook(project: Project, expected: str) -> list[Problem]:
    """Report a missing or malformed Claude Code Stop hook that runs the checks.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    path = project.root / CLAUDE_SETTINGS
    if not path.is_file():
        return [Problem(path, 1, t("Claude Code 설정 없음: {claude_settings}", claude_settings=CLAUDE_SETTINGS))]
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [Problem(path, error.lineno, t("JSON 형식 오류: {detail}", detail=error.msg))]
    if expected not in get_adapter("claude").extract_hook_commands(settings, "Stop"):
        return [Problem(path, 1, t("Stop hook에 검사 명령 없음: {expected}", expected=expected))]
    return []


def check_session_start_hook(project: Project, expected: str) -> list[Problem]:
    """Report a missing Claude Code SessionStart hook that prints the session context.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    path = project.root / CLAUDE_SETTINGS
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    if expected not in get_adapter("claude").extract_hook_commands(settings, "SessionStart"):
        return [Problem(path, 1, t("SessionStart hook에 안내 명령 없음: {expected}", expected=expected))]
    return []


def check_post_edit_hook(project: Project, expected: str) -> list[Problem]:
    """Report a missing Claude Code PostToolUse hook that runs the quick checks after edits.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    path = project.root / CLAUDE_SETTINGS
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    if expected not in get_adapter("claude").extract_hook_commands(settings, "PostToolUse"):
        return [Problem(path, 1, t("PostToolUse hook에 편집 뒤 검사 명령 없음: {expected}", expected=expected))]
    return []


def _check_adapter_hooks(project: Project, adapter: AgentAdapter, expected: dict[str, str]) -> list[Problem]:
    path = project.root / adapter.hook_file
    if not path.is_file():
        return [Problem(path, 1, t("{agent} hook 설정 없음: {hook_file}", agent=adapter.display_name, hook_file=adapter.hook_file))]
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [Problem(path, error.lineno, t("JSON 형식 오류: {detail}", detail=error.msg))]
    problems = []
    for key in ("stop", "session_start", "post_edit"):
        event = HOOK_EVENTS[key]
        command = expected[key]
        if command not in adapter.extract_hook_commands(settings, event):
            problems.append(Problem(path, 1, t("{agent} {event} hook에 명령 없음: {expected}", agent=adapter.display_name, event=event, expected=command)))
    return problems


def check_codex_hooks(project: Project, commands: HookCommands) -> list[Problem]:
    """Report a missing or malformed Codex hooks file, or a missing Stop, SessionStart or PostToolUse hook.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    return _check_adapter_hooks(project, get_adapter("codex"), commands.for_agent("codex"))


def check_antigravity_hooks(project: Project, commands: HookCommands) -> list[Problem]:
    """Report a missing or malformed Antigravity hooks file, or a missing Stop, SessionStart or PostToolUse hook.

    @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    return _check_adapter_hooks(project, get_adapter("antigravity"), commands.for_agent("antigravity"))


def check_agent_hooks(project: Project, agent: str, commands: HookCommands) -> list[Problem]:
    """Check the hook settings file of one registered agent.

    @doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4
    """
    if agent == "claude":
        return (
            check_stop_hook(project, commands.stop)
            + check_session_start_hook(project, commands.session_start)
            + check_post_edit_hook(project, commands.post_edit)
        )
    return _check_adapter_hooks(project, get_adapter(agent), commands.for_agent(agent))


def check_team_hooks(project: Project, agent: str) -> list[Problem]:
    """Report the team hooks missing from the hook settings of one agent while the team is on.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    command = projinit_command(project.config)
    adapter = get_adapter(agent)
    path = project.root / adapter.hook_file
    if not project.config.team.enabled or command is None:
        return []
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []  # check_agent_hooks reports the file
    problems = []
    for hook, group in agent_team_hooks(agent, command, project.config):
        entries = group["hooks"] if isinstance(group.get("hooks"), list) else [group]
        expected = entries[0]["command"]
        if expected not in adapter.extract_hook_commands(settings, hook.event):
            problems.append(Problem(path, 1, t("{agent} {event}에 팀 hook 없음: {expected}", agent=adapter.display_name, event=hook.event, expected=expected)))
    return problems


def check_pre_commit(project: Project, expected: str) -> list[Problem]:
    """Report a missing, non-executable or unrelated git pre-commit hook.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    return _check_git_hook(project.root, PRE_COMMIT_HOOK, expected)


def check_commit_msg_hook(project: Project, expected: str) -> list[Problem]:
    """Report a missing, non-executable or unrelated git commit-msg hook.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    return _check_git_hook(project.root, COMMIT_MSG_HOOK, expected)


def _check_git_hook(root: Path, relative: str, command: str) -> list[Problem]:
    path = root / relative
    name = path.name
    if not path.is_file():
        return [Problem(path, 1, t("{name} hook 없음: {relative}", name=name, relative=relative))]
    problems = []
    if system.is_windows():
        if _index_mode(root, relative) == "100644":
            problems.append(Problem(path, 1, t("{name} hook에 실행 권한 없음 (git update-index --chmod=+x {relative})", name=name, relative=relative)))
    elif not os.access(path, os.X_OK):
        problems.append(Problem(path, 1, t("{name} hook에 실행 권한 없음", name=name)))
    if command not in path.read_text(encoding="utf-8"):
        problems.append(Problem(path, 1, t("{name} hook에 검사 명령 없음: {command}", name=name, command=command)))
    return problems


def _index_mode(root: Path, relative: str) -> str:
    """Return the file mode in the git index, or an empty string when the file is not there."""
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "--stage", "--", relative], capture_output=True, encoding="utf-8")
    return listed.stdout.partition(" ")[0] if listed.returncode == 0 else ""


def _names_our_hooks(root: Path, configured: str) -> bool:
    """Return whether an absolute hooks path is the hooks directory of this working tree or of the main one.

    Claude Code rewrites the relative path to an absolute one when it makes a worktree for an isolated subagent.
    """
    path = Path(configured)
    if not path.is_absolute():
        return False
    shown = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, encoding="utf-8"
    )
    trees = [root] + ([Path(shown.stdout.strip()).parent] if shown.returncode == 0 else [])
    return path.is_dir() and any(path.resolve() == (tree / HOOKS_PATH).resolve() for tree in trees)


def check_hooks_path(root: Path) -> list[Problem]:
    """Report when git is not configured to use the repository's hooks directory.

    An absolute path to the same directory counts too.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    inside = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"], capture_output=True, encoding="utf-8"
    )
    if inside.returncode != 0:
        return [Problem(root, 1, t("git 저장소가 아님"))]
    configured = subprocess.run(
        ["git", "-C", str(root), "config", "--get", "core.hooksPath"], capture_output=True, encoding="utf-8"
    ).stdout.strip()
    if configured != HOOKS_PATH and not _names_our_hooks(root, configured):
        return [
            Problem(root, 1, t("git core.hooksPath가 {hooks_path}가 아님 (git config core.hooksPath {hooks_path})", hooks_path=HOOKS_PATH))
        ]
    return []


def main(argv: list[str] | None = None) -> int:
    """Run every hook installation check and print problems; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    root = parser.parse_args(argv).root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    commands = hook_commands(project.config)
    if commands is None:
        problems = [
            Problem(
                root / CONFIG_FILE,
                1,
                t("설정에 projinit.command도, source와 version도 없어 hook 명령을 만들 수 없음"),
            )
        ]
    else:
        problems = []
        for agent in project.config.agents:
            problems += check_agent_hooks(project, agent, commands) + check_team_hooks(project, agent)
        problems += check_pre_commit(project, commands.pre_commit) + check_commit_msg_hook(project, commands.commit_msg)
    problems += check_hooks_path(root)
    for problem in problems:
        print(problem.format(root))
    if problems:
        print(problem_count("check_hooks", len(problems)))
        return 1
    agents = ", ".join(project.config.agents) or t("없음")
    print(t("check_hooks: 통과 (에이전트 hook: {agents}, pre-commit, commit-msg, core.hooksPath)", agents=agents))
    return 0


if __name__ == "__main__":
    sys.exit(main())
