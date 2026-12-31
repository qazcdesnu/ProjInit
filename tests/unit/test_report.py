"""Tests for the report and evaluation checks.

@doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
"""

import io
import json
import os
import subprocess
import sys
import time
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from tests.support import RepoTestCase
from projinit.board import team_board_main
from projinit.config import load_project
from projinit.guard import team_guard_main
from projinit.report import AUTO_REJECT_LIMIT, auto_reject, check_evaluation, check_worker_report, report_path, last_message, parse_section, running_agents, team_report_main
from projinit.run_checks import main as run_checks_main
from tests.unit.test_guard import make_worktree

SETTINGS = '[projinit]\nagents = ["claude"]\n\n[team]\nenabled = true\n\n[team.roles.api]\npaths = ["src/api/**"]\n'
BOARD = "# blackboard\n\n## 맡긴 일\n\n### M1-T3 → api\n- 목표: a\n- 범위: b\n- 완료 조건: c\n- 참고: d\n\n## 공유 요약\n\n없음\n"
REPORT = "다 했다.\n\n## 보고\n- 작업: M1-T3\n- 결과: 완료\n- 바꾼 파일: `src/api/a.py`\n- 검사: `python -m unittest` 통과\n- 근거: 설계 2절\n- 막힌 점: 없음\n"
EVALUATION = "## 평가\n- 작업: M1-T3\n- 작업자: api\n- 판정: 반려 권고\n- 반려 기준: 근거 없음\n- 고칠 점: 테스트를 더한다\n- 확인한 것: 다시 돌림\n"


class ReportTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사"""

    def setUp(self) -> None:
        super().setUp()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("projinit.toml", SETTINGS)
        self.write("knowledge/episodic/Board.md", BOARD)
        self.write("src/api/a.py", "x = 1\n")
        self.project = load_project(self.root)
        self.role = self.project.config.team.roles[0]

    def test_parse_section_reads_the_last_one(self) -> None:
        self.assertIsNone(parse_section("없다", "보고"))
        self.assertEqual(parse_section(REPORT + "\n## 보고\n- 작업: M1-T4\n", "보고"), {"작업": "M1-T4"})

    def test_worker_report(self) -> None:
        self.assertEqual(check_worker_report(self.project, self.role, REPORT), [])
        self.assertEqual(check_worker_report(self.project, self.role, "끝"), ["마지막 응답을 '## 보고' 절로 끝내야 함 (팀 규칙 4. 보고)"])
        bad = REPORT.replace("M1-T3", "M1-T9").replace("완료", "끝").replace("`src/api/a.py`", "`src/web/b.py`, `src/api/c.py`").replace("- 근거: 설계 2절\n", "")
        self.assertEqual(
            check_worker_report(self.project, self.role, bad),
            [
                "필드 없음: 근거",
                "결과는 완료 또는 막힘여야 함: 끝",
                "blackboard에 M1-T9 → api로 맡긴 일이 없음",
                "바꾼 파일이 범위 밖: src/web/b.py",
                "바꾼 파일이 git에서 바뀌지 않음: src/api/c.py",
            ],
        )
        self.assertEqual(
            check_worker_report(self.project, self.role, REPORT.replace("`python -m unittest` 통과", "없음")),
            ["결과가 완료면 검사에 실행한 명령과 결과를 적어야 함"],
        )

    def test_a_value_goes_on_over_indented_lines_and_bold_is_dropped(self) -> None:
        text = (
            "## 보고\n\n- **작업**: M1-T3\n- **결과:** 완료\n- 바꾼 파일:\n  - `src/api/a.py`\n  - `src/api/b.py`: 새 파일\n"
            "- 검사:\n  - `make test`: 통과\n\n  - 끝\n- 근거: **설계 2절**\n- 막힌 점:\n  - 없음\n끝맺는 말\n  들여 쓴 말\n## 다음\n- 작업: M9-T9\n"
        )
        self.assertEqual(
            parse_section(text, "보고"),
            {
                "작업": "M1-T3",
                "결과": "완료",
                "바꾼 파일": "- `src/api/a.py`\n- `src/api/b.py`: 새 파일",
                "검사": "- `make test`: 통과\n- 끝",
                "근거": "설계 2절",
                "막힌 점": "없음",
            },
        )
        self.assertEqual(parse_section("## 보고\n- 검사:\n- 근거: a\n", "보고"), {"검사": "", "근거": "a"})
        for empty in ("- 검사: ****", "- 검사:\n  -", "- 검사:\n  - \n  - ****", "- **검사:** ****"):
            with self.subTest(empty=empty):
                blank = REPORT.replace("- 검사: `python -m unittest` 통과", empty)
                self.assertIn("필드 없음: 검사", check_worker_report(self.project, self.role, blank))
        listed = REPORT.replace("- 검사: `python -m unittest` 통과", "- **검사**:\n  - `python -m unittest` 통과")
        self.assertEqual(check_worker_report(self.project, self.role, listed), [])
        self.assertEqual(check_worker_report(self.project, self.role, REPORT.replace(" 설계 2절", "")), ["필드 없음: 근거"])

    def test_changed_files_may_hold_symbols_folders_and_globs(self) -> None:
        def problems(value: str) -> list[str]:
            return check_worker_report(self.project, self.role, REPORT.replace("`src/api/a.py`", value))

        self.write("src/api/old/b.py", "")
        self.write("src/api/한글.py", "")
        self.write("src/web/c.py", "")
        subprocess.run(["git", "-C", str(self.root), "add", "src/api/old"], check=True)
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=a", "-c", "user.email=a@b", "commit", "-qm", "x"], check=True)
        for good in ("`src/api/a.py`의 `@doc`과 `Trace.md`", "`src/api/`", "`src/api/*.py`", "`src/**/*.py`", "`src`", "`src/api/한글.py`", "src/api/a.py, src/api/한글.py", "src/api/a.py (새 파일)", "\n  - src/api/a.py: 고침"):
            with self.subTest(good=good):
                self.assertEqual(problems(good), [])
        for bad, message in {
            "`src/web/`": "바꾼 파일이 범위 밖: src/web",
            "`src/web/*.py`": "바꾼 파일이 범위 밖: src/web/*.py",
            "`src/api/old/`": "바꾼 파일이 git에서 바뀌지 않음: src/api/old",
            "`src/api/*.md`": "바꾼 파일이 git에서 바뀌지 않음: src/api/*.md",
            "`projinit.toml`": "바꾼 파일이 범위 밖: projinit.toml",
        }.items():
            with self.subTest(bad=bad):
                self.assertEqual(problems(bad), [message])
        for unread in ("`@doc`", "여러 파일"):
            with self.subTest(unread=unread):
                self.assertEqual(len(found := problems(unread)), 1)
                self.assertIn("바꾼 파일에서 경로를 읽지 못함", found[0])

    def test_report_paths_are_read_from_the_project_root(self) -> None:
        link = self.root.parent / f"{self.root.name}-link"
        link.symlink_to(self.root)
        self.addCleanup(link.unlink)
        self.assertEqual(report_path(self.project, f"{self.root}/src/api/a.py"), "src/api/a.py")
        self.assertEqual(report_path(self.project, f"{link}/src/api/a.py"), "src/api/a.py")
        self.assertEqual(report_path(self.project, " ./src//api/a.py "), "src/api/a.py")
        self.assertEqual(report_path(self.project, "/src/api/a.py/"), "src/api/a.py")
        self.assertEqual(report_path(self.project, "/elsewhere/src/api/a.py"), "elsewhere/src/api/a.py")
        absolute = REPORT.replace("`src/api/a.py`", f"`{link}/src/api/a.py`")
        self.assertEqual(check_worker_report(self.project, self.role, absolute), [])
        outside = REPORT.replace("`src/api/a.py`", "`/elsewhere/src/api/a.py`")
        self.assertEqual(check_worker_report(self.project, self.role, outside), ["바꾼 파일이 범위 밖: elsewhere/src/api/a.py"])

    def test_evaluation(self) -> None:
        self.assertEqual(check_evaluation(self.project, EVALUATION), [])
        for criterion in ("완료 조건 미달", "결함", "요청 밖", "결정 충돌", "근거 없음"):
            with self.subTest(criterion=criterion):
                self.assertEqual(check_evaluation(self.project, EVALUATION.replace("근거 없음", criterion)), [])
        for retired in ("보고 충돌", "지나치게 구체적", "지나치게 넓음"):
            with self.subTest(retired=retired):
                self.assertEqual(
                    check_evaluation(self.project, EVALUATION.replace("근거 없음", retired)),
                    ["반려 권고면 반려 기준을 완료 조건 미달, 결함, 요청 밖, 결정 충돌, 근거 없음 가운데서 적어야 함"],
                )
        for value in ("\n  - 결함\n  - 근거 없음", "\n  - **결함**", " 결함, 근거 없음"):
            with self.subTest(value=value):
                self.assertEqual(check_evaluation(self.project, EVALUATION.replace("반려 기준: 근거 없음", f"반려 기준:{value}")), [])
        self.assertEqual(len(check_evaluation(self.project, EVALUATION.replace("반려 기준: 근거 없음", "반려 기준:\n  - 결함\n  - 느낌"))), 1)
        bad = EVALUATION.replace("api", "web").replace("근거 없음", "마음에 안 듦").replace("테스트를 더한다", "없음")
        self.assertEqual(
            check_evaluation(self.project, bad),
            [
                "작업자가 설정의 역할이 아님: web",
                "반려 권고면 반려 기준을 완료 조건 미달, 결함, 요청 밖, 결정 충돌, 근거 없음 가운데서 적어야 함",
                "반려 권고면 고칠 점을 적어야 함",
            ],
        )
        self.assertEqual(check_evaluation(self.project, EVALUATION.replace("반려 권고", "좋음")), ["판정은 수락 권고 또는 반려 권고여야 함: 좋음"])
        incomplete = EVALUATION.replace("근거 없음", "완료 조건 미달").replace("- 확인한 것:", "- 올릴 결정: 비중의 범위\n- 확인한 것:")
        self.assertEqual(check_evaluation(self.project, incomplete), [])

    def test_last_message_from_transcript(self) -> None:
        self.assertEqual(last_message({"last_assistant_message": "끝"}), "끝")
        lines = [
            {"message": {"role": "assistant", "content": [{"type": "text", "text": "처음"}]}},
            {"message": {"role": "user", "content": "다음"}},
            {"message": {"role": "assistant", "content": [{"type": "tool_use"}, {"type": "text", "text": "마지막"}]}},
        ]
        path = self.write("t.jsonl", "\n".join(json.dumps(line) for line in lines) + "\nnot json\n")
        self.assertEqual(last_message({"agent_transcript_path": str(path)}), "마지막")
        self.assertEqual(last_message({}), "")

    def run_hook(self, event: dict) -> tuple[int, str]:
        error = io.StringIO()
        payload = {"agent_id": "w1", "agent_type": "worker-1", "cwd": str(self.root), **event}
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(payload))), redirect_stderr(error):
            code = team_report_main([])
        return code, error.getvalue()

    def test_hook_tracks_agents_and_sends_bad_reports_back(self) -> None:
        self.assertEqual(self.run_hook({"hook_event_name": "SubagentStart"}), (0, ""))
        self.assertEqual(running_agents(self.project), ["w1"])
        code, error = self.run_hook({"hook_event_name": "SubagentStop", "last_assistant_message": "끝"})
        self.assertEqual(code, 2)
        self.assertIn("team-report: api(worker-1)의 마지막 응답을 고쳐 다시 끝낸다.\n- 마지막 응답을", error)
        self.assertEqual(running_agents(self.project), ["w1"])
        self.assertEqual(self.run_hook({"hook_event_name": "SubagentStop", "last_assistant_message": REPORT})[0], 0)
        self.assertEqual(running_agents(self.project), [])
        self.run_hook({"hook_event_name": "SubagentStart", "agent_id": "e1", "agent_type": "evaluator"})
        self.assertEqual(self.run_hook({"hook_event_name": "SubagentStop", "agent_id": "e1", "agent_type": "evaluator", "last_assistant_message": "끝", "stop_hook_active": True})[0], 0)
        self.assertEqual(running_agents(self.project), [])
        self.assertEqual(self.run_hook({"hook_event_name": "SubagentStart", "agent_type": "Explore"}), (0, ""))
        self.assertEqual(running_agents(self.project), [])
        self.run_hook({"hook_event_name": "SubagentStart", "agent_id": "w2", "agent_type": "worker-2"})
        self.assertEqual(self.run_hook({"hook_event_name": "SubagentStop", "agent_id": "w2", "agent_type": "worker-2", "last_assistant_message": "막힘"}), (0, ""))
        self.assertEqual(running_agents(self.project), [])

    def test_files_the_shell_wrote_outside_the_scope_send_the_worker_back_once(self) -> None:
        stop = {"hook_event_name": "SubagentStop", "last_assistant_message": REPORT}
        self.write("src/web/users.py", "1\n")
        self.run_hook({"hook_event_name": "SubagentStart"})
        self.write("knowledge/episodic/Events-M1.md", "리드가 씀\n")
        subprocess.run(["git", "init", "-q", str(self.root / "elsewhere")], check=True)
        self.write("elsewhere/a.py", "")
        self.assertEqual(self.run_hook(stop), (0, ""))
        self.run_hook({"hook_event_name": "SubagentStart"})
        self.write("src/web/users.py", "2\n")
        self.write("src/web/new.py", "")
        code, error = self.run_hook(stop)
        self.assertEqual(code, 2)
        self.assertIn("맡은 범위 밖에서 바뀐 파일: src/web/new.py, src/web/users.py. 직접 바꾼 것이면", error)
        self.assertIn("아니면 건드리지 말고 '막힌 점'에 적는다", error)
        self.assertEqual(self.run_hook({**stop, "stop_hook_active": True}), (0, ""))
        # A blocked worker is not asked, and neither is one that never got a mark.
        self.run_hook({"hook_event_name": "SubagentStart"})
        self.write("src/web/users.py", "3\n")
        self.assertEqual(self.run_hook({**stop, "last_assistant_message": REPORT.replace("결과: 완료", "결과: 막힘")}), (0, ""))
        self.assertEqual(self.run_hook(stop), (0, ""))

    def test_files_of_roles_at_work_beside_a_worker_are_not_its_own(self) -> None:
        self.write("projinit.toml", SETTINGS + '\n[team.roles.web]\npaths = ["src/web/**"]\n')
        web = {"agent_id": "w2", "agent_type": "worker-2"}
        stop = {"hook_event_name": "SubagentStop", "last_assistant_message": REPORT}
        self.run_hook({"hook_event_name": "SubagentStart"})
        self.run_hook({"hook_event_name": "SubagentStart", **web})
        self.write("src/web/b.py", "")
        self.assertEqual(self.run_hook(stop), (0, ""))
        # The other worker may end first.
        self.run_hook({"hook_event_name": "SubagentStart"})
        self.write("src/web/c.py", "")
        self.assertEqual(self.run_hook({"hook_event_name": "SubagentStop", **web, "stop_hook_active": True})[0], 0)
        self.assertEqual(self.run_hook(stop), (0, ""))
        self.run_hook({"hook_event_name": "SubagentStart"})
        self.write("src/web/d.py", "")
        self.assertEqual(self.run_hook(stop)[0], 2)

    def tool_hook(self, main, event: dict) -> None:
        payload = {"agent_id": "w1", "agent_type": "worker-1", "cwd": str(self.root), "tool_input": {}, **event}
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(payload))), redirect_stdout(io.StringIO()):
            self.assertEqual(main([]), 0)

    def test_the_tool_that_hands_the_report_back_does_not_bring_the_mark_back(self) -> None:
        for agent, message in (("worker-1", REPORT), ("evaluator", EVALUATION)):
            with self.subTest(agent=agent):
                who = {"agent_id": agent, "agent_type": agent}
                self.run_hook({"hook_event_name": "SubagentStart", **who})
                marker = self.root / ".git/projinit/team/running" / agent
                os.utime(marker, (time.time() - 1800,) * 2)
                self.tool_hook(team_board_main, {"hook_event_name": "PostToolUse", "tool_name": "Read", **who})
                self.assertLess(time.time() - marker.stat().st_mtime, 60)
                # Claude Code runs SubagentStop inside SubagentHandback, and the PostToolUse of that tool after it.
                self.assertEqual(self.run_hook({"hook_event_name": "SubagentStop", "last_assistant_message": message, **who}), (0, ""))
                self.tool_hook(team_board_main, {"hook_event_name": "PostToolUse", "tool_name": "SubagentHandback", **who})
                self.assertFalse(marker.exists())
                with mock.patch.object(sys, "stdin", io.StringIO("{}")), mock.patch("projinit.run_checks.run_all", return_value=[]) as ran:
                    self.assertEqual(run_checks_main(["--root", str(self.root), "--hook", "stop"]), 0)
                self.assertTrue(ran.called)

    def test_work_that_goes_on_after_the_end_starts_from_the_files_of_then(self) -> None:
        stop = {"hook_event_name": "SubagentStop", "last_assistant_message": REPORT}
        before = {"hook_event_name": "PreToolUse", "tool_name": "Bash"}
        self.run_hook({"hook_event_name": "SubagentStart"})
        self.assertEqual(self.run_hook(stop), (0, ""))
        self.write("src/web/user.py", "사용자가 그 사이에 씀\n")
        self.tool_hook(team_guard_main, before)
        self.assertEqual(self.run_hook(stop), (0, ""))
        # The same when no hook saw the end.
        self.tool_hook(team_guard_main, before)
        self.write("src/web/user.py", "다시 씀\n")
        os.utime(self.root / ".git/projinit/team/running/w1", (time.time() - 7200,) * 2)
        self.tool_hook(team_guard_main, before)
        self.assertEqual(self.run_hook(stop), (0, ""))
        self.tool_hook(team_guard_main, before)
        self.write("src/web/user.py", "셸로 씀\n")
        self.assertEqual(self.run_hook(stop)[0], 2)

    def test_stale_markers_and_lead_stop(self) -> None:
        self.run_hook({"hook_event_name": "SubagentStart"})
        with mock.patch.object(sys, "stdin", io.StringIO("{}")):
            self.assertEqual(run_checks_main(["--root", str(self.root), "--hook", "stop"]), 0)
        marker = next((self.root / ".git/projinit/team/running").iterdir())
        old = time.time() - 7200
        os.utime(marker, (old, old))
        self.assertEqual(running_agents(self.project), [])


ROADMAP = "# 로드맵\n\n## M1 기반\n\n- [~] M1-T3 작업\n  - 완료 조건: `test -f src/api/ok`\n"


class AutoRejectTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Team.md#165-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("projinit.toml", SETTINGS)
        self.write("knowledge/episodic/Board.md", BOARD)
        self.write("knowledge/prospective/Roadmap.md", ROADMAP)
        self.write("knowledge/prospective/Issue.md", "# 이슈\n")
        self.write("src/api/a.py", "x = 1\n")
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def stop(self, report: str = REPORT, **event: object) -> tuple[int, str]:
        error = io.StringIO()
        payload = {"hook_event_name": "SubagentStop", "agent_id": "w1", "agent_type": "worker-1", "cwd": str(self.root), "last_assistant_message": report, **event}
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(payload))), redirect_stderr(error):
            code = team_report_main([])
        return code, error.getvalue()

    def test_failing_criteria_send_the_worker_back_three_times(self) -> None:
        for count in (1, 2, 3):
            code, error = self.stop(stop_hook_active=count > 1)
            self.assertEqual(code, 2)
            self.assertIn(f"team-report: api의 M1-T3 완료 조건이 채워지지 않아 되돌린다 (자동 반려 {count}/{AUTO_REJECT_LIMIT})", error)
            self.assertIn("- 완료 조건 실패(종료 코드 1): test -f src/api/ok", error)
        code, error = self.stop(stop_hook_active=True)
        self.assertEqual(code, 2)
        self.assertIn("자동 반려가 3번을 넘었다", error)
        self.assertIn("'- 자동 반려: <남은 실패 요약>'", error)
        self.assertEqual(self.stop(stop_hook_active=True), (0, ""))
        self.assertEqual(self.stop()[0], 2)

    def test_the_mark_lets_the_report_through_and_passing_resets(self) -> None:
        for _ in range(AUTO_REJECT_LIMIT):
            self.stop()
        marked = REPORT.replace("- 막힌 점: 없음\n", "- 막힌 점: 없음\n- 자동 반려: test -f src/api/ok 실패\n")
        self.assertEqual(self.stop(marked), (0, ""))
        self.assertIn("1/3", self.stop()[1])
        self.write("src/api/ok", "")
        self.assertEqual(self.stop(), (0, ""))
        (self.root / "src/api/ok").unlink()
        self.assertIn("1/3", self.stop()[1])

    def test_blocked_reports_and_work_without_criteria_are_not_run(self) -> None:
        self.assertEqual(self.stop(REPORT.replace("결과: 완료", "결과: 막힘")), (0, ""))
        self.write("knowledge/prospective/Roadmap.md", "# 로드맵\n\n## M1 기반\n\n- [~] M1-T3 작업\n")
        self.assertEqual(self.stop(), (0, ""))
        project = load_project(self.root)
        fields = {"작업": "M9-T9", "결과": "완료"}
        self.assertIsNone(auto_reject(project, project.config.team.roles[0], fields))


class WorktreeReportTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Team.md#165-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("projinit.toml", SETTINGS.replace("enabled = true\n", 'enabled = true\nisolation = "worktree"\n'))
        self.write("knowledge/episodic/Board.md", BOARD)
        self.write("knowledge/prospective/Roadmap.md", ROADMAP)
        self.write("knowledge/prospective/Issue.md", "# 이슈\n")
        self.write("src/api/a.py", "x = 1\n")
        self.worktree = make_worktree(self.root)
        self.project = load_project(self.root)

    def stop(self, report: str) -> tuple[int, str]:
        error = io.StringIO()
        payload = {"hook_event_name": "SubagentStop", "agent_id": "w1", "agent_type": "worker-1", "cwd": str(self.worktree), "last_assistant_message": report}
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(payload))), redirect_stderr(error):
            code = team_report_main([str(self.root)])
        return code, error.getvalue()

    def test_report_is_read_and_checked_in_the_worktree(self) -> None:
        (self.worktree / "src/api/a.py").write_text("x = 2\n", encoding="utf-8")
        report = REPORT.replace("`src/api/a.py`", f"`{self.worktree / 'src/api/a.py'}`")
        self.assertEqual(report_path(self.project, str(self.worktree / "src/api/a.py"), self.worktree), "src/api/a.py")
        self.assertEqual(check_worker_report(self.project, self.project.config.team.roles[0], report, self.worktree), [])
        code, error = self.stop(report)
        self.assertEqual(code, 2)
        self.assertIn("완료 조건 실패(종료 코드 1): test -f src/api/ok", error)
        (self.root / "src/api/ok").write_text("", encoding="utf-8")
        self.assertEqual(self.stop(report)[0], 2)
        (self.worktree / "src/api/ok").write_text("", encoding="utf-8")
        self.assertEqual(self.stop(report), (0, ""))
        (self.worktree / "src/web.py").write_text("", encoding="utf-8")
        code, error = self.stop(report)
        self.assertEqual(code, 2)
        self.assertIn("- 역할 범위 밖 파일이 worktree에서 바뀜: src/web.py", error)
        self.assertNotIn("완료 조건 실패", error)
