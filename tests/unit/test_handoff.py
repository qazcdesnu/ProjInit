"""Tests for the handoff computed from the records.

@doc: knowledge/semantic/design/LongRun.md#9-맥락-인계-m17-t3
"""

import contextlib
import io
import json
import shutil
import subprocess
import sys
import types
import unittest
from unittest import mock

from tests.support import RepoTestCase
from tests.unit.test_guard import make_worktree
from projinit import handoff, lang, session_context
from projinit.config import load_project
from projinit.fragments import Fragment, write_fragment
from projinit.handoff import MAX_CHARS, handoff_context, handoff_text, ready_tasks

_ONGOING = """# 진행 중

## M0-T2 둘

- 시작일: 2026-12-10

### 계획

- 계획 줄

### 진행 기록

- 2026-12-10: 시작했다.
- 2026-12-11: [설계](../semantic/design/A.md)를 썼다.
  - 남은 것은 테스트

### 결정 사항

- 하나
- 둘
- 셋
- 넷
"""


def _tasks_module(output: str, code: int = 0) -> types.ModuleType:
    module = types.ModuleType("projinit.tasks")

    def main(argv: list[str]) -> int:
        module.argv = argv
        print(output)
        return code

    module.main = main
    return module


class HandoffTest(RepoTestCase):
    """@doc: knowledge/semantic/design/LongRun.md#9-맥락-인계-m17-t3"""

    def setUp(self) -> None:
        super().setUp()
        self.use_tasks(None)
        self.write("projinit.toml", "")
        self.write("knowledge/prospective/Roadmap.md", "# 로드맵\n\n## M0 기반\n\n- [x] M0-T1 첫\n- [~] M0-T2 둘\n- [ ] M0-T3 셋\n")

    def use_tasks(self, module: types.ModuleType | None) -> None:
        # None in sys.modules makes the import fail, as when the module does not exist.
        patcher = mock.patch.dict(sys.modules, {"projinit.tasks": module})
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_log(self, state: str) -> None:
        self.write("knowledge/episodic/AutonomousRunLog.md", f"# 자율\n\n## 지금 실행\n\n- 범위: M0-T1 ~ M0\n- 시작일: 2026-12-10\n- 상태: {state}\n")

    def test_lists_the_run_the_work_and_open_reviews(self) -> None:
        self.run_log("진행")
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        self.write(
            "knowledge/prospective/ReviewQueue.md",
            "# 검토\n\n- [x] R1 지난 것\n  - 작업: M0-T1\n- [ ] R2 대행사\n  - 작업: M0-T3\n  - 멈춤: 비용\n- [ ] R3 이름\n  - 작업: M0-T2\n  - 잠정 결정: 그대로\n",
        )
        with mock.patch.object(handoff, "_branch", return_value="m0-base"):
            text = handoff_text(load_project(self.root))
        self.assertEqual(
            text.splitlines(),
            [
                "맥락 인계(기록에서 계산함):",
                "- 브랜치: m0-base",
                "- 자율 실행: M0-T1 ~ M0, 상태 진행, 남은 태스크 M0-T2, M0-T3",
                "- 진행 중: M0-T2 둘",
                "  - 마지막 진행 기록: 2026-12-11: 설계를 썼다. 남은 것은 테스트",
                "  - 결정: 둘",
                "  - 결정: 셋",
                "  - 결정: 넷",
                "- 미검토 항목: R2 대행사(M0-T3, 멈춤), R3 이름(M0-T2)",
            ],
        )

    def test_context_is_empty_without_work_or_a_run(self) -> None:
        self.assertEqual(handoff_context(load_project(self.root)), "")
        self.write("knowledge/episodic/Ongoing.md", "# 진행 중\n\n없음\n")
        self.write("knowledge/episodic/AutonomousRunLog.md", "# 자율\n\n## 지금 실행\n\n없음\n")
        self.assertEqual(handoff_context(load_project(self.root)), "")
        self.assertIn("- 진행 중: 없음", handoff_text(load_project(self.root)))

    def test_stopped_run_shows_its_reason(self) -> None:
        self.run_log("멈춤\n- 멈춘 이유: 비용 결정")
        self.assertIn("상태 멈춤, 멈춘 이유: 비용 결정", handoff_context(load_project(self.root)))

    def test_length_is_capped(self) -> None:
        records = "".join(
            f"## M0-T{number} {'제목' * 200}\n\n- 시작일: 2026-12-10\n\n### 진행 기록\n\n- {'긴 글 ' * 200}\n\n" for number in range(1, 9)
        )
        self.write("knowledge/episodic/Ongoing.md", f"# 진행 중\n\n{records}")
        text = handoff_text(load_project(self.root))
        self.assertLessEqual(len(text), MAX_CHARS)
        self.assertIn("길어서 줄였다", text.splitlines()[-1])
        self.assertTrue(all(len(line) < 240 for line in text.splitlines()))

    def fragment(self, work_id: str, state: str, extra: tuple[str, ...] = ()) -> None:
        block = (f"## {work_id} 조각 작업", "", "- 시작일: 2026-12-18", "", "### 진행 기록", "", "- 2026-12-18: 시작했다.", *extra)
        write_fragment(load_project(self.root), Fragment(work_id, state, block))

    def test_in_progress_fragments_count_as_work_under_way(self) -> None:
        self.fragment("M0-T3", "진행", ("- 2026-12-19: [설계](../semantic/A.md)를 썼다.", "", "### 결정 사항", "", "- 재시도는 3번"))
        self.fragment("M0-T1", "완료")
        self.write("knowledge/episodic/tasks/M0-T9.md", "깨진 조각\n")
        with mock.patch.object(handoff, "_branch", return_value=""):
            text = handoff_context(load_project(self.root))
        self.assertEqual(
            text.splitlines()[1:],
            ["- 진행 중: M0-T3 조각 작업", "  - 마지막 진행 기록: 2026-12-19: 설계를 썼다.", "  - 결정: 재시도는 3번"],
        )

    def test_an_ongoing_record_wins_over_its_fragment(self) -> None:
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        self.fragment("M0-T2", "진행")
        text = handoff_text(load_project(self.root))
        self.assertEqual(text.count("- 진행 중:"), 1)
        self.assertIn("- 진행 중: M0-T2 둘", text)

    def test_ready_tasks_come_from_the_tasks_command(self) -> None:
        module = _tasks_module(json.dumps({"ok": True, "result": [{"id": "M0-T3", "title": "셋"}]}))
        self.use_tasks(module)
        project = load_project(self.root)
        self.assertEqual(ready_tasks(project), ["M0-T3 셋"])
        self.assertEqual(module.argv, ["--root", str(self.root), "--ready", "--json"])
        self.assertIn("- 다음에 시작할 수 있는 작업: M0-T3 셋", handoff_text(project))

    def test_ready_tasks_match_the_real_command(self) -> None:
        sys.modules.pop("projinit.tasks")
        for name in ("prospective/Issue.md", "episodic/Done.md"):
            self.write(f"knowledge/{name}", "# 문서\n")
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        self.assertEqual(ready_tasks(load_project(self.root)), ["M0-T3 셋"])

    def test_ready_tasks_are_left_out_when_unknown(self) -> None:
        project = load_project(self.root)
        self.assertEqual(ready_tasks(project), [])
        for module in (_tasks_module("[]", 1), _tasks_module("not json"), _tasks_module('{"result": [1]}')):
            self.use_tasks(module)
            self.assertEqual(ready_tasks(project), [])

    def test_command_prints_and_reports_bad_settings(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(handoff.main(["--root", str(self.root)]), 0)
            self.write("projinit.toml", "not toml [")
            self.assertEqual(handoff.main(["--root", str(self.root)]), 1)
        self.assertIn("맥락 인계", out.getvalue())
        self.assertIn("설정 오류", out.getvalue())


_HINT = "- 이 세션이 맡긴 일이 아니면 `team-assign` skill의 이어받기를 따른다."


class AssignedWorkTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Team.md#20-멈춘-세션의-일을-이어받기-m28-t5"""

    def setUp(self) -> None:
        super().setUp()
        patcher = mock.patch.object(handoff, "_branch", return_value="")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.settings()

    def settings(self, enabled: str = "true", isolation: str = "none", language: str = "ko") -> None:
        roles = "".join(f'[team.roles.{name}]\npaths = ["src/{name}/**"]\n\n' for name in ("api", "web"))
        self.write("projinit.toml", f'[projinit]\nagents = ["claude"]\nlanguage = "{language}"\n\n[team]\nenabled = {enabled}\nisolation = "{isolation}"\n\n{roles}')

    def board(self, *assigned: str) -> None:
        text = "\n\n".join(f"### {title}\n\n- 목표: 하나\n- 범위: 둘\n- 완료 조건: 셋\n- 참고: 없음" for title in assigned) or "없음"
        self.write("knowledge/episodic/Board.md", f"# blackboard\n\n## 맡긴 일\n\n{text}\n\n## 공유 요약\n\n없음\n")

    def events(self, *events: tuple[str, str], work: str = "M0-T2", milestone: int = 0, first: int = 1) -> None:
        text = "".join(f"- E{number} {kind}: 요약\n  - 날짜: 2026-12-10\n  - 작업: {work}\n  - 주체: {parties}\n" for number, (kind, parties) in enumerate(events, first))
        self.write(f"knowledge/episodic/Events-M{milestone}.md", f"# 사건\n\n{text}")

    def lines(self) -> list[str]:
        return handoff_context(load_project(self.root)).splitlines()

    def last(self) -> dict[str, str]:
        """Return the last event shown for each role."""
        marks = (line.partition(", 마지막 사건: ") for line in self.lines() if line.startswith("- 맡긴 일: "))
        return {head.rpartition(" → ")[2]: event for head, _, event in marks}

    def test_shows_assigned_work_without_an_ongoing_record(self) -> None:
        self.board("M0-T2 → api", "M0-T3 → web")
        self.events(("맡김", "리드 → api"), ("보고", "api → 리드"))
        self.assertEqual(
            self.lines(),
            [
                "맥락 인계(기록에서 계산함):",
                "- 맡긴 일: M0-T2 → api, 마지막 사건: E2 보고",
                "- 맡긴 일: M0-T3 → web, 마지막 사건: 없음",
                _HINT,
                "- 진행 중: 없음",
            ],
        )

    def test_the_last_event_is_the_one_with_the_highest_number(self) -> None:
        self.board("M0-T2 → api")
        self.events(("맡김", "리드 → api"), milestone=9, first=8)
        self.events(("반려", "리드 → api"), milestone=10, first=9)
        self.assertEqual(self.last(), {"api": "E9 반려"})

    def test_two_roles_of_one_work_do_not_mix(self) -> None:
        self.board("M0-T2 → api", "M0-T2 → web")
        assigned = (("맡김", "리드 → api"), ("맡김", "리드 → web"))
        api, web, judged = ("보고", "api → 리드"), ("보고", "web → 리드"), ("보고", "evaluator → 리드")
        cases = {
            "one reported": ([api], "E3 보고", "E2 맡김"),
            "the evaluated one is the one that reported": ([api, judged], "E4 보고(evaluator)", "E2 맡김"),
            "then the other one": ([api, judged, web, judged], "E4 보고(evaluator)", "E6 보고(evaluator)"),
            "unknown which": ([api, web, judged], "E5 보고(evaluator)", "E5 보고(evaluator)"),
            "one settled": ([api, web, judged, ("수락", "리드 → api"), judged], "E6 수락", "E7 보고(evaluator)"),
            "still unknown after a rejection": ([api, web, judged, ("반려", "리드 → api"), api, judged], "E8 보고(evaluator)", "E8 보고(evaluator)"),
            "evaluated again": ([api, judged, judged], "E5 보고(evaluator)", "E2 맡김"),
            "nobody reported": ([judged], "E3 보고(evaluator)", "E3 보고(evaluator)"),
            "not about a role": ([api, ("사용자 요청", "사용자 → 리드")], "E3 보고", "E2 맡김"),
        }
        for name, (rest, for_api, for_web) in cases.items():
            with self.subTest(name):
                self.events(*assigned, *rest)
                self.assertEqual(self.last(), {"api": for_api, "web": for_web})

    def test_an_evaluation_of_a_role_no_longer_assigned_is_not_shown_for_another(self) -> None:
        self.board("M0-T2 → web")
        self.events(("맡김", "리드 → api"), ("보고", "api → 리드"), ("맡김", "리드 → web"), ("보고", "evaluator → 리드"))
        self.assertEqual(self.last(), {"web": "E3 맡김"})

    def test_worktrees_are_shown_only_with_isolation(self) -> None:
        self.board("M0-T2 → api")
        worktree = make_worktree(self.root)
        gone = self.root / ".claude/worktrees/gone"
        subprocess.run(["git", "-C", str(self.root), "worktree", "add", "-q", "--detach", str(gone)], check=True, capture_output=True)
        shutil.rmtree(gone)
        (worktree / "new").mkdir()
        for name in ("a.py", "b.py"):
            (worktree / "new" / name).write_text("x = 1\n", encoding="utf-8")
        self.assertNotIn("worktree", "".join(self.lines()))
        self.settings(isolation="worktree")
        shown = [line for line in self.lines() if line.startswith("- worktree")]
        self.assertEqual(shown, ["- worktree: .claude/worktrees/w1, 커밋되지 않은 파일 2개"])
        # Seen from a worker's worktree, the main working tree is not one of them.
        self.assertNotIn("- worktree", handoff_text(load_project(worktree)))

    def test_nothing_changes_without_assigned_work_or_a_team(self) -> None:
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        before = handoff_text(load_project(self.root))
        self.board()
        self.assertEqual(handoff_text(load_project(self.root)), before)
        self.board("M0-T2 → api")
        self.assertNotEqual(handoff_text(load_project(self.root)), before)
        self.settings(enabled="false")
        self.assertEqual(handoff_text(load_project(self.root)), before)
        (self.root / "knowledge/episodic/Ongoing.md").unlink()
        self.assertEqual(self.lines(), [])

    def test_broken_records_do_not_stop_the_session_start(self) -> None:
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        board = self.root / "knowledge/episodic/Board.md"
        for data in (b"\xff", b"", b"## \n### x\n"):
            board.write_bytes(data)
            self.assertIn("- 진행 중: M0-T2 둘", self.lines())
        self.board("M0-T2 → api", "제목이 틀림")
        self.events(("맡김", "리드 → api"))
        self.write("knowledge/episodic/Events-M1.md", "").write_bytes(b"\xff")
        self.write("knowledge/episodic/Events-M2.md", "- E3\n- E4 보고: 요약\n  - 작업: M0-T2\n- E5 보고: 요약\n  - 작업: M0-T2\n  - 주체: 누구\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(session_context.main(["--root", str(self.root)]), 0)
        self.assertIn("- 맡긴 일: M0-T2 → api, 마지막 사건: E1 맡김", out.getvalue())

    def test_a_long_handoff_keeps_the_assigned_work(self) -> None:
        records = "".join(f"## M0-T{number} {'제목' * 200}\n\n- 시작일: 2026-12-10\n\n### 진행 기록\n\n- {'긴 글 ' * 200}\n\n" for number in range(1, 9))
        self.write("knowledge/episodic/Ongoing.md", f"# 진행 중\n\n{records}")
        self.board(*(f"M0-T{number} → api" for number in range(1, 9)))
        lines = self.lines()
        self.assertLessEqual(len("\n".join(lines)), MAX_CHARS)
        self.assertIn("길어서 줄였다", lines[-1])
        self.assertEqual(sum(line.startswith("- 맡긴 일: ") for line in lines), 8)
        self.assertIn(_HINT, lines)

    def test_english(self) -> None:
        self.settings(language="en", isolation="worktree")
        self.write("knowledge/episodic/Board.md", "# blackboard\n\n## Assignments\n\n### M0-T2 → api\n\n- Goal: one\n\n## Shared summary\n\nNone\n")
        self.write("knowledge/episodic/Events-M0.md", "# Events\n\n- E1 Assigned: a\n  - Task: M0-T2\n  - Parties: lead → api\n- E2 Report: b\n  - Task: M0-T2\n  - Parties: evaluator → lead\n")
        make_worktree(self.root)
        with lang.using("en"):
            self.assertEqual(
                self.lines()[1:4],
                [
                    "- Assigned: M0-T2 → api, last event: E2 Report(evaluator)",
                    "- If this session did not assign this work, follow Taking over in the `team-assign` skill.",
                    "- worktree: .claude/worktrees/w1, uncommitted files: 0",
                ],
            )


if __name__ == "__main__":
    unittest.main()
