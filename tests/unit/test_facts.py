"""Tests for the facts list.

@doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
"""

from tests.support import RepoTestCase
from projinit.facts import check_fact_preservation, check_facts, parse_facts

_GOOD = """# 사실·결정 목록

- S1 선호: 유료 LLM을 쓰지 않는다
  - 등록일: 2026-11-01
  - 근거: E1
  - 상태: 유효
- S2 결정: 색인은 mem0를 쓴다
  - 등록일: 2026-11-01
  - 근거: [M1-T1](../episodic/Done.md)
  - 상태: 대체됨, S3
- S3 결정: 색인은 자체 색인을 쓴다
  - 등록일: 2026-11-02
  - 근거: E2, I4
  - 상태: 유효
"""

_KNOWN = {"E1", "E2", "M1-T1", "I4"}


class FactsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사"""

    def parse(self, text: str) -> list:
        path = self.write("knowledge/semantic/Facts.md", text)
        facts, problems = parse_facts(path)
        self.assertEqual(problems, [])
        return facts

    def messages(self, problems: list) -> list[str]:
        return [problem.message for problem in problems]

    def test_good_list_passes(self) -> None:
        facts = self.parse(_GOOD)
        self.assertEqual([(fact.id, fact.kind, fact.fields["상태"]) for fact in facts], [("S1", "선호", "유효"), ("S2", "결정", "대체됨, S3"), ("S3", "결정", "유효")])
        self.assertEqual(check_facts(facts, _KNOWN), [])

    def test_reports_line_format_and_numbering(self) -> None:
        path = self.write("knowledge/semantic/Facts.md", "- S1 결정 내용만\n- S2 사실: a\n- S4 사실: b\n")
        self.assertEqual(
            self.messages(parse_facts(path)[1]),
            ["사실·결정 항목 줄 형식 오류: '- S<n> <종류>: <내용>'이어야 함", "사실·결정 항목 번호 차례 오류: S1이어야 함", "사실·결정 항목 번호 차례 오류: S2이어야 함"],
        )

    def test_reports_bad_fields(self) -> None:
        facts = self.parse(
            "- S1 소문: a\n  - 등록일: 어제\n  - 근거: 회의\n  - 상태: 유효\n"
            "- S2 선호: b\n  - 등록일: 2026-11-01\n  - 근거: M1-T1, I9\n  - 상태: 폐기\n"
            "- S3 선호: c\n  - 등록일: 2026-11-01\n  - 근거: M1-T1\n  - 상태: 대체됨, S2\n"
            "- S4 사실: d\n"
        )
        self.assertEqual(
            self.messages(check_facts(facts, _KNOWN)),
            [
                "S1: 모르는 종류: 소문 (결정, 사실, 선호 중 하나)",
                "S1: 날짜 형식 오류: 어제",
                "S1: 근거에 작업·사건·검토 항목 ID가 없음",
                "S2: 근거에 없는 ID: I9",
                "S2: 선호의 근거에 사건 ID(E<n>)가 없음",
                "S2: 상태 형식 오류: '유효'나 '대체됨, S<m>'이어야 함",
                "S3: 선호의 근거에 사건 ID(E<n>)가 없음",
                "S3: 대체한 항목 S2이(가) 없거나 이 항목보다 앞임",
                "S4: '등록일' 필드 없음",
                "S4: '근거' 필드 없음",
                "S4: '상태' 필드 없음",
            ],
        )

    def test_only_the_state_may_change_and_only_forward(self) -> None:
        old = _GOOD
        new = (
            _GOOD.replace("  - 근거: E2, I4\n  - 상태: 유효\n", "  - 근거: E2, I4\n  - 상태: 대체됨, S4\n")
            .replace("색인은 mem0를 쓴다", "색인은 Qdrant를 쓴다")
            + "- S4 결정: 색인은 txtai를 쓴다\n  - 등록일: 2026-11-03\n  - 근거: E2\n  - 상태: 유효\n"
        )
        facts = self.parse(new)
        path = facts[0].path
        self.assertEqual(
            self.messages(check_fact_preservation(facts, path, old)),
            ["S2: 상태가 아닌 줄이 바뀌거나 지워짐 1개, 예: - S2 결정: 색인은 mem0를 쓴다"],
        )
        reverted = self.parse(_GOOD.replace("  - 상태: 대체됨, S3\n", "  - 상태: 유효\n"))
        self.assertEqual(
            self.messages(check_fact_preservation(reverted, path, old)),
            ["S2: 상태는 '유효'에서 '대체됨, S<m>'으로만 바뀔 수 있음(대체됨, S3 → 유효)"],
        )
        self.assertEqual(self.messages(check_fact_preservation(self.parse("# 빈 목록\n"), path, old))[0], "S1: 마지막 커밋에 있던 항목이 사라짐")

    def test_link_targets_may_change(self) -> None:
        facts = self.parse(_GOOD.replace("../episodic/Done.md", "../episodic/Done-M1.md"))
        self.assertEqual(check_fact_preservation(facts, facts[0].path, _GOOD), [])


class FactCitationTest(FactsTest):
    """@doc: knowledge/semantic/design/Trace.md#61-semantic-lint"""

    def test_reports_design_documents_citing_a_replaced_decision(self) -> None:
        from projinit.config import load_project
        from projinit.facts import check_fact_citations

        facts = self.parse(_GOOD)
        self.write("knowledge/semantic/design/Index.md", "# 색인\n\n색인은 S2대로 mem0다. S3도 본다.\n\n옛 결정 `S2`는 일부러 적는다.\n\n```\nS2\n```\n")
        self.write("knowledge/procedural/Rule.md", "# 규칙\n\nAWS S3에 올린다.\n")
        self.write("knowledge/episodic/Done.md", "# 완료\n\nS2를 정했다.\n")
        problems = check_fact_citations(load_project(self.root), facts)
        self.assertEqual([(problem.path.name, problem.line) for problem in problems], [("Index.md", 3)])
        self.assertIn("대체된 결정 S2을 인용함(대체: S3)", problems[0].message)
