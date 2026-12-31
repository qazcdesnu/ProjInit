"""Tests for the hook installation checker.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import dataclasses
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tests.support import RepoTestCase
from projinit.check_hooks import (
    HOOK_SPECS,
    HOOKS_PATH,
    CODEX_HOOKS,
    agent_hook_command,
    agent_hooks,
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


_SOURCE = "git+https://example.com/ProjInit"
_PINNED = Config(source=_SOURCE, version="1.1.0")


def _entries(agent: str, config: Config) -> list[dict]:
    """Return the handlers of an agent's hooks in the order of the hook list."""
    table = agent_hooks(agent, projinit_command(config) or "", config)
    return [handler for groups in table.values() for group in groups for handler in group.get("hooks", [group])]


class CodexVersionTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_only_the_windows_command_carries_the_version(self) -> None:
        old, new = _entries("codex", _PINNED), _entries("codex", dataclasses.replace(_PINNED, version="1.2.0"))
        self.assertEqual([entry["command"] for entry in old], [entry["command"] for entry in new])
        self.assertNotIn("1.1.0", json.dumps([entry["command"] for entry in old]))
        root = 'cd "$(git rev-parse --show-toplevel)"'
        self.assertEqual(
            [entry["commandWindows"] for entry in new],
            [
                f"{root} && uvx --from {_SOURCE}@v1.2.0 projinit {args}"
                for args in ("context", "check --hook post-edit --agent codex", "check --hook stop --agent codex")
            ],
        )
        other = _entries("codex", dataclasses.replace(_PINNED, source="git+https://example.com/Other"))
        self.assertNotEqual(old[0]["command"], other[0]["command"])

    def test_the_command_is_the_one_in_the_design(self) -> None:
        design = Path(__file__).parents[2].joinpath("knowledge/semantic/design/Agents.md").read_text(encoding="utf-8")
        commands = hook_commands(dataclasses.replace(_PINNED, source="<source>"))
        assert commands is not None
        self.assertIn(f"```sh\n{commands.codex_stop}\n```", design)

    def test_the_command_is_one_quoted_word_for_sh_in_any_shell(self) -> None:
        for entry in _entries("codex", _PINNED):
            command = entry["command"]
            self.assertTrue(command.startswith("sh -c '") and command.endswith("'"), command)
            self.assertEqual(command.count("'"), 2)
            # In single quotes fish still reads a doubled backslash as one.
            self.assertNotIn("\\\\", command)
            self.assertNotIn("sh -c", entry["commandWindows"])

    def test_a_run_command_or_another_version_form_is_written_as_is(self) -> None:
        configs = [dataclasses.replace(_PINNED, command="uv run projinit"), dataclasses.replace(_PINNED, source="git+file:///it's")]
        configs += [dataclasses.replace(_PINNED, version=version) for version in ("1.2.0rc1", "1.2", "1.2.0.1", "main", "1.2.0\n")]
        for config in configs:
            with self.subTest(command=config.command, version=config.version):
                entry = _entries("codex", config)[0]
                self.assertEqual(entry["command"], f'cd "$(git rev-parse --show-toplevel)" && {projinit_command(config)} context')
                self.assertNotIn("commandWindows", entry)

    def test_the_other_hooks_keep_the_version(self) -> None:
        commands = hook_commands(_PINNED)
        assert commands is not None
        pinned = f"uvx --from {_SOURCE}@v1.1.0 projinit"
        self.assertEqual(commands.pre_commit, f"{pinned} check --hook pre-commit")
        self.assertEqual(commands.commit_msg, f'{pinned} commit-msg "$1"')
        for agent in ("claude", "antigravity"):
            self.assertEqual(agent_hooks(agent, pinned, _PINNED), agent_hooks(agent, pinned))
            for entry in _entries(agent, _PINNED):
                self.assertIn(f" && {pinned} ", entry["command"])
                self.assertNotIn("commandWindows", entry)


@unittest.skipIf(is_windows(), "Windows에서는 commandWindows를 쓴다")
class CodexCommandRunTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.repo = self.root / "repo with space"
        (self.repo / "src/deep").mkdir(parents=True)
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        self.called = self.root / "called"
        self.write("bin/uvx", '#!/bin/sh\nprintf \'%s\\n\' "$PWD" "$@" > "$CALLED"\n').chmod(0o755)
        commands = hook_commands(_PINNED)
        assert commands is not None
        self.command = commands.codex_stop

    def run_hook(self, settings: str | bytes | None, shell: str = "sh", folder: str = ".", **more: str) -> tuple[int, list[str] | None]:
        """Run the hook command with a uvx that only records its arguments; None when it was not called."""
        self.called.unlink(missing_ok=True)
        (self.repo / "projinit.toml").unlink(missing_ok=True)
        if settings is not None:
            (self.repo / "projinit.toml").write_bytes(settings.encode("utf-8") if isinstance(settings, str) else settings)
        env = {**os.environ, "PATH": f"{self.root / 'bin'}{os.pathsep}{os.environ['PATH']}", "CALLED": str(self.called), "v": "9.9.9", **more}
        done = subprocess.run([shell, "-c", self.command], cwd=self.repo / folder, env=env, capture_output=True)
        return done.returncode, self.called.read_text(encoding="utf-8").splitlines() if self.called.exists() else None

    def expected(self, version: str) -> tuple[int, list[str]]:
        args = ["--from", f"{_SOURCE}@v{version}", "projinit", "check", "--hook", "stop", "--agent", "codex"]
        return 0, [str(self.repo), *args]

    def test_runs_the_version_of_the_settings(self) -> None:
        cases = {
            "plain": '[projinit]\nversion = "1.2.0"\n',
            "many digits": '[projinit]\nversion = "10.20.30"\n',
            "single quotes": "[projinit]\nversion = '1.2.0'\n",
            "comment after": '[projinit] # 설정\nversion="1.2.0"   # 옛 버전 "1.0.0"\n',
            "crlf": '[projinit]\r\nversion = "1.2.0"\r\n',
            "no last newline": '[projinit]\nversion = "1.2.0"',
            "other tables": '[a]\nversion = "3.0.0"\n[projinit]\n# version = "4.0.0"\nmin_version = "5.0.0"\nversion = "1.2.0"\n\n[projinit.x]\nversion = "6.0.0"\n',
        }
        for name, settings in cases.items():
            with self.subTest(name):
                self.assertEqual(self.run_hook(settings), self.expected("10.20.30" if name == "many digits" else "1.2.0"))

    def test_runs_from_a_subfolder_and_in_other_shells(self) -> None:
        for shell in ("sh", "bash", "zsh", "dash"):
            if shutil.which(shell):
                with self.subTest(shell):
                    self.assertEqual(self.run_hook('[projinit]\nversion = "1.2.0"\n', shell, "src/deep"), self.expected("1.2.0"))
                    # Codex takes exit code 2 as blocking the turn.
                    self.assertEqual(self.run_hook("[projinit]\n", shell), (1, None))

    def test_does_not_run_without_a_readable_version(self) -> None:
        for settings in (
            "",
            "[projinit]\n",
            '[check]\nversion = "1.2.0"\n',
            '[projinit]\nsource = "s"\n[check]\nversion = "1.2.0"\n',
            '[projinit]\nversion = "1.2.0rc1"\n',
            '[projinit]\nversion = "1.2.0.1"\n',
            '[projinit]\nversion = "main"\n',
        ):
            with self.subTest(settings):
                self.assertEqual(self.run_hook(settings), (1, None))

    def test_bytes_the_locale_cannot_read_do_not_carry_text_into_the_command(self) -> None:
        for locale in ("C.UTF-8", "en_US.UTF-8", "ko_KR.eucKR", "C"):
            for name, byte in (("invalid", b"\xff"), ("korean", "가".encode())):
                with self.subTest(locale=locale, byte=name):
                    settings = b'[projinit]\nversion = "1.2.0"' + byte + b"/../../evil/repo@main\n"
                    self.assertEqual(self.run_hook(settings, LC_ALL=locale), self.expected("1.2.0"))

    def test_missing_settings_do_not_block_the_turn(self) -> None:
        self.assertEqual(self.run_hook(None), (1, None))
        # GNU sed ends with 2 when it cannot open the file; Codex takes 2 as blocking the turn.
        self.write("bin/sed", "#!/bin/sh\nexit 2\n").chmod(0o755)
        self.assertEqual(self.run_hook(None), (1, None))

    def test_a_command_in_the_version_never_runs(self) -> None:
        mark = self.root / "mark"
        for value in (f"$(touch {mark})", f"`touch {mark}`", f"1.2.0$(touch {mark})", f"1.2.0; touch {mark}", f'1.2.0" && touch {mark} && echo "'):
            with self.subTest(value):
                _, called = self.run_hook(f"[projinit]\nversion = '{value}'\n")
                self.assertFalse(mark.exists())
                self.assertIn(called, (None, self.expected("1.2.0")[1]))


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

    def test_codex_hooks_left_from_an_older_version_are_reported(self) -> None:
        commands, pinned = hook_commands(_PINNED), projinit_command(_PINNED)
        assert commands is not None and pinned is not None
        project = load_project(self.root)
        old = {spec.event: agent_hook_command("codex", spec, pinned) for spec in HOOK_SPECS}
        self.write_codex_hooks(old["stop"], old["session_start"], old["post_edit"])
        self.assertEqual(len(check_codex_hooks(project, commands)), 3)
        self.write(CODEX_HOOKS, json.dumps({"hooks": agent_hooks("codex", pinned, _PINNED)}))
        self.assertEqual(check_codex_hooks(project, commands), [])

    def test_both_agents_hooks_come_from_one_list(self) -> None:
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

    def test_accepts_an_absolute_path_to_the_same_hooks(self) -> None:
        self.git("config", "core.hooksPath", str(self.root / HOOKS_PATH))
        self.assertEqual(check_hooks_path(self.root), [])
        with tempfile.TemporaryDirectory() as folder:
            linked = Path(folder) / "linked"
            self.git("add", "-A")
            self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "x")
            self.git("worktree", "add", "-q", "-b", "linked", str(linked))
            self.assertEqual(check_hooks_path(linked), [])

    def test_reports_hooks_path_problems(self) -> None:
        self.git("config", "--unset", "core.hooksPath")
        self.assertTrue(any(message.startswith("git core.hooksPath가") for message in self.messages()))
        for wrong in ("other", str(self.root / "other"), str(self.root.parent / HOOKS_PATH)):
            self.git("config", "core.hooksPath", wrong)
            self.assertTrue(any(message.startswith("git core.hooksPath가") for message in self.messages()), wrong)
        subprocess.run(["rm", "-rf", str(self.root / ".git")], check=True)
        self.assertIn("git 저장소가 아님", self.messages())
