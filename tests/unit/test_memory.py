"""Tests for the memory search.

@doc: knowledge/semantic/design/Checkers.md#18-기억-검색
"""

import io
from contextlib import redirect_stdout

from tests.support import RepoTestCase
from projinit.config import load_project
from projinit.init import init_project
from projinit.memory import collect_units, format_hit, main, search

FACTS = """# 사실·결정 목록

머리말.

- S1 결정: 검색 색인은 임베딩을 쓴다
  - 등록일: 2026-12-01
  - 근거: M1-T1
  - 상태: 대체됨, S2
- S2 결정: 검색 색인은 역색인으로 한다
  - 등록일: 2026-12-15
  - 근거: M1-T1
  - 상태: 유효
"""

EVENTS = """# 사건 기록 M1

- E1 사용자 결정: 역색인 검색으로 바꾸기로 했다
  - 날짜: 2026-12-15
  - 작업: M1-T1
  - 주체: 사용자 → 리드
"""

DONE = """# 완료

## M1-T1 검색 만들기

- 시작일: 2026-12-10
- 완료일: 2026-12-15

### 계획
- 색인을 만든다.

### 결과
- blackboard 구조와 관계없다.
"""

DESIGN = """# 설계

머리말.

## 1. 검색

본문.

```md
## 코드 블록 속 제목
```

## 2. 팀

blackboard 구조.
"""


class MemorySearchTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#18-기억-검색"""

    def setUp(self) -> None:
        super().setUp()
        init_project(self.root, "git@github.com:me/demo.git")
        self.write("knowledge/semantic/Facts.md", FACTS)
        self.write("knowledge/episodic/Events-M1.md", EVENTS)
        self.write("knowledge/episodic/Done.md", DONE)
        self.write("knowledge/semantic/design/Search.md", DESIGN)
        self.write("knowledge/procedural/Extra.md", "# 규칙\n\n## 1. 역색인\n")
        self.units = collect_units(load_project(self.root))

    def ids(self, path: str) -> list[tuple[str, int, str]]:
        return [(unit.id, unit.line, unit.date) for unit in self.units if unit.path == self.root / path]

    def test_splits_facts_events_records_and_sections(self) -> None:
        self.assertEqual(self.ids("knowledge/semantic/Facts.md"), [("S1", 5, "2026-12-01"), ("S2", 9, "2026-12-15")])
        self.assertEqual(self.ids("knowledge/episodic/Events-M1.md"), [("E1", 3, "2026-12-15")])
        self.assertEqual(
            self.ids("knowledge/episodic/Done.md"),
            [("M1-T1", 3, "2026-12-15"), ("M1-T1 계획", 8, "2026-12-15"), ("M1-T1 결과", 11, "2026-12-15")],
        )
        self.assertEqual(
            self.ids("knowledge/semantic/design/Search.md"), [("설계", 1, ""), ("1. 검색", 5, ""), ("2. 팀", 13, "")]
        )
        self.assertEqual({unit.kind for unit in self.units}, {"semantic", "episodic"})
        self.assertFalse([unit for unit in self.units if "procedural" in unit.path.parts])

    def test_prefix_match_finds_words_with_particles(self) -> None:
        hits = search(self.units, "역색인", kind="semantic")
        self.assertEqual([unit.id for unit, _ in hits], ["S2"])
        self.assertIn("[역색인으로]", hits[0][1])

    def test_replaced_facts_are_hidden_unless_asked(self) -> None:
        self.assertEqual([unit.id for unit, _ in search(self.units, "임베딩")], [])
        self.assertEqual([unit.id for unit, _ in search(self.units, "임베딩", include_replaced=True)], ["S1"])

    def test_kind_filter_ranking_and_limit(self) -> None:
        self.assertEqual([unit.id for unit, _ in search(self.units, "blackboard", kind="episodic")], ["M1-T1 결과"])
        hits = search(self.units, "역색인 검색 바꾸기")
        self.assertEqual(hits[0][0].id, "E1")
        self.assertEqual(len(search(self.units, "역색인 검색", limit=1)), 1)
        self.assertEqual(search(self.units, "  --  "), [])

    def test_format_and_command(self) -> None:
        unit, snippet = search(self.units, "역색인", kind="semantic")[0]
        self.assertEqual(
            format_hit(unit, snippet, self.root).splitlines()[0], "knowledge/semantic/Facts.md:9 S2 [semantic] 2026-12-15"
        )
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["search", "blackboard", "--kind", "semantic", "--root", str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("knowledge/semantic/design/Search.md:13 2. 팀 [semantic]", output.getvalue())
        output = io.StringIO()
        with redirect_stdout(output):
            main(["search", "없는말", "--root", str(self.root)])
        self.assertIn("맞는 결과 없음", output.getvalue())
