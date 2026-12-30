"""Tests for managed files, base copies and upgrade questions.

@doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

from tests.support import RepoTestCase
from projinit import lang
from projinit.config import load_project
from projinit.init import MERGE, QUESTION, WRITE, FileAction, init_project, refresh_actions
from projinit.managed import BASE_DIR, add_questions, has_conflict_markers, is_fixed, merge_texts, Question, read_base, read_questions, written_by_projinit

_RULE = "knowledge/procedural/CodeRule.md"


class ManagedTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본"""

    _base: Path
    _new: str
    _old: str

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        holder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(holder.cleanup)
        base = Path(holder.name).resolve() / "base"
        base.mkdir()
        before_lang = lang._current
        try:
            init_project(base, "git@github.com:me/demo.git")
        finally:
            lang.use(before_lang)
        cls._base = base
        cls._new = (base / _RULE).read_text(encoding="utf-8")
        first = cls._new.splitlines()[0]
        cls._old = cls._new.replace(first, first + " (옛 판)", 1)

    def setUp(self) -> None:
        super().setUp()
        shutil.copytree(self._base, self.root, dirs_exist_ok=True, symlinks=True)
        self.new = self._new
        self.old = self._old

    def as_old_version(self, user: str) -> None:
        """Make the rule look as if an older template wrote it and the user then changed it."""
        self.write(f"{BASE_DIR}/{_RULE}", self.old)
        self.write(_RULE, user)

    def refresh(self) -> list[FileAction]:
        return refresh_actions(load_project(self.root))

    def test_init_writes_base_copies(self) -> None:
        self.assertEqual(read_base(self.root, _RULE), self.new)
        self.assertIsNone(read_base(self.root, "knowledge/prospective/Roadmap.md"))

    def test_fixed_files(self) -> None:
        self.assertTrue(is_fixed(".githooks/pre-commit"))
        self.assertTrue(is_fixed(".claude/agents/worker-1.md"))
        self.assertFalse(is_fixed(_RULE))
        self.assertFalse(is_fixed(".claude/settings.json"))

    def test_unchanged_old_file_is_rewritten(self) -> None:
        self.as_old_version(self.old)
        self.assertIn(FileAction(WRITE, _RULE), self.refresh())
        self.assertEqual((self.root / _RULE).read_text(encoding="utf-8"), self.new)

    def test_user_change_is_merged_onto_the_new_template(self) -> None:
        self.as_old_version(self.old + "\n사용자가 더한 줄.\n")
        self.assertIn(FileAction(MERGE, _RULE), self.refresh())
        self.assertEqual((self.root / _RULE).read_text(encoding="utf-8"), self.new + "\n사용자가 더한 줄.\n")
        self.assertEqual(read_base(self.root, _RULE), self.new)
        self.assertEqual(read_questions(self.root), [])

    def test_conflicting_change_leaves_markers_and_a_question(self) -> None:
        first = self.new.splitlines()[0]
        self.as_old_version(self.new.replace(first, "# 사용자가 바꾼 제목", 1))
        self.assertIn(FileAction(QUESTION, _RULE), self.refresh())
        self.assertTrue(has_conflict_markers((self.root / _RULE).read_text(encoding="utf-8")))
        self.assertEqual([question.kind for _, question in read_questions(self.root)], ["충돌"])

    def test_changed_fixed_file_is_kept_with_a_question(self) -> None:
        self.write(".githooks/pre-commit", "#!/bin/sh\n# 손으로 고침\n")
        self.write(f"{BASE_DIR}/.githooks/pre-commit", "#!/bin/sh\n# 옛 판\n")
        self.assertIn(FileAction(QUESTION, ".githooks/pre-commit"), self.refresh())
        self.assertEqual((self.root / ".githooks/pre-commit").read_text(encoding="utf-8"), "#!/bin/sh\n# 손으로 고침\n")
        self.assertEqual([question.kind for _, question in read_questions(self.root)], ["고친 고정 파일"])

    def test_file_without_base_is_rewritten_only_when_committed(self) -> None:
        shutil.rmtree(self.root / ".projinit")
        self.write(_RULE, self.old)
        self.assertEqual([question.kind for _, question in read_questions(self.root)], [])
        self.assertIn(FileAction(QUESTION, _RULE), self.refresh())
        self.assertEqual([question.kind for _, question in read_questions(self.root)], ["출처 모름"])
        self.assertFalse(written_by_projinit(self.root, _RULE, False))

    def test_origin_from_history(self) -> None:
        git = ["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null"]
        subprocess.run([*git, "add", "-A"], check=True)
        subprocess.run([*git, "commit", "-q", "-m", "init"], check=True)
        self.assertTrue(written_by_projinit(self.root, _RULE, True))
        # A checkout on Windows turns the line ends of the same file into CRLF.
        (self.root / _RULE).write_bytes(self.new.replace("\n", "\r\n").encode("utf-8"))
        self.assertTrue(written_by_projinit(self.root, _RULE, True))
        self.write(_RULE, self.old)
        subprocess.run([*git, "commit", "-qam", "손으로"], check=True)
        self.assertTrue(written_by_projinit(self.root, _RULE, False))
        self.assertFalse(written_by_projinit(self.root, _RULE, True))

    def test_json_merge_that_breaks_json_is_a_conflict(self) -> None:
        base = '{\n  "a": 1\n}\n'
        merged, conflict = merge_texts('{\n  "a": 1,\n  "b": 2\n}\n', base, '{\n  "a": 1\n}\n// 새 줄\n', "x.json")
        self.assertTrue(conflict)
        merged, conflict = merge_texts("가\n나\n", "가\n", "가\n", "x.md")
        self.assertEqual((merged, conflict), ("가\n나\n", False))

    def test_questions_replace_older_ones_for_the_same_path(self) -> None:
        add_questions(self.root, [Question("a.md", "충돌", "고를 것: 하나")])
        add_questions(self.root, [Question("a.md", "출처 모름", "고를 것: 둘"), Question("b.md", "충돌", "고를 것: 셋")])
        self.assertEqual([(q.path, q.kind) for _, q in read_questions(self.root)], [("a.md", "출처 모름"), ("b.md", "충돌")])
