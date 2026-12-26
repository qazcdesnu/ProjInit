"""Shared fixtures for tests that build a throwaway repository.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import tempfile
import unittest
from pathlib import Path

from projinit import lang


class RepoTestCase(unittest.TestCase):
    """A test case with a fresh temporary repository root per test.

    @doc: knowledge/semantic/design/Checkers.md#5-테스트
    """

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        # Reading the settings of a project changes the current language; each test starts from the fixed one.
        lang.use(None)
        self.addCleanup(lang.use, None)

    def write(self, relative: str, text: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path
