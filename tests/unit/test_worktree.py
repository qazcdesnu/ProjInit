"""Tests of the worktree command (worktree.py), run in a real linked git worktree.

@doc: knowledge/semantic/design/Orca.md#6-테스트
"""

import io
import json
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from projinit.check_hooks import CLAUDE_SETTINGS, CODEX_HOOKS, COMMIT_MSG_HOOK, PRE_COMMIT_HOOK, agent_hooks
from projinit.config import load_project
from projinit.fragments import Fragment, write_fragment
from projinit.lang import ko
from projinit.orca import OrcaStatus
from projinit.worktree import check_command, main
from tests.support import RepoTestCase

IN_PROGRESS, FINISHED = ko.WORDS.running, ko.WORDS.done

_ROADMAP = "# 로드맵\n\n## M2 결제\n\n- [x] M2-T1 앞 일\n- [~] M2-T2 다른 일\n- [ ] M2-T3 오류 처리\n"
_ONGOING = "# 진행 중\n\n## M2-T2 다른 일\n\n- 시작일: 2026-12-18\n\n### 계획\n- 한다.\n"


class _WorktreeCase(RepoTestCase):
    command = "git"

    def setUp(self) -> None:
        super().setUp()
        self.main, self.linked = self.root / "main", self.root / "linked"
        self.main.mkdir()
        self.git("init", "-q")
        self.settings()
        self.write(f"main/{CLAUDE_SETTINGS}", json.dumps({"hooks": agent_hooks("claude", self.command)}))
        self.write(f"main/{PRE_COMMIT_HOOK}", f"#!/bin/sh\nexec {self.command} check --hook pre-commit\n").chmod(0o755)
        self.write(f"main/{COMMIT_MSG_HOOK}", f'#!/bin/sh\nexec {self.command} commit-msg "$1"\n').chmod(0o755)
        self.write("main/knowledge/prospective/Roadmap.md", _ROADMAP)
        self.write("main/knowledge/episodic/Ongoing.md", _ONGOING)
        self.git("add", ".")
        # Windows has no executable bit, so the hooks get it in the index.
        self.git("update-index", "--chmod=+x", PRE_COMMIT_HOOK, COMMIT_MSG_HOOK)
        self.git("commit", "-qm", "x")
        self.git("config", "core.hooksPath", ".githooks")
        self.git("worktree", "add", "-q", "-b", "m2-t3-errors", str(self.linked))
        patcher = mock.patch("projinit.worktree.orca_status", return_value=OrcaStatus(False))
        self.orca_status = patcher.start()
        self.addCleanup(patcher.stop)

    def settings(self, folder: str = "main", command: str = "git", agents: str = '"claude"', orca: str = "true") -> None:
        self.write(
            f"{folder}/projinit.toml",
            f'[projinit]\ncommand = "{command}"\nagents = [{agents}]\n[integrations.orca]\nenabled = {orca}\n',
        )

    def git(self, *args: str) -> None:
        identity = ("-c", "user.name=t", "-c", "user.email=t@example.com")
        subprocess.run(["git", "-C", str(self.main), *identity, *args], check=True, capture_output=True)

    def run_main(self, action: str, root: Path | None = None) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main([action, "--root", str(root or self.linked)])
        return code, output.getvalue()


class WorktreeSetupTest(_WorktreeCase):
    """@doc: knowledge/semantic/design/Orca.md#6-테스트"""

    def test_good_worktree_passes_without_warnings(self) -> None:
        code, output = self.run_main("setup")
        self.assertEqual(code, 0, output)
        self.assertNotIn("경고", output)

    def test_wrong_hooks_path_fails(self) -> None:
        self.git("config", "core.hooksPath", "other")
        code, output = self.run_main("setup")
        self.assertEqual(code, 1)
        self.assertIn("core.hooksPath", output)

    def test_missing_agent_hook_file_fails_for_each_enabled_agent(self) -> None:
        self.settings("linked", agents='"claude", "codex"')
        code, output = self.run_main("setup")
        self.assertEqual(code, 1)
        self.assertIn(CODEX_HOOKS, output)
        self.settings("linked")
        (self.linked / CLAUDE_SETTINGS).unlink()
        code, output = self.run_main("setup")
        self.assertEqual(code, 1)
        self.assertIn(CLAUDE_SETTINGS, output)

    def test_unknown_program_fails(self) -> None:
        self.settings("linked", command="no-such-program-projinit run")
        code, output = self.run_main("setup")
        self.assertEqual(code, 1)
        self.assertIn("프로그램을 찾을 수 없음: no-such-program-projinit", output)

    def test_without_sh_the_program_is_looked_up_on_path(self) -> None:
        with mock.patch("projinit.worktree.find_sh", return_value=None), mock.patch("projinit.worktree.subprocess.run") as run:
            self.assertEqual(check_command(load_project(self.linked)), [])
            self.settings("linked", command="no-such-program-projinit run")
            (problem,) = check_command(load_project(self.linked))
        self.assertIn("프로그램을 찾을 수 없음: no-such-program-projinit", problem.message)
        run.assert_not_called()

    def test_program_path_is_relative_to_the_worktree(self) -> None:
        self.settings("linked", command="./run.sh")
        self.assertIn("프로그램을 찾을 수 없음: ./run.sh", self.run_main("setup")[1])
        self.write("linked/run.sh", "#!/bin/sh\n").chmod(0o755)
        self.assertNotIn("프로그램을 찾을 수 없음", self.run_main("setup")[1])

    def test_branch_without_a_work_id_only_warns(self) -> None:
        for args in (("branch", "-m", "m2-t3-errors", "scratch"), ("-C", str(self.linked), "checkout", "-q", "--detach")):
            self.git(*args)
            code, output = self.run_main("setup")
            self.assertEqual(code, 0, output)
            self.assertIn("경고: ", output)

    def test_broken_settings_fail(self) -> None:
        self.write("linked/projinit.toml", "[projinit\n")
        self.assertEqual(self.run_main("setup")[0], 1)

    def test_orca_is_shown_only_when_enabled_and_never_decides(self) -> None:
        self.assertIn("Orca: 명령이 없음", self.run_main("setup")[1])
        self.orca_status.return_value = OrcaStatus(True, "1.4.312")
        self.assertIn("Orca: 1.4.312", self.run_main("setup")[1])
        self.settings("linked", orca="false")
        code, output = self.run_main("setup")
        self.assertEqual(code, 0)
        self.assertNotIn("Orca", output)


class WorktreeArchiveTest(_WorktreeCase):
    """@doc: knowledge/semantic/design/Orca.md#6-테스트"""

    def fragment(self, work_id: str, state: str) -> None:
        block = (f"## {work_id} 일", "", "- 시작일: 2026-12-18")
        write_fragment(load_project(self.linked), Fragment(work_id, state, block))

    def test_unfinished_fragments_are_named(self) -> None:
        self.fragment("M2-T3", IN_PROGRESS)
        self.fragment("M2-T1", FINISHED)
        self.write("linked/knowledge/episodic/tasks/M2-T9.md", "깨진 조각\n")
        code, output = self.run_main("archive")
        self.assertEqual(code, 0)
        self.assertIn("2건", output)
        self.assertIn("- M2-T3 일", output)
        self.assertIn("M2-T9.md", output)

    def test_ongoing_records_count_only_without_fragments(self) -> None:
        self.assertIn("끝내지 않은 작업 기록 없음", self.run_main("archive")[1])
        self.settings("linked", orca="false")
        self.assertIn("- M2-T2 다른 일", self.run_main("archive")[1])

    def test_never_fails(self) -> None:
        self.write("linked/projinit.toml", "[projinit\n")
        self.assertEqual(self.run_main("archive")[0], 0)
        self.settings("linked", orca="false")
        (self.linked / "knowledge/episodic/Ongoing.md").write_bytes(b"\xff\xfe\xff")
        self.assertEqual(self.run_main("archive")[0], 0)


if __name__ == "__main__":
    unittest.main()
