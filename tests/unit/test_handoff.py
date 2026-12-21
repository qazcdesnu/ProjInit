"""Tests for the handoff computed from the records.

@doc: knowledge/semantic/design/LongRun.md#9-맥락-인계-m17-t3
"""

import contextlib
import io
import json
import sys
import types
import unittest
from unittest import mock

from tests.support import RepoTestCase
from projinit import handoff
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


if __name__ == "__main__":
    unittest.main()
