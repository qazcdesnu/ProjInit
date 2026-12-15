"""Tests for running every check at once and the Stop hook response.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import json
import unittest

from tests.support import RepoTestCase
from projinit.config import load_project

from projinit.run_checks import CHECKS, CheckResult, autonomous_run_reminder, run_all, stop_hook_response, summarize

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


if __name__ == "__main__":
    unittest.main()
