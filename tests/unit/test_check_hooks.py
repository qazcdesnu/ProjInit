"""Tests for the hook installation checker.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import io
import json
import subprocess
import unittest
from contextlib import redirect_stdout

from tests.support import RepoTestCase
from projinit.check_hooks import (
    HOOKS_PATH,
    CODEX_HOOKS,
    check_codex_hooks,
    check_commit_msg_hook,
    check_hooks_path,
    check_post_edit_hook,
    check_pre_commit,
    check_session_start_hook,
    check_stop_hook,
    hook_commands,
    main,
    projinit_command,
)
from projinit.config import Config, load_project
from projinit.system import is_windows

_COMMANDS = hook_commands(Config(command="uv run projinit"))


class HookCommandsTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_commands_come_from_the_settings(self) -> None:
        self.assertEqual(_COMMANDS.stop, 'cd "$CLAUDE_PROJECT_DIR" && uv run projinit check --hook stop')
        self.assertEqual(_COMMANDS.session_start, 'cd "$CLAUDE_PROJECT_DIR" && uv run projinit context')
        self.assertEqual(_COMMANDS.post_edit, 'cd "$CLAUDE_PROJECT_DIR" && uv run projinit check --hook post-edit')
        self.assertEqual(_COMMANDS.codex_stop, 'cd "$(git rev-parse --show-toplevel)" && uv run projinit check --hook stop --agent codex')
        self.assertEqual(_COMMANDS.codex_session_start, 'cd "$(git rev-parse --show-toplevel)" && uv run projinit context')
        self.assertEqual(_COMMANDS.pre_commit, "uv run projinit check --hook pre-commit")
        self.assertEqual(_COMMANDS.commit_msg, 'uv run projinit commit-msg "$1"')

    def test_uvx_command_from_source_and_version(self) -> None:
        config = Config(source="git+https://example.com/ProjInit", version="0.1.0")
        self.assertEqual(projinit_command(config), "uvx --from git+https://example.com/ProjInit@v0.1.0 projinit")

    def test_no_command_without_settings(self) -> None:
        self.assertIsNone(hook_commands(Config()))
        self.assertIsNone(hook_commands(Config(source="git+https://example.com/ProjInit")))


class CheckHooksTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write_settings(self.settings(_COMMANDS.stop, _COMMANDS.session_start))
        hook = self.write(".githooks/pre-commit", f"#!/bin/sh\nexec {_COMMANDS.pre_commit}\n")
        hook.chmod(0o755)
        self.write(".githooks/commit-msg", f"#!/bin/sh\nexec {_COMMANDS.commit_msg}\n").chmod(0o755)
        self.git("init", "-q")
        self.git("config", "core.hooksPath", HOOKS_PATH)

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    @staticmethod
    def settings(stop: str, session_start: str) -> object:
        return {
            "hooks": {
                "SessionStart": [{"hooks": [{"type": "command", "command": session_start}]}],
                "Stop": [{"hooks": [{"type": "command", "command": stop}]}],
            }
        }

    def write_settings(self, settings: object) -> None:
        self.write(".claude/settings.json", json.dumps(settings))

    def messages(self) -> list[str]:
        project = load_project(self.root)
        problems = (
            check_stop_hook(project, _COMMANDS.stop)
            + check_session_start_hook(project, _COMMANDS.session_start)
            + check_pre_commit(project, _COMMANDS.pre_commit)
            + check_commit_msg_hook(project, _COMMANDS.commit_msg)
            + check_hooks_path(self.root)
        )
        return [problem.message for problem in problems]

    def test_installed_hooks_pass(self) -> None:
        self.assertEqual(self.messages(), [])

    def test_reports_stop_hook_problems(self) -> None:
        (self.root / ".claude/settings.json").unlink()
        self.assertIn("Claude Code 설정 없음: .claude/settings.json", self.messages())
        self.write(".claude/settings.json", "{not json")
        self.assertTrue(self.messages()[0].startswith("JSON 형식 오류"))
        self.assertFalse(any(message.startswith("SessionStart") for message in self.messages()))
        self.write_settings(self.settings("true", _COMMANDS.session_start))
        self.assertIn(f"Stop hook에 검사 명령 없음: {_COMMANDS.stop}", self.messages())

    def test_reports_missing_session_start_hook(self) -> None:
        self.write_settings({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": _COMMANDS.stop}]}]}})
        self.assertEqual(self.messages(), [f"SessionStart hook에 안내 명령 없음: {_COMMANDS.session_start}"])

    def test_reports_missing_post_edit_hook(self) -> None:
        project = load_project(self.root)
        self.assertEqual(
            [problem.message for problem in check_post_edit_hook(project, _COMMANDS.post_edit)],
            [f"PostToolUse hook에 편집 뒤 검사 명령 없음: {_COMMANDS.post_edit}"],
        )
        settings = self.settings(_COMMANDS.stop, _COMMANDS.session_start)
        settings["hooks"]["PostToolUse"] = [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": _COMMANDS.post_edit}]}]
        self.write_settings(settings)
        self.assertEqual(check_post_edit_hook(project, _COMMANDS.post_edit), [])

    def test_reports_pre_commit_problems(self) -> None:
        hook = self.root / ".githooks/pre-commit"
        hook.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        hook.chmod(0o644)
        messages = self.messages()
        if not is_windows():
            # Windows has no executable bit; tests/unit/test_system.py covers the mode in the index.
            self.assertIn("pre-commit hook에 실행 권한 없음", messages)
        self.assertIn(f"pre-commit hook에 검사 명령 없음: {_COMMANDS.pre_commit}", messages)
        hook.unlink()
        self.assertIn("pre-commit hook 없음: .githooks/pre-commit", self.messages())

    def write_codex_hooks(self, stop: str, session_start: str, post_edit: str = _COMMANDS.codex_post_edit) -> None:
        settings = self.settings(stop, session_start)
        settings["hooks"]["PostToolUse"] = [{"matcher": "apply_patch", "hooks": [{"type": "command", "command": post_edit}]}]
        self.write(CODEX_HOOKS, json.dumps(settings))

    def test_codex_hooks(self) -> None:
        project = load_project(self.root)
        self.assertEqual([p.message for p in check_codex_hooks(project, _COMMANDS)], [f"Codex hook 설정 없음: {CODEX_HOOKS}"])
        self.write(CODEX_HOOKS, "{oops")
        self.assertTrue(check_codex_hooks(project, _COMMANDS)[0].message.startswith("JSON 형식 오류"))
        self.write_codex_hooks(_COMMANDS.stop, _COMMANDS.codex_session_start)
        self.assertEqual([p.message for p in check_codex_hooks(project, _COMMANDS)], [f"Codex Stop hook에 명령 없음: {_COMMANDS.codex_stop}"])
        self.write_codex_hooks(_COMMANDS.codex_stop, _COMMANDS.codex_session_start, "echo")
        self.assertEqual([p.message for p in check_codex_hooks(project, _COMMANDS)], [f"Codex PostToolUse hook에 명령 없음: {_COMMANDS.codex_post_edit}"])
        self.write_codex_hooks(_COMMANDS.codex_stop, _COMMANDS.codex_session_start)
        self.assertEqual(check_codex_hooks(project, _COMMANDS), [])

    def test_both_agents_hooks_come_from_one_list(self) -> None:
        from projinit.check_hooks import agent_hooks

        claude, codex = agent_hooks("claude", "uv run projinit"), agent_hooks("codex", "uv run projinit")
        self.assertEqual(list(claude), list(codex))
        self.assertEqual((claude["PostToolUse"][0]["matcher"], codex["PostToolUse"][0]["matcher"]), ("Edit|Write|MultiEdit", "apply_patch"))
        self.assertEqual(codex["PostToolUse"][0]["hooks"][0]["command"], _COMMANDS.codex_post_edit)
        self.assertTrue(_COMMANDS.codex_post_edit.endswith("check --hook post-edit --agent codex"))

    def test_main_checks_only_the_enabled_agents(self) -> None:
        self.write("projinit.toml", '[projinit]\ncommand = "uv run projinit"\nagents = ["codex"]\n')
        (self.root / ".claude/settings.json").unlink()
        self.write_codex_hooks(_COMMANDS.codex_stop, _COMMANDS.codex_session_start)
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root)])
        self.assertEqual(code, 0, output.getvalue())
        self.write("projinit.toml", '[projinit]\ncommand = "uv run projinit"\nagents = ["claude", "codex"]\n')
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--root", str(self.root)]), 1)

    def test_reports_missing_commit_msg_hook(self) -> None:
        (self.root / ".githooks/commit-msg").unlink()
        self.assertIn("commit-msg hook 없음: .githooks/commit-msg", self.messages())

    def test_reports_hooks_path_problems(self) -> None:
        self.git("config", "--unset", "core.hooksPath")
        self.assertTrue(any(message.startswith("git core.hooksPath가") for message in self.messages()))
        subprocess.run(["rm", "-rf", str(self.root / ".git")], check=True)
        self.assertIn("git 저장소가 아님", self.messages())
