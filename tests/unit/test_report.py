"""Tests for the report and evaluation checks.

@doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
"""

import io
import json
import os
import subprocess
import sys
import time
from contextlib import redirect_stderr
from unittest import mock

from tests.support import RepoTestCase
from projinit.config import load_project
from projinit.report import check_evaluation, check_worker_report, report_path, last_message, parse_section, running_agents, team_report_main
from projinit.run_checks import main as run_checks_main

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
        bad = EVALUATION.replace("api", "web").replace("근거 없음", "마음에 안 듦").replace("테스트를 더한다", "없음")
        self.assertEqual(
            check_evaluation(self.project, bad),
            [
                "작업자가 설정의 역할이 아님: web",
                "반려 권고면 반려 기준을 보고 충돌, 지나치게 구체적, 지나치게 넓음, 결정 충돌, 근거 없음, 완료 조건 미달 가운데서 적어야 함",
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

    def test_stale_markers_and_lead_stop(self) -> None:
        self.run_hook({"hook_event_name": "SubagentStart"})
        with mock.patch.object(sys, "stdin", io.StringIO("{}")):
            self.assertEqual(run_checks_main(["--root", str(self.root), "--hook", "stop"]), 0)
        marker = next((self.root / ".git/projinit/team/running").iterdir())
        old = time.time() - 7200
        os.utime(marker, (old, old))
        self.assertEqual(running_agents(self.project), [])
