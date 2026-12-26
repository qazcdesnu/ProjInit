"""Tests for the projinit command.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from projinit import cli, lang
from tests.support import RepoTestCase


class CliTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_subcommands_hand_arguments_to_their_module(self) -> None:
        for name in ("check", "commits", "pr-order", "init", "upgrade"):
            with mock.patch.dict(cli._SUBCOMMANDS, {name: mock.Mock(return_value=7)}):
                self.assertEqual(cli.main([name, "--root", "x", "y"]), 7, name)
                cli._SUBCOMMANDS[name].assert_called_once_with(["--root", "x", "y"])

    def test_commit_msg_hands_the_file_as_message_file(self) -> None:
        with mock.patch("projinit.check_commits.main", return_value=0) as checked:
            self.assertEqual(cli.main(["commit-msg", "MSG", "--root", "x"]), 0)
        checked.assert_called_once_with(["--message-file", "MSG", "--root", "x"])

    def test_unknown_subcommand_is_rejected(self) -> None:
        error = io.StringIO()
        with redirect_stderr(error):
            self.assertEqual(cli.main(["nope"]), 2)
        self.assertIn("모르는 명령: nope", error.getvalue())
        self.assertIn("  status ", error.getvalue())

    def test_no_argument_and_help_print_the_usage_in_three_groups(self) -> None:
        for arguments in ([], ["--help"], ["-h"]):
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(cli.main(arguments), 0)
            text = output.getvalue()
            self.assertLess(text.index("사람이 쓰는 명령"), text.index("에이전트가 쓰는 명령"))
            self.assertLess(text.index("에이전트가 쓰는 명령"), text.index("hook과 CI가 부르는 명령"))
            self.assertIn("projinit help", text)

    def test_help_of_a_subcommand_goes_to_the_subcommand(self) -> None:
        with mock.patch.dict(cli._SUBCOMMANDS, {"team": mock.Mock(return_value=0)}):
            self.assertEqual(cli.main(["team", "--help"]), 0)
            cli._SUBCOMMANDS["team"].assert_called_once_with(["--help"])


class ProjectLanguageTest(RepoTestCase):
    """The command reads the language of the project before it hands over to the subcommand.

    @doc: knowledge/semantic/design/Language.md#98-메시지-표
    """

    def _language_seen(self, *arguments: str) -> str:
        seen: list[str] = []
        with mock.patch.dict(cli._SUBCOMMANDS, {"tasks": lambda args: seen.append(lang.current()) or 0}):
            self.assertEqual(cli.main(["tasks", *arguments]), 0)
        lang.use(None)
        return seen[0]

    def test_both_forms_of_root_give_the_project_language(self) -> None:
        self.write("projinit.toml", '[projinit]\nlanguage = "en"\n')
        self.assertEqual(self._language_seen("--root", str(self.root)), "en")
        self.assertEqual(self._language_seen(f"--root={self.root}"), "en")
        self.assertEqual(self._language_seen("--json", f"--root={self.root}"), "en")

    def test_no_root_or_a_root_without_settings_keeps_the_language(self) -> None:
        self.assertEqual(self._language_seen(f"--root={self.root}"), "ko")
        self.assertEqual(self._language_seen("--root"), "ko")


if __name__ == "__main__":
    unittest.main()
