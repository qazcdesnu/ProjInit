"""Verify that the hooks which run the checks automatically are installed.

@doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
"""

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from projinit import system
from projinit.config import CONFIG_FILE, Config, ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem, problem_count
from projinit.lang import t, words

# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
CLAUDE_SETTINGS = ".claude/settings.json"
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
PRE_COMMIT_HOOK = ".githooks/pre-commit"
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
COMMIT_MSG_HOOK = ".githooks/commit-msg"
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
HOOKS_PATH = ".githooks"
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
CODEX_HOOKS = ".codex/hooks.json"
# @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
# @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
ANTIGRAVITY_HOOKS = ".agents/hooks.json"
# @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
ANTIGRAVITY_ENTRY = "projinit"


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
    HookSpec("post_edit", "check --hook post-edit", 60, (("claude", "Edit|Write|MultiEdit"), ("codex", "apply_patch"), ("antigravity", "edit_file|write_file"))),
    HookSpec("stop", "check --hook stop", 180, status="hook_stop_status"),
)
# @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
HOOK_EVENTS = {"session_start": "SessionStart", "post_edit": "PostToolUse", "stop": "Stop"}
# @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
HOOK_ROOTS = {
    "claude": 'cd "$CLAUDE_PROJECT_DIR"',
    "codex": 'cd "$(git rev-parse --show-toplevel)"',
    "antigravity": 'cd "$(git rev-parse --show-toplevel)"',
}


def agent_hook_command(agent: str, spec: HookSpec, command: str) -> str:
    """Return the shell command an agent's hook runs for one entry of the hook list.

    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    """
    # Codex reads the checks' output in its own form; Antigravity reads every hook's output as JSON.
    formatted = (agent == "codex" and spec.args.startswith("check ")) or agent == "antigravity"
    suffix = f" --agent {agent}" if formatted else ""
    return f"{HOOK_ROOTS[agent]} && {command} {spec.args}{suffix}"


def agent_hooks(agent: str, command: str) -> dict:
    """Return the hooks table of an agent built from the hook list.

    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    hooks: dict = {}
    for spec in HOOK_SPECS:
        entry: dict = {"type": "command", "command": agent_hook_command(agent, spec, command), "timeout": spec.timeout}
        if spec.status and agent != "antigravity":
            entry["statusMessage"] = getattr(words(), spec.status)
        matcher = dict(spec.matchers).get(agent)
        # Antigravity lists the handlers of an event without a matcher directly, not in a group.
        group: dict = entry if agent == "antigravity" and not matcher else {"hooks": [entry]}
        if matcher:
            group = {"matcher": matcher, **group}
        hooks.setdefault(HOOK_EVENTS[spec.event], []).append(group)
    return hooks


def projinit_command(config: Config) -> str | None:
    """Return the command that runs projinit for a project, or None when the settings cannot make one.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    if config.command:
        return config.command
    if not config.source or not config.version:
        return None
    return f"uvx --from {config.source}@v{config.version} projinit"


def hook_commands(config: Config) -> HookCommands | None:
    """Return the hook commands built from the settings, or None when they cannot be built.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    command = projinit_command(config)
    if command is None:
        return None
    specs = {spec.event: spec for spec in HOOK_SPECS}
    return HookCommands(
        stop=agent_hook_command("claude", specs["stop"], command),
        session_start=agent_hook_command("claude", specs["session_start"], command),
        post_edit=agent_hook_command("claude", specs["post_edit"], command),
        pre_commit=f"{command} check --hook pre-commit",
        commit_msg=f'{command} commit-msg "$1"',
        codex_stop=agent_hook_command("codex", specs["stop"], command),
        codex_session_start=agent_hook_command("codex", specs["session_start"], command),
        codex_post_edit=agent_hook_command("codex", specs["post_edit"], command),
        antigravity_stop=agent_hook_command("antigravity", specs["stop"], command),
        antigravity_session_start=agent_hook_command("antigravity", specs["session_start"], command),
        antigravity_post_edit=agent_hook_command("antigravity", specs["post_edit"], command),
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
    if expected not in _hook_commands(settings, "Stop"):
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
    if expected not in _hook_commands(settings, "SessionStart"):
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
    if expected not in _hook_commands(settings, "PostToolUse"):
        return [Problem(path, 1, t("PostToolUse hook에 편집 뒤 검사 명령 없음: {expected}", expected=expected))]
    return []


def _hook_commands(settings: object, event: str) -> list[object]:
    groups = settings.get("hooks", {}).get(event, []) if isinstance(settings, dict) else []
    return [
        hook.get("command")
        for group in groups
        if isinstance(group, dict)
        for hook in group.get("hooks", [])
        if isinstance(hook, dict) and hook.get("type") == "command"
    ]


def check_codex_hooks(project: Project, commands: HookCommands) -> list[Problem]:
    """Report a missing or malformed Codex hooks file, or a missing Stop, SessionStart or PostToolUse hook.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    path = project.root / CODEX_HOOKS
    if not path.is_file():
        return [Problem(path, 1, t("Codex hook 설정 없음: {codex_hooks}", codex_hooks=CODEX_HOOKS))]
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [Problem(path, error.lineno, t("JSON 형식 오류: {detail}", detail=error.msg))]
    problems = []
    for event, expected in (("Stop", commands.codex_stop), ("SessionStart", commands.codex_session_start), ("PostToolUse", commands.codex_post_edit)):
        if expected not in _hook_commands(settings, event):
            problems.append(Problem(path, 1, t("Codex {event} hook에 명령 없음: {expected}", event=event, expected=expected)))
    return problems


def check_antigravity_hooks(project: Project, commands: HookCommands) -> list[Problem]:
    """Report a missing or malformed Antigravity hooks file, or a missing Stop, SessionStart or PostToolUse hook.

    @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    path = project.root / ANTIGRAVITY_HOOKS
    if not path.is_file():
        return [Problem(path, 1, t("Antigravity hook 설정 없음: {antigravity_hooks}", antigravity_hooks=ANTIGRAVITY_HOOKS))]
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [Problem(path, error.lineno, t("JSON 형식 오류: {detail}", detail=error.msg))]
    expected_hooks = (
        ("Stop", commands.antigravity_stop),
        ("SessionStart", commands.antigravity_session_start),
        ("PostToolUse", commands.antigravity_post_edit),
    )
    problems = []
    for event, expected in expected_hooks:
        if expected not in _antigravity_commands(settings, event):
            problems.append(Problem(path, 1, t("Antigravity {event} hook에 명령 없음: {expected}", event=event, expected=expected)))
    return problems


def _antigravity_commands(settings: object, event: str) -> list[object]:
    """Return the commands of one event across every named entry that is on, handlers listed directly or in groups."""
    commands: list[object] = []
    entries = settings.values() if isinstance(settings, dict) else ()
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("enabled", True) is False:
            continue
        for item in entry.get(event, []) if isinstance(entry.get(event), list) else []:
            if not isinstance(item, dict):
                continue
            handlers = item.get("hooks") if isinstance(item.get("hooks"), list) else [item]
            commands += [handler.get("command") for handler in handlers if isinstance(handler, dict) and handler.get("type", "command") == "command"]
    return commands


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


def check_hooks_path(root: Path) -> list[Problem]:
    """Report when git is not configured to use the repository's hooks directory.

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
    if configured != HOOKS_PATH:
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
        if "claude" in project.config.agents:
            problems += (
                check_stop_hook(project, commands.stop)
                + check_session_start_hook(project, commands.session_start)
                + check_post_edit_hook(project, commands.post_edit)
            )
        if "codex" in project.config.agents:
            problems += check_codex_hooks(project, commands)
        if "antigravity" in project.config.agents:
            problems += check_antigravity_hooks(project, commands)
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
