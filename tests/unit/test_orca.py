"""Tests of the Orca files and the adapter (orca.py).

@doc: knowledge/semantic/design/Orca.md#6-테스트
"""

import subprocess
import unittest
from unittest import mock

from projinit.orca import OrcaStatus, orca_executable, orca_status, orca_yaml, worktree_include


class OrcaFilesTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Orca.md#6-테스트"""

    def test_orca_yaml_holds_the_three_keys(self) -> None:
        lines = [line for line in orca_yaml("uv run projinit").splitlines() if not line.startswith("#")]
        self.assertEqual(
            lines,
            [
                "scripts:",
                "  setup: |",
                "    uv run projinit worktree setup",
                "  archive: |",
                "    uv run projinit worktree archive || true",
                "setupAgentStartupPolicy: wait-for-setup",
            ],
        )

    def test_worktree_include_copies_nothing(self) -> None:
        self.assertTrue(worktree_include().endswith("\n"))
        self.assertEqual([line for line in worktree_include().splitlines() if not line.startswith("#")], [])


class OrcaStatusTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Orca.md#6-테스트"""

    def status(self, **run: object) -> OrcaStatus:
        with mock.patch("projinit.orca.shutil.which", return_value="/bin/orca"), mock.patch("projinit.orca.subprocess.run", **run):
            return orca_status()

    def test_missing_cli_is_not_an_error(self) -> None:
        with mock.patch("projinit.orca.shutil.which", return_value=None):
            self.assertEqual(orca_status(), OrcaStatus(False))

    def test_version_is_read(self) -> None:
        done = subprocess.CompletedProcess([], 0, "1.4.312\n", "")
        self.assertEqual(self.status(return_value=done), OrcaStatus(True, "1.4.312"))

    def test_unreadable_version_leaves_it_empty(self) -> None:
        for run in (
            {"return_value": subprocess.CompletedProcess([], 1, "1.4.312\n", "")},
            {"return_value": subprocess.CompletedProcess([], 0, "usage: orca\n", "")},
            {"side_effect": subprocess.TimeoutExpired("orca", 10)},
            {"side_effect": OSError()},
        ):
            with self.subTest(run=run):
                self.assertEqual(self.status(**run), OrcaStatus(True))

    def test_linux_uses_another_name(self) -> None:
        self.assertEqual(orca_executable("linux"), "orca-ide")
        self.assertEqual(orca_executable("darwin"), "orca")


if __name__ == "__main__":
    unittest.main()
