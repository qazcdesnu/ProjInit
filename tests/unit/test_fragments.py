"""Tests of the record fragments (fragments.py).

@doc: knowledge/semantic/design/Orca.md#6-테스트
"""

import subprocess
import unittest
from pathlib import Path
from unittest import mock

from projinit.config import Project, load_project
from projinit.fragments import (
    Fragment,
    FragmentError,
    fragment_path,
    is_linked_worktree,
    list_fragments,
    parse_fragment,
    read_fragment,
    uses_fragments,
    write_fragment,
)
from projinit.lang import ko
from tests.support import RepoTestCase

IN_PROGRESS, FINISHED = ko.WORDS.running, ko.WORDS.done

_BLOCK = (
    "## M2-T3 결제 API 오류 처리",
    "",
    "- 시작일: 2026-12-18",
    "- 근거 문서: [설계](../semantic/design/Pay.md#1-오류), [완료](Done.md), [밖](https://example.com/a)",
    "",
    "### 계획",
    "- `[예시](Done.md)`는 그대로 두고 [`코드`](../../src/a.py#f)는 바꾼다.",
    "",
    "```markdown",
    "## 제목처럼 보이는 줄",
    "[예시](Done.md)",
    "```",
)


class LinkedWorktreeTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Orca.md#6-테스트"""

    def git(self, *args: str) -> None:
        identity = ("-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null")
        subprocess.run(["git", "-C", str(self.main), *identity, *args], check=True, capture_output=True)

    def setUp(self) -> None:
        super().setUp()
        self.main, self.linked = self.root / "main", self.root / "linked"
        self.main.mkdir()
        self.git("init", "-q")
        self.write("main/projinit.toml", "[integrations.orca]\nenabled = true\n")
        self.write("main/sub/a.txt", "a\n")
        self.git("add", ".")
        self.git("commit", "-qm", "x")
        self.git("worktree", "add", "-q", str(self.linked))

    def test_only_the_added_worktree_is_linked(self) -> None:
        self.assertFalse(is_linked_worktree(self.main))
        self.assertFalse(is_linked_worktree(self.main / "sub"))
        self.assertTrue(is_linked_worktree(self.linked))
        self.assertTrue(is_linked_worktree(self.linked / "sub"))

    def test_no_repository_or_no_git_is_not_linked(self) -> None:
        self.assertFalse(is_linked_worktree(self.root))
        with mock.patch("projinit.fragments.subprocess.run", side_effect=FileNotFoundError()):
            self.assertFalse(is_linked_worktree(self.linked))

    def test_fragments_need_the_setting_and_a_linked_worktree(self) -> None:
        self.assertTrue(uses_fragments(load_project(self.linked)))
        self.assertFalse(uses_fragments(load_project(self.main)))
        self.write("linked/projinit.toml", "")
        self.assertFalse(uses_fragments(load_project(self.linked)))


class FragmentTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Orca.md#6-테스트"""

    def project(self) -> Project:
        return load_project(self.root)

    def test_written_fragment_reads_back_the_same(self) -> None:
        for state in (IN_PROGRESS, FINISHED):
            fragment = Fragment("M2-T3", state, _BLOCK)
            path = write_fragment(self.project(), fragment)
            self.assertEqual(path, self.root / "knowledge/episodic/tasks/M2-T3.md")
            self.assertEqual(read_fragment(self.project(), "M2-T3"), fragment)

    def test_file_has_the_state_first_and_links_for_its_folder(self) -> None:
        text = write_fragment(self.project(), Fragment("M2-T3", IN_PROGRESS, _BLOCK)).read_text(encoding="utf-8")
        self.assertIn("## M2-T3 결제 API 오류 처리\n\n- 상태: 진행\n- 시작일: 2026-12-18\n", text)
        self.assertIn("[설계](../../semantic/design/Pay.md#1-오류), [완료](../Done.md), [밖](https://example.com/a)", text)
        self.assertIn("`[예시](Done.md)`는", text)
        self.assertIn("[`코드`](../../../src/a.py#f)", text)
        self.assertIn("\n[예시](Done.md)\n", text)

    def test_missing_fragment_is_none(self) -> None:
        self.assertIsNone(read_fragment(self.project(), "M2-T3"))
        self.assertEqual(list_fragments(self.project()), ([], []))

    def test_list_is_in_work_id_order_and_reports_bad_files(self) -> None:
        for work_id in ("I2", "M1-T10", "M1-T2"):
            write_fragment(self.project(), Fragment(work_id, IN_PROGRESS, (f"## {work_id} 일", "", "- 시작일: 2026-12-18")))
        self.write("knowledge/episodic/tasks/note.md", "# 메모\n")
        fragments, problems = list_fragments(self.project())
        self.assertEqual([fragment.id for fragment in fragments], ["M1-T2", "M1-T10", "I2"])
        self.assertEqual([problem.path.name for problem in problems], ["note.md"])

    def test_malformed_fragments_are_refused(self) -> None:
        path = fragment_path(self.project(), "M2-T3")
        for text in (
            "# 조각\n",
            "## M2-T4 다른 작업\n\n- 상태: 진행\n",
            "## M2-T3 일\n\n- 시작일: 2026-12-18\n- 상태: 진행\n",
            "## M2-T3 일\n\n- 상태: 멈춤\n",
            "## M2-T3 일\n",
            "## M2-T3 일\n\n- 상태: 진행\n\n## M2-T4 일\n",
        ):
            with self.subTest(text=text):
                fragment, problems = parse_fragment(path, text)
                self.assertIsNone(fragment)
                self.assertEqual(len(problems), 1)
                self.write("knowledge/episodic/tasks/M2-T3.md", text)
                with self.assertRaises(FragmentError):
                    read_fragment(self.project(), "M2-T3")

    def test_bad_fragment_is_not_written(self) -> None:
        for fragment in (
            Fragment("M2-T3", "멈춤", _BLOCK),
            Fragment("M2-T4", IN_PROGRESS, _BLOCK),
            Fragment("M2-T3", IN_PROGRESS, ()),
            Fragment("../M2-T3", IN_PROGRESS, _BLOCK),
        ):
            with self.subTest(fragment=fragment), self.assertRaises(FragmentError):
                write_fragment(self.project(), fragment)
        self.assertFalse(Path(self.root / "knowledge").exists())


if __name__ == "__main__":
    unittest.main()
