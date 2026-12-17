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
    HookResponse,
    autonomous_run_reminder,
    post_edit_response,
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

    def test_summary_has_a_fix_hint_per_check_and_a_delegation_line(self) -> None:
        summary = summarize([_PASS, _FAIL, CheckResult("uv run pytest", 1, "boom\n")])
        self.assertIn("고치는 법: 줄마다 적힌 대로 문서 링크나 @doc 포인터를 고친다.", summary)
        self.assertIn("[uv run pytest] 실패 (종료 코드 1)\nboom\n고치는 법: 출력을 보고 코드나 테스트를 고친다.", summary)
        self.assertTrue(summary.endswith('Claude에게 "검사 실패를 고쳐 줘"라고 맡길 수 있다.'))
        self.assertEqual(summarize([_PASS]), "")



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


class PostEditTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/index.md", "# 문서 인덱스\n\n- [가](a.md)\n")
        self.write("knowledge/a.md", "# 가\n\n[인덱스](index.md)\n")
        for name, text in (("prospective/Roadmap.md", "# 로드맵\n"), ("prospective/Issue.md", "# 이슈\n"), ("episodic/Ongoing.md", "# 진행 중\n\n없음\n"), ("episodic/Done.md", "# 완료\n")):
            self.write(f"knowledge/{name}", text)

    def respond(self, path: str):
        return post_edit_response(load_project(self.root), {"tool_input": {"file_path": str(self.root / path)}})

    def test_ignores_code_and_outside_files(self) -> None:
        self.assertEqual(self.respond("src/a.py").exit_code, 0)
        self.assertEqual(post_edit_response(load_project(self.root), {"tool_input": {"file_path": "/tmp/x.md"}}).exit_code, 0)
        self.assertEqual(post_edit_response(load_project(self.root), {}).exit_code, 0)

    def test_reports_a_broken_link_after_a_document_edit(self) -> None:
        self.write("knowledge/a.md", "# 가\n\n[인덱스](index.md), [없음](missing.md)\n")
        response = self.respond("knowledge/a.md")
        self.assertEqual(response.exit_code, 2)
        self.assertIn("편집 중이면 계속해도 된다", response.stderr)
        self.assertIn("[check_docs] 실패", response.stderr)
        self.assertIn("missing.md", response.stderr)

    def test_codex_patch_paths_are_checked_with_json_on_success(self) -> None:
        patch = "*** Begin Patch\n*** Update File: knowledge/a.md\n@@\n-x\n+y\n*** End Patch\n"
        payload = {"cwd": str(self.root), "tool_name": "apply_patch", "tool_input": {"command": patch}}
        self.write("knowledge/a.md", "# 가\n\n[인덱스](index.md), [없음](missing.md)\n")
        response = post_edit_response(load_project(self.root), payload, "codex")
        self.assertEqual(response.exit_code, 2)
        self.assertIn("missing.md", response.stderr)
        code_patch = {"cwd": str(self.root), "tool_input": {"command": "*** Begin Patch\n*** Add File: src/b.py\n+x\n*** End Patch\n"}}
        self.assertEqual(post_edit_response(load_project(self.root), code_patch, "codex"), HookResponse(0, stdout="{}"))

