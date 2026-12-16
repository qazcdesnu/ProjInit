"""Tests for running every check at once and the Stop hook response.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import json
import os
import subprocess
import unittest
from unittest import mock

from tests.support import RepoTestCase
from projinit.config import load_project

from projinit.run_checks import (
    CHECKS,
    CheckResult,
    autonomous_run_reminder,
    run_all,
    run_staged,
    staged_snapshot,
    stop_hook_response,
    summarize,
)

_PASS = CheckResult("check_docs", 0, "check_docs: 통과\n")
_FAIL = CheckResult("check_pointers", 1, "".join(f"line {n}\n" for n in range(100)))


class RunChecksTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_runs_every_checker_and_the_tests(self) -> None:
        self.assertEqual(
            [name for name, _ in CHECKS],
            ["check_docs", "check_pointers", "check_tasks", "check_hooks", "check_commits", "check_template", "check_materials"],
        )

    def test_passing_checks_let_claude_stop(self) -> None:
        response = stop_hook_response([_PASS], stop_hook_active=False)
        self.assertEqual((response.exit_code, response.stdout, response.stderr), (0, "", ""))

    def test_codex_gets_json_when_it_may_stop(self) -> None:
        response = stop_hook_response([_PASS], stop_hook_active=False, agent="codex")
        self.assertEqual((response.exit_code, json.loads(response.stdout)), (0, {}))
        blocked = stop_hook_response([_FAIL], stop_hook_active=False, agent="codex")
        self.assertEqual(blocked, stop_hook_response([_FAIL], stop_hook_active=False))
        allowed = stop_hook_response([_FAIL], stop_hook_active=True, agent="codex")
        self.assertEqual(allowed, stop_hook_response([_FAIL], stop_hook_active=True))

    def test_first_failure_blocks_with_summary(self) -> None:
        response = stop_hook_response([_PASS, _FAIL], stop_hook_active=False)
        self.assertEqual(response.exit_code, 2)
        self.assertIn("[check_pointers] 실패", response.stderr)
        self.assertIn("사용자에게 보고", response.stderr)
        self.assertNotIn("check_docs", response.stderr)

    def test_repeated_stop_is_allowed_with_a_warning(self) -> None:
        response = stop_hook_response([_FAIL], stop_hook_active=True)
        self.assertEqual(response.exit_code, 0)
        self.assertIn("check_pointers", json.loads(response.stdout)["systemMessage"])

    def test_summary_keeps_only_the_tail(self) -> None:
        summary = summarize([_FAIL])
        self.assertIn("line 99", summary)
        self.assertNotIn("line 59\n", summary)
        self.assertIn("line 60", summary)



class AutonomousRunTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("projinit.toml", "")
        self.write(
            "knowledge/prospective/Roadmap.md",
            "# 로드맵\n\n## M0 기반\n\n- [x] M0-T1 첫\n- [~] M0-T2 둘\n\n## M1 다음\n\n- [ ] M1-T1 셋\n",
        )

    def _log(self, span: str, state: str = "진행") -> None:
        self.write(
            "knowledge/episodic/AutonomousRunLog.md",
            f"# 자율 실행 기록\n\n## 지금 실행\n\n- 범위: {span}\n- 시작일: 2026-12-10\n- 상태: {state}\n",
        )

    def test_no_log_or_no_run_lets_the_agent_stop(self) -> None:
        self.assertIsNone(autonomous_run_reminder(load_project(self.root)))
        self.write("knowledge/episodic/AutonomousRunLog.md", "# 자율 실행 기록\n\n## 지금 실행\n\n없음\n")
        self.assertIsNone(autonomous_run_reminder(load_project(self.root)))

    def test_tasks_left_in_the_range(self) -> None:
        self._log("M0-T1 ~ M1")
        reminder = autonomous_run_reminder(load_project(self.root))
        self.assertIn("M0-T2, M1-T1", reminder)

    def test_stopped_run_lets_the_agent_stop(self) -> None:
        self._log("M0-T1 ~ M1", "멈춤")
        self.assertIsNone(autonomous_run_reminder(load_project(self.root)))

    def test_finished_range_asks_to_wrap_up(self) -> None:
        self._log("M0-T1 ~ M0-T1")
        self.assertIn("모두 마쳤습니다", autonomous_run_reminder(load_project(self.root)))
        self.assertNotIn("검토 대기", autonomous_run_reminder(load_project(self.root)))
        self.write("projinit.toml", '[workflow]\nquestions = "batch"\n')
        self.assertIn("검토 대기", autonomous_run_reminder(load_project(self.root)))

    def test_unresolved_range_is_ignored(self) -> None:
        self._log("M0-T2 ~ M0-T1")
        self.assertIsNone(autonomous_run_reminder(load_project(self.root)))

    def test_reminder_blocks_once_after_checks_pass(self) -> None:
        blocked = stop_hook_response([_PASS], stop_hook_active=False, reminder="이어 가세요")
        self.assertEqual((blocked.exit_code, blocked.stderr), (2, "이어 가세요"))
        allowed = stop_hook_response([_PASS], stop_hook_active=True, reminder="이어 가세요")
        self.assertEqual(allowed.exit_code, 0)
        failed = stop_hook_response([_FAIL], stop_hook_active=False, reminder="이어 가세요")
        self.assertIn("검증 검사가 실패했습니다", failed.stderr)


class ProjectCommandsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_runs_the_configured_commands_after_the_checkers(self) -> None:
        self.write("projinit.toml", '[check]\ncommands = ["echo hi", "exit 3"]\n')
        results = run_all(load_project(self.root))
        self.assertEqual([result.name for result in results][len(CHECKS) :], ["echo hi", "exit 3"])
        self.assertEqual((results[-2].returncode, results[-2].output), (0, "hi\n"))
        self.assertEqual(results[-1].returncode, 3)


class StagedSnapshotTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def setUp(self) -> None:
        super().setUp()
        # A git hook running these tests passes its own index; keep it away from the test repository.
        clean = {key: value for key, value in os.environ.items() if key not in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")}
        patcher = mock.patch.dict(os.environ, clean, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.write("a.txt", "one\n")
        self.write("gone.txt", "x\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "first")

    def test_snapshot_holds_the_staged_content_only(self) -> None:
        self.write("a.txt", "staged\n")
        self.write("new.txt", "staged new\n")
        self.git("add", "a.txt", "new.txt")
        self.git("rm", "-q", "gone.txt")
        self.write("a.txt", "unstaged\n")
        self.write("draft.txt", "a worker is still writing\n")
        with staged_snapshot(self.root) as snapshot:
            self.assertIsNotNone(snapshot)
            self.assertEqual((snapshot / "a.txt").read_text(encoding="utf-8"), "staged\n")
            self.assertTrue((snapshot / "new.txt").is_file())
            self.assertFalse((snapshot / "gone.txt").exists())
            self.assertFalse((snapshot / "draft.txt").exists())
            listed = subprocess.run(["git", "-C", str(snapshot), "status", "--porcelain"], capture_output=True, text=True)
            self.assertEqual(listed.stdout, "M  a.txt\nD  gone.txt\nA  new.txt\n")
        self.assertFalse(snapshot.exists())
        worktrees = subprocess.run(["git", "-C", str(self.root), "worktree", "list"], capture_output=True, text=True)
        self.assertEqual(len(worktrees.stdout.splitlines()), 1)
        self.assertEqual((self.root / "a.txt").read_text(encoding="utf-8"), "unstaged\n")

    def test_no_snapshot_without_a_commit(self) -> None:
        fresh = self.root / "fresh"
        fresh.mkdir()
        subprocess.run(["git", "init", "-q", str(fresh)], check=True)
        with staged_snapshot(fresh) as snapshot:
            self.assertIsNone(snapshot)

    def test_staged_run_skips_the_project_commands(self) -> None:
        self.write("projinit.toml", '[check]\ncommands = ["exit 3"]\n')
        self.git("add", "projinit.toml")
        results = run_staged(load_project(self.root))
        self.assertEqual([result.name for result in results], [name for name, _ in CHECKS])
        self.assertNotIn("projinit-staged-", "".join(result.output for result in results))


if __name__ == "__main__":
    unittest.main()
