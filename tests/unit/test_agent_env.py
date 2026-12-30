"""Tests for telling the running agent and warning when the settings leave it out.

@doc: knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78
"""

import io
import json
import subprocess
import unittest
import unittest.mock
from contextlib import redirect_stderr, redirect_stdout

from projinit import cli
from projinit.agent_env import current_agent, unlisted_agent, unlisted_agent_note
from projinit.config import Config, load_config
from projinit.init import init_project
from tests.support import RepoTestCase

_GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]


class CurrentAgentTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78"""

    def test_each_variable_names_its_agent(self) -> None:
        self.assertEqual(current_agent({"CLAUDECODE": "1"}), "claude")
        self.assertEqual(current_agent({"CODEX_THREAD_ID": "t"}), "codex")
        self.assertEqual(current_agent({"ANTIGRAVITY_AGENT": "1"}), "antigravity")
        self.assertEqual(current_agent({"ANTIGRAVITY_CONVERSATION_ID": "c"}), "antigravity")
        self.assertIsNone(current_agent({}))
        self.assertIsNone(current_agent({"CLAUDECODE": ""}))
        # An agent started from Claude Code's terminal inherits its variable; the other agent wins.
        self.assertEqual(current_agent({"CLAUDECODE": "1", "CODEX_THREAD_ID": "t"}), "codex")

    def test_warns_only_when_the_agent_is_not_listed(self) -> None:
        config = Config(agents=("claude",), command="projinit")
        self.assertIsNone(unlisted_agent(config, {"CLAUDECODE": "1"}))
        self.assertIsNone(unlisted_agent(config, {}))
        self.assertEqual(unlisted_agent(config, {"CODEX_THREAD_ID": "t"}), "codex")
        note = unlisted_agent_note(config, {"ANTIGRAVITY_AGENT": "1"})
        self.assertIn("Antigravity", note)
        self.assertIn("projinit init --refresh-common --agent claude --agent antigravity", note)
        self.assertIsNone(unlisted_agent_note(Config(agents=("claude", "codex"), command="projinit"), {"CODEX_THREAD_ID": "t"}))


class CommandWarningTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78"""

    def setUp(self) -> None:
        super().setUp()
        with redirect_stdout(io.StringIO()):
            init_project(self.root, None, ("claude",), "ko")
        subprocess.run([*_GIT, "-C", str(self.root), "add", "-A"], check=True, capture_output=True)
        subprocess.run([*_GIT, "-c", "core.hooksPath=/dev/null", "-C", str(self.root), "commit", "-qm", "M0-T1: 초기화"], check=True, capture_output=True)

    def run_cli(self, env: dict[str, str], *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with unittest.mock.patch.dict("os.environ", env), redirect_stdout(out), redirect_stderr(err):
            try:
                code = cli.main(list(args))
            except SystemExit as error:
                code = int(error.code or 0)
        return code, out.getvalue(), err.getvalue()

    def test_commands_warn_once_and_keep_their_exit_code(self) -> None:
        root = str(self.root)
        cases = (
            ("check", "--root", root),
            ("check", "--hook", "pre-commit", "--root", root),
            ("task", "show", "--root", root),
            ("issue", "add", "에이전트 경고 시험", "--root", root),
            ("event", "add", "사용자 요청", "시험", "--task", "M0-T1", "--root", root),
        )
        for args in cases:
            with self.subTest(args=args[:2]):
                quiet = self.run_cli({}, *args)
                code, out, err = self.run_cli({"CODEX_THREAD_ID": "t"}, *args)
                # Adding an issue twice is fine; the rest must keep their exit code.
                self.assertEqual(code, quiet[0])
                self.assertEqual(err.count("에이전트 목록:"), 1, err)
                self.assertIn("--agent claude --agent codex", err)
                self.assertNotIn("에이전트 목록:", quiet[2])
        code, _, err = self.run_cli({"CLAUDECODE": "1"}, "check", "--root", root)
        self.assertNotIn("에이전트 목록:", err)

    def test_commit_msg_warns(self) -> None:
        message = self.root / "msg.txt"
        message.write_text("M0-T1: 고침\n", encoding="utf-8")
        with unittest.mock.patch("projinit.cli._project_root", return_value=self.root):
            quiet = self.run_cli({}, "commit-msg", str(message))
            code, _, err = self.run_cli({"ANTIGRAVITY_AGENT": "1"}, "commit-msg", str(message))
        self.assertEqual(code, quiet[0])
        self.assertEqual(err.count("에이전트 목록:"), 1)

    def test_agent_hooks_do_not_warn(self) -> None:
        with unittest.mock.patch("sys.stdin", io.StringIO("{}")):
            _, _, err = self.run_cli({"CODEX_THREAD_ID": "t"}, "check", "--hook", "post-edit", "--root", str(self.root))
        self.assertNotIn("에이전트 목록:", err)

    def test_status_shows_the_current_agent(self) -> None:
        _, out, _ = self.run_cli({"CODEX_THREAD_ID": "t"}, "status", "--offline", "--json", "--root", str(self.root))
        self.assertEqual(json.loads(out)["current_agent"], {"name": "codex", "listed": False})
        _, out, _ = self.run_cli({"CODEX_THREAD_ID": "t"}, "status", "--offline", "--root", str(self.root))
        self.assertIn("에이전트 목록:", out)
        _, out, _ = self.run_cli({"CLAUDECODE": "1"}, "status", "--offline", "--json", "--root", str(self.root))
        self.assertEqual(json.loads(out)["current_agent"], {"name": "claude", "listed": True})
        _, out, _ = self.run_cli({}, "status", "--offline", "--json", "--root", str(self.root))
        self.assertEqual(json.loads(out)["current_agent"], {"name": None, "listed": None})
        self.assertEqual(load_config(self.root).agents, ("claude",))


if __name__ == "__main__":
    unittest.main()
