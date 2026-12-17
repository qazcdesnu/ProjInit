"""Recall of memory search on this repository's own knowledge folder.

@doc: knowledge/semantic/design/Trace.md#7-기억-회수-m16-t6
"""

import json
import unittest
from pathlib import Path

from projinit.config import load_project
from projinit.memory import collect_units, korean_stem, search

_ROOT = Path(__file__).resolve().parents[2]
# The first measured value (M16-T6); the search must not fall below it.
_BASELINE = 27


def _recall_at(limit: int) -> tuple[int, int, list[str]]:
    """Return (questions answered in the top results, questions, missed questions)."""
    units = collect_units(load_project(_ROOT))
    questions = json.loads((_ROOT / "tests/fixtures/recall/questions.json").read_text(encoding="utf-8"))
    missed = []
    for item in questions:
        found = [unit.id for unit, _ in search(units, item["q"], limit=limit)]
        if not any(found_id.startswith(wanted) for found_id in found for wanted in item["ids"]):
            missed.append(item["q"])
    return len(questions) - len(missed), len(questions), missed


class RecallTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Trace.md#7-기억-회수-m16-t6"""

    def test_recall_at_five_stays_at_or_above_the_first_value(self) -> None:
        answered, total, missed = _recall_at(5)
        self.assertEqual(total, 30)
        self.assertGreaterEqual(answered, _BASELINE, missed)

    def test_korean_stem(self) -> None:
        self.assertEqual(korean_stem("설계를"), "설계")
        self.assertEqual(korean_stem("기본값은"), "기본값")
        self.assertEqual(korean_stem("켜기인가"), "켜기")
        self.assertEqual(korean_stem("손으로"), "손으로")
        self.assertEqual(korean_stem("hooks"), "hooks")


if __name__ == "__main__":
    unittest.main()
