"""Tests of the signal records and the hooks that write them (signals.py).

@doc: knowledge/semantic/design/Learning.md#11-테스트-m19-t2
"""

import contextlib
import io
import json
import os
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from projinit import check_commits, report, run_checks, signals
from projinit.config import Role, load_project
from projinit.run_checks import CheckResult, RunProgress
from projinit.signals import (
    check_fail_entries,
    normalize,
    note_upgrade,
    read_signals,
    record_signals,
    repeat_notice,
    report_signals,
    signals_file,
    upgrade_fix_entries,
)
from projinit.tasks import CriterionResult
from tests.support import RepoTestCase

_NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
_DOCS_FAIL = CheckResult("check_docs", 1, "knowledge/a.md:3: 깨진 링크: 'b.md#x'\ncheck_docs: 문제 1건\n")
_COMMAND_FAIL = CheckResult("uv run pytest", 1, "tests/test_a.py:4: AssertionError\n")


class _GitCase(RepoTestCase):
    def setUp(self) -> None:
        super().setUp()
        clean = {key: value for key, value in os.environ.items() if key not in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")}
        patcher = mock.patch.dict(os.environ, clean, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.write("projinit.toml", "")

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, encoding="utf-8").stdout

    def commit(self, message: str) -> None:
        # Only commit in the throwaway repository itself, never in an enclosing one.
        self.assertEqual(Path(self.git("rev-parse", "--show-toplevel").strip()).resolve(), self.root)
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def kinds(self) -> list[tuple[str, str]]:
        return [(signal.kind, signal.key) for signal in read_signals(self.root)]


class NormalizeTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Learning.md#101-신호-기록"""

    def test_values_paths_ids_and_numbers_become_placeholders(self) -> None:
        key = normalize("깨진 링크 'b.md#x'  in knowledge/a.md: M3-T2, E31, R4 외 12개 `x`")
        self.assertEqual(key, "깨진 링크 <값> in <경로>: <ID>, <ID>, <ID> 외 <n>개 <값>")

    def test_same_template_gives_same_key(self) -> None:
        self.assertEqual(normalize("M1-T1: 상태가 [ ]가 아님"), normalize("M7-T3: 상태가 [ ]가 아님"))
        self.assertNotIn("`", normalize("홀로 남은 ` 백틱"))

    def test_check_fail_entries_take_problem_lines_or_the_first_line(self) -> None:
        entries = check_fail_entries("check_docs", _DOCS_FAIL.output)
        self.assertEqual(entries, [("check-fail", "check_docs: 깨진 링크: <값>", "knowledge/a.md:3: 깨진 링크: 'b.md#x'")])
        self.assertEqual(check_fail_entries("check_hooks", "hook 없음\n")[0][1], "check_hooks: hook 없음")
        self.assertEqual(check_fail_entries("check_hooks", ""), [])


class RecordTest(_GitCase):
    """@doc: knowledge/semantic/design/Learning.md#101-신호-기록"""

    def test_file_is_in_the_git_folder(self) -> None:
        self.assertEqual(signals_file(self.root), self.root / ".git/projinit/signals.jsonl")

    def test_third_time_reaches_repeat_once(self) -> None:
        entry = [("check-fail", "check_docs: 깨진 링크", "a.md:1: 깨진 링크")]
        self.assertEqual(record_signals(self.root, entry, _NOW), [])
        self.assertEqual(record_signals(self.root, entry, _NOW), [])
        self.assertEqual(record_signals(self.root, entry, _NOW), [("check-fail", "check_docs: 깨진 링크", 3)])
        self.assertEqual(record_signals(self.root, entry, _NOW), [])
        line = json.loads(signals_file(self.root).read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(set(line), {"time", "kind", "key", "detail", "version"})
        self.assertEqual(line["detail"], "a.md:1: 깨진 링크")

    def test_several_at_once_jump_over_repeat(self) -> None:
        entry = ("stop-limit", "stop-limit", "멈춤")
        self.assertEqual(record_signals(self.root, [entry] * 4, _NOW), [("stop-limit", "stop-limit", 4)])

    def test_old_and_broken_lines_are_dropped_when_writing(self) -> None:
        path = signals_file(self.root)
        old = {"time": (_NOW - timedelta(days=91)).isoformat(), "kind": "stop-limit", "key": "stop-limit", "detail": "", "version": ""}
        fresh = {**old, "time": (_NOW - timedelta(days=89)).isoformat()}
        path.parent.mkdir(parents=True)
        path.write_text("\n".join([json.dumps(old), "깨진 줄", json.dumps(fresh)]) + "\n", encoding="utf-8")
        record_signals(self.root, [("stop-limit", "stop-limit", "")], _NOW)
        lines = path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[0])["time"], fresh["time"])

    def test_notice_follows_the_question_mode(self) -> None:
        reached = [("check-fail", "check_docs: 깨진 링크", 3)]
        notice = repeat_notice(load_project(self.root), reached)
        self.assertIn("되풀이 신호: check-fail 'check_docs: 깨진 링크' 3번", notice)
        self.assertIn("projinit rules candidates", notice)
        self.assertEqual(len(notice.splitlines()), 1)
        self.assertEqual(repeat_notice(load_project(self.root), []), "")
        self.write("projinit.toml", '[workflow]\nquestions = "batch"\n')
        self.assertEqual(repeat_notice(load_project(self.root), reached), "")

    def test_failures_never_escape(self) -> None:
        project = load_project(self.root)
        with mock.patch.object(signals, "record_signals", side_effect=RuntimeError("x")):
            self.assertEqual(report_signals(project, [("stop-limit", "stop-limit", "")]), "")
        signals_file(self.root).parent.mkdir(parents=True)
        signals_file(self.root).mkdir()
        self.assertEqual(record_signals(self.root, [("stop-limit", "stop-limit", "")], _NOW), [])


class OutsideGitTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Learning.md#101-신호-기록"""

    def test_nothing_is_written_outside_a_repository(self) -> None:
        with mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(self.root.parent)}):
            self.write("projinit.toml", "")
            self.assertIsNone(signals_file(self.root))
            self.assertEqual(report_signals(load_project(self.root), [("stop-limit", "stop-limit", "")]), "")


class UpgradeFixTest(_GitCase):
    """@doc: knowledge/semantic/design/Learning.md#101-신호-기록"""

    def test_next_commit_that_changes_an_upgraded_file(self) -> None:
        self.write("AGENTS.md", "옛\n")
        self.commit("first")
        self.write("AGENTS.md", "갱신\n")
        note_upgrade(self.root, ["AGENTS.md", "projinit.toml"])
        self.git("add", "-A")
        self.assertEqual(upgrade_fix_entries(self.root), [])
        self.commit("upgrade")
        self.write("AGENTS.md", "다시 고침\n")
        self.git("add", "-A")
        entries = upgrade_fix_entries(self.root)
        self.assertEqual([(kind, key) for kind, key, _ in entries], [("upgrade-fix", "AGENTS.md")])
        self.assertEqual(upgrade_fix_entries(self.root), [])

    def test_next_commit_that_leaves_upgraded_files_alone(self) -> None:
        self.commit("first")
        note_upgrade(self.root, ["AGENTS.md"])
        self.commit("upgrade")
        self.write("other.md", "x\n")
        self.git("add", "-A")
        self.assertEqual(upgrade_fix_entries(self.root), [])
        self.assertFalse((self.root / ".git/projinit/upgrade.json").exists())

    def test_later_commit_of_exactly_the_written_content_is_no_fix(self) -> None:
        self.write("AGENTS.md", "옛\n")
        self.commit("first")
        self.write("AGENTS.md", "다시 씀\n")
        note_upgrade(self.root, ["AGENTS.md"])
        self.write("other.md", "x\n")
        self.git("add", "other.md")
        self.assertEqual(upgrade_fix_entries(self.root), [])
        self.assertEqual(Path(self.git("rev-parse", "--show-toplevel").strip()).resolve(), self.root)
        self.git("commit", "-q", "-m", "다른 커밋")
        self.git("add", "-A")
        self.assertEqual(upgrade_fix_entries(self.root), [])
        self.assertFalse((self.root / ".git/projinit/upgrade.json").exists())

    def test_later_commit_that_changes_the_written_content_counts(self) -> None:
        self.write("AGENTS.md", "옛\n")
        self.commit("first")
        self.write("AGENTS.md", "다시 씀\n")
        note_upgrade(self.root, ["AGENTS.md"])
        self.commit("다른 커밋")
        self.write("AGENTS.md", "손으로 고침\n")
        self.git("add", "-A")
        self.assertEqual([key for _, key, _ in upgrade_fix_entries(self.root)], ["AGENTS.md"])

    def test_old_record_without_hashes_still_counts(self) -> None:
        self.write("AGENTS.md", "옛\n")
        self.commit("first")
        self.write("AGENTS.md", "다시 씀\n")
        record = self.root / ".git/projinit/upgrade.json"
        record.parent.mkdir(parents=True, exist_ok=True)
        head = self.git("rev-parse", "HEAD").strip()
        record.write_text(json.dumps({"head": head, "files": ["AGENTS.md"]}), encoding="utf-8")
        self.write("other.md", "x\n")
        self.git("add", "other.md")
        self.assertEqual(Path(self.git("rev-parse", "--show-toplevel").strip()).resolve(), self.root)
        self.git("commit", "-q", "-m", "다른 커밋")
        self.git("add", "-A")
        self.assertEqual([key for _, key, _ in upgrade_fix_entries(self.root)], ["AGENTS.md"])

    def test_pre_commit_records_upgrade_fix(self) -> None:
        self.commit("first")
        note_upgrade(self.root, ["AGENTS.md"])
        self.commit("upgrade")
        self.write("AGENTS.md", "고침\n")
        self.git("add", "-A")
        # The pre-commit hook checks the staged content (I76).
        with mock.patch.object(run_checks, "run_staged", return_value=[]), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(run_checks.main(["--root", str(self.root), "--hook", "pre-commit"]), 0)
        self.assertEqual(self.kinds(), [("upgrade-fix", "AGENTS.md")])


class HookTest(_GitCase):
    """@doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳"""

    def pre_commit(self, results: list[CheckResult]) -> tuple[int, str]:
        out = io.StringIO()
        with mock.patch.object(run_checks, "run_staged", return_value=results), mock.patch.object(run_checks, "run_all", return_value=results), contextlib.redirect_stdout(out):
            code = run_checks.main(["--root", str(self.root), "--hook", "pre-commit"])
        return code, out.getvalue()

    def test_pre_commit_records_checker_failures_only(self) -> None:
        self.assertEqual(self.pre_commit([_DOCS_FAIL, _COMMAND_FAIL])[0], 1)
        self.assertEqual(self.kinds(), [("check-fail", "check_docs: 깨진 링크: <값>")])

    def test_third_failure_adds_the_notice_without_changing_the_result(self) -> None:
        outputs = [self.pre_commit([_DOCS_FAIL]) for _ in range(3)]
        self.assertEqual([code for code, _ in outputs], [1, 1, 1])
        self.assertNotIn("되풀이 신호", outputs[1][1])
        self.assertIn("되풀이 신호: check-fail", outputs[2][1])
        self.write("projinit.toml", '[workflow]\nquestions = "batch"\n')
        (self.root / ".git/projinit/signals.jsonl").unlink()
        self.assertNotIn("되풀이 신호", "".join(self.pre_commit([_DOCS_FAIL])[1] for _ in range(3)))

    def test_broken_recording_keeps_the_result(self) -> None:
        with mock.patch.object(signals, "record_signals", side_effect=OSError("x")):
            code, output = self.pre_commit([_DOCS_FAIL])
        self.assertEqual(code, 1)
        self.assertIn("check_docs: 실패", output)

    def stop(self, active: bool) -> tuple[int, str]:
        err = io.StringIO()
        payload = json.dumps({"session_id": "s", "stop_hook_active": active})
        with (
            mock.patch.object(run_checks, "run_all", return_value=[_DOCS_FAIL]),
            mock.patch("sys.stdin", io.StringIO(payload)),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(err),
        ):
            code = run_checks.main(["--root", str(self.root), "--hook", "stop"])
        return code, err.getvalue()

    def test_stop_records_only_when_it_blocks(self) -> None:
        self.assertEqual(self.stop(active=True)[0], 0)
        self.assertEqual(self.kinds(), [])
        self.stop(active=False)
        self.stop(active=False)
        code, err = self.stop(active=False)
        self.assertEqual(code, 2)
        self.assertIn("되풀이 신호", err)
        self.assertEqual(len(self.kinds()), 3)

    def test_post_edit_records_failures(self) -> None:
        self.write("knowledge/a.md", "x\n")
        payload = {"tool_input": {"file_path": str(self.root / "knowledge/a.md")}}
        def checker(name: str, *_: object) -> CheckResult:
            return _DOCS_FAIL if name == "check_docs" else CheckResult(name, 0, "")

        with mock.patch.object(run_checks, "_run_checker", side_effect=checker):
            response = run_checks.post_edit_response(load_project(self.root), payload)
        self.assertEqual(response.exit_code, 2)
        self.assertEqual(self.kinds(), [("check-fail", "check_docs: 깨진 링크: <값>")])

    def test_stop_limit_is_recorded_when_the_stop_is_let_through(self) -> None:
        project = load_project(self.root)
        with (
            mock.patch.object(run_checks, "run_progress", return_value=RunProgress("M0-T1 ~ M0", ("M0-T2",))),
            mock.patch.object(run_checks, "count_stop", return_value=project.config.stop_limit + 1),
        ):
            for _ in range(3):
                response = run_checks.autonomous_run_response(project, "s", True)
        self.assertEqual(response.exit_code, 0)
        self.assertIn("되풀이 신호: stop-limit", json.loads(response.stdout)["systemMessage"])
        self.assertEqual(self.kinds(), [("stop-limit", "stop-limit")] * 3)

    def test_commit_msg_records_its_problems(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", "# 로드맵\n\n## M0 기반\n\n- [~] M0-T1 첫\n")
        self.write("knowledge/prospective/Issue.md", "# 이슈\n")
        message = self.write("msg.txt", "아무 제목\n")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_commits.main(["--root", str(self.root), "--message-file", str(message)]), 1)
        self.assertTrue(self.kinds())
        self.assertTrue(all(kind == "check-fail" and key.startswith("check_commits: ") for kind, key in self.kinds()))

    def test_auto_reject_records_role_and_command(self) -> None:
        project = load_project(self.root)
        role = Role("core", paths=("src/**",))
        failed = [CriterionResult("uv run python -m unittest tests.unit.test_a", 1, "FAILED")]
        with mock.patch.object(report, "_criteria_failures", return_value=failed):
            reason = report.auto_reject(project, role, {"작업": "M0-T1", "결과": "완료"})
        self.assertIn("자동 반려 1/", reason)
        self.assertEqual(self.kinds(), [("auto-reject", "core: uv run python -m unittest tests.unit.test_a")])
