"""Scenarios where a task changes one side of a pointer pair and `task done` names the section to re-read.

@doc: knowledge/semantic/design/Checkers.md#51-시나리오-테스트
@doc: knowledge/semantic/design/Trace.md#4-바뀐-심볼에-이어진-문서-절-m16-t3
"""

import unittest

from tests.scenario.project import ScenarioCase

_PAIR = "knowledge/semantic/design/Feature.md#1-기능 ↔ src/app.py#run"
_NOTICE = "한쪽만 바뀐 포인터가 있다"
_CODE_CHANGED = f"{_PAIR}: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다"
_DOC_CHANGED = f"{_PAIR}: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다"
_RECORD_LINE = "- 다시 볼 문서 절: "


class TraceRulesTest(ScenarioCase):
    """A started task changes the design section, the symbol it links, or both, then finishes.

    @doc: knowledge/semantic/design/Trace.md#4-바뀐-심볼에-이어진-문서-절-m16-t3
    """

    def setUp(self) -> None:
        super().setUp()
        code, output = self.projinit("task", "start", "M0-T2")
        self.assertEqual(code, 0, output)
        code, output = self.commit("M0-T2(진행 중): 시작")
        self.assertEqual(code, 0, output)

    def change_doc(self) -> None:
        self.replace("knowledge/semantic/design/Feature.md", "#run): 실행한다.", "#run): 실행하고 성공하면 0을 돌려준다.")

    def change_code(self) -> None:
        self.replace("src/app.py", "    return 0\n", "    return 1\n")

    def finish(self) -> tuple[str, str]:
        """Finish M0-T2 and return the output of `task done` and the archived done record."""
        code, output = self.projinit("task", "done", "M0-T2", "--result", "됨.", "--facts", "없음.", "--canon", "없음.", "--verify", "통과")
        self.assertEqual(code, 0, output)
        archive = self.read("knowledge/episodic/Done-M0.md")
        return output, archive[archive.index("## M0-T2") : archive.index("## M0-T1")]

    def test_only_the_section_changed_asks_to_re_read_the_code(self) -> None:
        self.change_doc()
        output, record = self.finish()
        self.assertIn(_NOTICE, output)
        self.assertIn(_DOC_CHANGED, output)
        self.assertNotIn(_CODE_CHANGED, output)
        self.assertIn(f"{_RECORD_LINE}{_DOC_CHANGED}", record)

    def test_only_the_symbol_changed_asks_to_re_read_the_section(self) -> None:
        self.change_code()
        output, record = self.finish()
        self.assertIn(_NOTICE, output)
        self.assertIn(_CODE_CHANGED, output)
        self.assertNotIn(_DOC_CHANGED, output)
        self.assertIn(f"{_RECORD_LINE}{_CODE_CHANGED}", record)

    def test_both_changed_names_nothing(self) -> None:
        self.change_doc()
        self.change_code()
        output, record = self.finish()
        self.assertNotIn(_NOTICE, output)
        self.assertNotIn(_PAIR, output)
        self.assertNotIn(_RECORD_LINE, record)


if __name__ == "__main__":
    unittest.main()
