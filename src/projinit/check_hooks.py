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

from projinit.config import CONFIG_FILE, Config, ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem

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
    return HookCommands(
        stop=f'cd "$CLAUDE_PROJECT_DIR" && {command} check --hook stop',
        session_start=f'cd "$CLAUDE_PROJECT_DIR" && {command} context',
        post_edit=f'cd "$CLAUDE_PROJECT_DIR" && {command} check --hook post-edit',
        pre_commit=f"{command} check --hook pre-commit",
        commit_msg=f'{command} commit-msg "$1"',
        codex_stop=f'cd "$(git rev-parse --show-toplevel)" && {command} check --hook stop --agent codex',
        codex_session_start=f'cd "$(git rev-parse --show-toplevel)" && {command} context',
    )


def check_stop_hook(project: Project, expected: str) -> list[Problem]:
    """Report a missing or malformed Claude Code Stop hook that runs the checks.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    path = project.root / CLAUDE_SETTINGS
    if not path.is_file():
        return [Problem(path, 1, f"Claude Code 설정 없음: {CLAUDE_SETTINGS}")]
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [Problem(path, error.lineno, f"JSON 형식 오류: {error.msg}")]
    if expected not in _hook_commands(settings, "Stop"):
        return [Problem(path, 1, f"Stop hook에 검사 명령 없음: {expected}")]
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
        return [Problem(path, 1, f"SessionStart hook에 안내 명령 없음: {expected}")]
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
        return [Problem(path, 1, f"PostToolUse hook에 편집 뒤 검사 명령 없음: {expected}")]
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
    """Report a missing or malformed Codex hooks file, or a missing Stop or SessionStart hook.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    path = project.root / CODEX_HOOKS
    if not path.is_file():
        return [Problem(path, 1, f"Codex hook 설정 없음: {CODEX_HOOKS}")]
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [Problem(path, error.lineno, f"JSON 형식 오류: {error.msg}")]
    problems = []
    for event, expected in (("Stop", commands.codex_stop), ("SessionStart", commands.codex_session_start)):
        if expected not in _hook_commands(settings, event):
            problems.append(Problem(path, 1, f"Codex {event} hook에 명령 없음: {expected}"))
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
        return [Problem(path, 1, f"{name} hook 없음: {relative}")]
    problems = []
    if not os.access(path, os.X_OK):
        problems.append(Problem(path, 1, f"{name} hook에 실행 권한 없음"))
    if command not in path.read_text(encoding="utf-8"):
        problems.append(Problem(path, 1, f"{name} hook에 검사 명령 없음: {command}"))
    return problems


def check_hooks_path(root: Path) -> list[Problem]:
    """Report when git is not configured to use the repository's hooks directory.

    @doc: knowledge/semantic/design/Checkers.md#8-강제-장치-검사기
    """
    inside = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True
    )
    if inside.returncode != 0:
        return [Problem(root, 1, "git 저장소가 아님")]
    configured = subprocess.run(
        ["git", "-C", str(root), "config", "--get", "core.hooksPath"], capture_output=True, text=True
    ).stdout.strip()
    if configured != HOOKS_PATH:
        return [
            Problem(root, 1, f"git core.hooksPath가 {HOOKS_PATH}가 아님 (git config core.hooksPath {HOOKS_PATH})")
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
                "설정에 projinit.command도, source와 version도 없어 hook 명령을 만들 수 없음",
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
        problems += check_pre_commit(project, commands.pre_commit) + check_commit_msg_hook(project, commands.commit_msg)
    problems += check_hooks_path(root)
    for problem in problems:
        print(problem.format(root))
    if problems:
        print(f"check_hooks: 문제 {len(problems)}건")
        return 1
    agents = ", ".join(project.config.agents) or "없음"
    print(f"check_hooks: 통과 (에이전트 hook: {agents}, pre-commit, commit-msg, core.hooksPath)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
