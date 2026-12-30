"""Tests for running every check at once and the Stop hook response.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
@doc: knowledge/semantic/design/LongRun.md#8-반복-상한-m17-t3
"""

import contextlib
import io
import json
import os
import re
import subprocess
import unittest
from unittest import mock

from tests.support import RepoTestCase
from projinit import run_checks
from projinit.config import load_project

from projinit.run_checks import (
    CHECKS,
    CheckResult,
    HookResponse,
    autonomous_run_reminder,
    count_stop,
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
            ["check_docs", "check_pointers", "check_tasks", "check_hooks", "check_commits", "check_template", "check_materials", "check_rules"],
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
        self.assertTrue(summary.endswith('에이전트에게 "검사 실패를 고쳐 줘"라고 맡길 수 있다.'))
        self.assertEqual(summarize([_PASS]), "")

    def test_summary_points_to_the_checks_topic_once_with_the_command_of_the_project(self) -> None:
        summary = summarize([_FAIL, CheckResult("uv run pytest", 1, "boom\n")], "uv run projinit")
        self.assertEqual(summary.count("help checks"), 1)
        self.assertIn("`uv run projinit help checks`", summary)
        self.assertIn("`projinit help checks`", summarize([_FAIL]))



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


def _drop_git_environment(case: unittest.TestCase) -> None:
    """Keep the index and folder that a git hook running these tests passes away from the test repository."""
    clean = {key: value for key, value in os.environ.items() if key not in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")}
    patcher = mock.patch.dict(os.environ, clean, clear=True)
    patcher.start()
    case.addCleanup(patcher.stop)


class StopLimitTest(RepoTestCase):
    """@doc: knowledge/semantic/design/LongRun.md#8-반복-상한-m17-t3"""

    def setUp(self) -> None:
        super().setUp()
        _drop_git_environment(self)
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.git("commit", "-q", "--allow-empty", "-m", "first")
        self.write("projinit.toml", "")
        self.roadmap("~", " ")
        self.run_log("진행")
        self.stop_file = self.root / ".git/projinit/stop.json"

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def roadmap(self, first: str, second: str) -> None:
        self.write("knowledge/prospective/Roadmap.md", f"# 로드맵\n\n## M0 기반\n\n- [{first}] M0-T1 첫\n- [{second}] M0-T2 둘\n")

    def run_log(self, state: str) -> None:
        self.write(
            "knowledge/episodic/AutonomousRunLog.md",
            f"# 자율 실행 기록\n\n## 지금 실행\n\n- 범위: M0-T1 ~ M0\n- 시작일: 2026-12-10\n- 상태: {state}\n",
        )

    def stop(self, active: bool = True, session: object = "s1", results=(_PASS,), agent: str = "claude", root=None):
        payload = json.dumps({"session_id": session, "stop_hook_active": active})
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(run_checks, "run_all", return_value=list(results)),
            mock.patch("sys.stdin", io.StringIO(payload)),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = run_checks.main(["--root", str(root or self.root), "--hook", "stop", "--agent", agent])
        return code, out.getvalue(), err.getvalue()

    def codes(self, times: int, **options: object) -> list[int]:
        return [self.stop(**options)[0] for _ in range(times)]

    def test_blocks_up_to_the_limit_then_lets_go_with_advice(self) -> None:
        first = self.stop(active=False)
        self.assertEqual(first[0], 2)
        self.assertIn("M0-T1, M0-T2", first[2])
        self.assertNotIn("다음에는 막지 않습니다", first[2])
        self.assertEqual(self.stop()[0], 2)
        last = self.stop()
        self.assertEqual(last[0], 2)
        self.assertIn("다음에는 막지 않습니다", last[2])
        for agent in ("claude", "codex"):
            code, out, err = self.stop(agent=agent)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("'멈춤'으로 바꾸고", json.loads(out)["systemMessage"])

    def test_limit_comes_from_the_settings(self) -> None:
        self.write("projinit.toml", "[workflow]\nstop_limit = 1\n")
        self.assertEqual(self.codes(2), [2, 0])

    def test_a_new_turn_alone_is_not_progress(self) -> None:
        self.assertEqual(self.codes(4, active=False), [2, 2, 2, 0])

    def test_a_finished_task_or_a_commit_starts_over(self) -> None:
        self.assertEqual(self.codes(4), [2, 2, 2, 0])
        self.roadmap("x", "~")
        self.assertEqual(self.codes(4), [2, 2, 2, 0])
        self.git("commit", "-q", "--allow-empty", "-m", "second")
        self.assertEqual(self.codes(4), [2, 2, 2, 0])

    def test_stopping_and_resuming_the_run_starts_over(self) -> None:
        self.assertEqual(self.codes(4), [2, 2, 2, 0])
        self.run_log("멈춤")
        self.assertEqual(self.stop(), (0, "", ""))
        self.assertEqual(json.loads(self.stop(agent="codex")[1]), {})
        self.run_log("진행")
        self.assertEqual(self.stop()[0], 2)

    def test_sessions_are_counted_apart_and_old_ones_dropped(self) -> None:
        self.assertEqual(self.codes(4), [2, 2, 2, 0])
        self.assertEqual(self.stop(session="s2")[0], 2)
        for number in range(30):
            count_stop(self.root, f"n{number}", ())
        stops = json.loads(self.stop_file.read_text(encoding="utf-8"))
        self.assertEqual(len(stops), 20)
        self.assertIn("n29", stops)

    def test_failed_checks_block_once_and_keep_the_count(self) -> None:
        self.assertEqual(self.codes(2), [2, 2])
        self.assertIn("검증 검사가 실패했습니다", self.stop(active=False, results=(_FAIL,))[2])
        code, out, _ = self.stop(results=(_FAIL,))
        self.assertEqual(code, 0)
        self.assertIn("check_pointers", json.loads(out)["systemMessage"])
        self.assertEqual(self.codes(2), [2, 0])

    def test_wrap_up_is_asked_once_even_in_the_same_turn(self) -> None:
        self.assertEqual(self.stop(active=False)[0], 2)
        self.roadmap("x", "x")
        self.assertIn("모두 마쳤습니다", self.stop()[2])
        self.assertEqual(self.stop(), (0, "", ""))
        self.assertEqual(self.stop(active=False)[0], 2)
        self.assertEqual(self.stop()[0], 0)

    def test_broken_count_files_are_replaced(self) -> None:
        self.stop_file.parent.mkdir(parents=True)
        for text in ("{", "[]", '{"s1": 3}', '{"s1": {"left": ["M0-T1", "M0-T2"], "count": "x"}}'):
            self.stop_file.write_text(text, encoding="utf-8")
            self.assertEqual(self.codes(4), [2, 2, 2, 0], text)
        self.stop_file.write_bytes(b"\xff")
        self.assertEqual(self.codes(4), [2, 2, 2, 0])

    def test_without_a_count_it_blocks_only_once(self) -> None:
        self.assertEqual([self.stop(active=False, session=None)[0], self.stop(session=None)[0]], [2, 0])
        self.write(".git/projinit", "a file where the folder should be\n")
        self.assertEqual([self.stop(active=False)[0], self.stop()[0]], [2, 0])

    def test_outside_git_it_blocks_only_once(self) -> None:
        with mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(self.root.parent)}):
            (self.root / ".git").rename(self.root / "not-git")
            self.assertEqual([self.stop(active=False)[0], self.stop()[0]], [2, 0])

    def test_linked_worktree_keeps_its_own_count(self) -> None:
        self.git("add", "projinit.toml", "knowledge")
        self.git("commit", "-q", "-m", "records")
        linked = self.root / "linked"
        self.git("worktree", "add", "-q", "--detach", str(linked))
        self.assertEqual(self.codes(4, root=linked), [2, 2, 2, 0])
        self.assertTrue((self.root / ".git/worktrees/linked/projinit/stop.json").is_file())
        self.assertFalse(self.stop_file.exists())


class ProjectCommandsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_runs_the_configured_commands_after_the_checkers(self) -> None:
        self.write("projinit.toml", '[check]\ncommands = ["echo hi", "exit 3"]\n')
        results = run_all(load_project(self.root))
        self.assertEqual([result.name for result in results][len(CHECKS) :], ["echo hi", "exit 3"])
        self.assertEqual((results[-2].returncode, results[-2].output), (0, "hi\n"))
        self.assertEqual(results[-1].returncode, 3)

    def test_commands_do_not_inherit_the_hook_repository(self) -> None:
        # A commit hook sets these for its own repository; a test that builds a throwaway repository must not see them.
        hook = self.root / "hook"
        subprocess.run(["git", "init", "-q", str(hook)], check=True)
        command = (
            "git init -q r && git -C r -c user.email=t@example.com -c user.name=t commit -q --allow-empty -m x"
            " && git -C r worktree add -q --detach ../w && git -C w rev-parse --show-toplevel"
        )
        self.write("projinit.toml", f'[check]\ncommands = ["{command}"]\n')
        hook_env = {"GIT_INDEX_FILE": str(hook / ".git/index"), "GIT_DIR": str(hook / ".git"), "GIT_WORK_TREE": str(hook)}
        with mock.patch.dict(os.environ, hook_env):
            results = run_all(load_project(self.root))
            self.assertEqual(os.environ["GIT_INDEX_FILE"], str(hook / ".git/index"))
        self.assertEqual((results[-1].returncode, results[-1].output), (0, f"{(self.root / 'w').as_posix()}\n"))
        self.assertEqual([result.name for result in results][: len(CHECKS)], [name for name, _ in CHECKS])


class CheckTimeTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#92-검사마다-걸린-시간-m27-t3"""

    def setUp(self) -> None:
        super().setUp()
        _drop_git_environment(self)

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def check(self, *args: str) -> tuple[int, list[str]]:
        out = io.StringIO()
        with (
            mock.patch.object(run_checks, "_run_checker", lambda name, *_: CheckResult(name, 0, "", 0.26)),
            contextlib.redirect_stdout(out),
        ):
            code = run_checks.main(["--root", str(self.root), *args])
        return code, out.getvalue().splitlines()

    def test_every_line_has_its_time_and_the_total_comes_last(self) -> None:
        self.write("projinit.toml", '[check]\ncommands = ["sleep 0.2", "exit 3"]\n')
        code, lines = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(lines[: len(CHECKS)], [f"{name}: 통과 (0.3초)" for name, _ in CHECKS])
        slept = re.fullmatch(r"sleep 0\.2: 통과 \((\d+\.\d)초\)", lines[len(CHECKS)])
        self.assertGreaterEqual(float(slept.group(1)), 0.2)
        self.assertRegex(lines[len(CHECKS) + 1], r"^exit 3: 실패 \(\d+\.\d초\)$")
        self.assertRegex(lines[-1], r"^전체 시간: \d+\.\d초$")

    def test_a_staged_check_and_a_short_check_have_times_too(self) -> None:
        self.git("init", "-q")
        self.git("-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "first")
        for option in (["--staged"], ["--hook", "pre-commit"]):
            code, lines = self.check(*option)
            self.assertEqual(code, 0)
            self.assertEqual(lines[1:-1], [f"{name}: 통과 (0.3초)" for name, _ in CHECKS])
            self.assertRegex(lines[-1], r"^전체 시간: \d+\.\d초$")

    def test_the_time_is_english_in_an_english_project(self) -> None:
        self.write("projinit.toml", '[projinit]\nlanguage = "en"\n')
        _, lines = self.check()
        self.assertEqual(lines[0], "check_docs: passed (0.3s)")
        self.assertRegex(lines[-1], r"^Total time: \d+\.\ds$")

    def test_a_real_checker_is_timed_and_the_stop_summary_has_no_times(self) -> None:
        results = run_all(load_project(self.root))
        self.assertTrue(all(result.seconds > 0 for result in results))
        self.assertNotIn("초)", stop_hook_response([CheckResult("make", 1, "boom", 2.0)], False).stderr)


class StagedSnapshotTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def setUp(self) -> None:
        super().setUp()
        _drop_git_environment(self)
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
            listed = subprocess.run(["git", "-C", str(snapshot), "status", "--porcelain"], capture_output=True, encoding="utf-8")
            self.assertEqual(listed.stdout, "M  a.txt\nD  gone.txt\nA  new.txt\n")
        self.assertFalse(snapshot.exists())
        worktrees = subprocess.run(["git", "-C", str(self.root), "worktree", "list"], capture_output=True, encoding="utf-8")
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


class PreCommitStagedTest(RepoTestCase):
    """The pre-commit hook checks the staged content, whether or not a team is working (I76).

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """

    def setUp(self) -> None:
        super().setUp()
        _drop_git_environment(self)
        from projinit.init import init_project

        with contextlib.redirect_stdout(io.StringIO()):
            init_project(self.root, None, language="ko")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.write("projinit.toml", (self.root / "projinit.toml").read_text(encoding="utf-8").replace("commands = []", 'commands = ["exit 3"]'))

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, encoding="utf-8")

    def commit_all(self) -> None:
        self.git("add", "-A")
        # Windows git records files as 100644; a real project marks its hooks executable the same way.
        self.git("update-index", "--chmod=+x", ".githooks/pre-commit", ".githooks/commit-msg")
        self.git("-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "M0-T1(진행 중): 처음")

    def pre_commit(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = run_checks.main(["--root", str(self.root), "--hook", "pre-commit"])
        return code, out.getvalue()

    def test_unstaged_broken_document_does_not_block_a_good_staged_commit(self) -> None:
        self.commit_all()
        self.write("knowledge/semantic/Note.md", "# 메모\n\n[없음](Nope.md)\n")
        self.write("notes.txt", "한 줄.\n")
        self.git("add", "notes.txt")
        code, output = self.pre_commit()
        self.assertEqual(code, 0, output)
        self.assertIn("스테이징한 내용을 검사한다", output)
        self.assertNotIn("exit 3", output)

    def test_a_problem_in_the_staged_content_blocks(self) -> None:
        self.commit_all()
        self.write("knowledge/semantic/Note.md", "# 메모\n\n[없음](Nope.md)\n")
        self.git("add", "knowledge/semantic/Note.md")
        code, output = self.pre_commit()
        self.assertEqual(code, 1, output)
        self.assertIn("check_docs: 실패", output)

    def test_before_the_first_commit_the_working_tree_is_checked_without_the_commands(self) -> None:
        self.write("knowledge/semantic/Note.md", "# 메모\n\n[없음](Nope.md)\n")
        code, output = self.pre_commit()
        self.assertEqual(code, 1, output)
        self.assertIn("스테이징한 내용의 스냅숏을 만들 수 없어 작업 트리를 검사한다", output)
        self.assertIn("check_docs: 실패", output)
        self.assertNotIn("exit 3", output)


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

