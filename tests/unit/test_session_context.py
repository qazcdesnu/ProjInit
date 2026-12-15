"""Tests for the session start context.

@doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내
"""

import contextlib
import io
import unittest
from unittest import mock

from tests.support import RepoTestCase
from projinit import session_context
from projinit.config import load_project
from projinit.session_context import private_context, reference_context


class ReferenceContextTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내"""

    def run_main(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = session_context.main(["--root", str(self.root)])
        return code, out.getvalue()

    def test_empty_without_materials(self) -> None:
        self.assertEqual(reference_context(load_project(self.root)), "")
        self.assertEqual(self.run_main(), (0, ""))

    def test_without_list_document(self) -> None:
        self.write("reference/notes.md", "# n\n")
        lines = reference_context(load_project(self.root)).splitlines()
        self.assertTrue(lines[0].startswith("참고 자료: reference/에 자료 1개가 있다."))
        self.assertEqual(lines[1:], ["목록 문서 knowledge/semantic/Reference.md 없음.", "목록에 없는 자료:", "- reference/notes.md"])

    def test_list_items_and_unlisted(self) -> None:
        self.write("reference/api.pdf", "x")
        self.write("reference/notes.md", "x")
        self.write(
            "knowledge/semantic/Reference.md",
            "# R\n\n- [API](../../reference/api.pdf): 결제 API. 쓰는 곳: 결제.\n\n```markdown\n- 예시 줄\n```\n",
        )
        lines = reference_context(load_project(self.root)).splitlines()
        self.assertEqual(
            lines[1:],
            [
                "목록 문서 knowledge/semantic/Reference.md의 항목:",
                "- [API](../../reference/api.pdf): 결제 API. 쓰는 곳: 결제.",
                "목록에 없는 자료:",
                "- reference/notes.md",
            ],
        )

    def test_caps_long_lists(self) -> None:
        for number in range(3):
            self.write(f"reference/{number}.txt", "x")
        with mock.patch.object(session_context, "MAX_ITEMS", 2):
            lines = reference_context(load_project(self.root)).splitlines()
        self.assertEqual(lines[-3:], ["- reference/0.txt", "- reference/1.txt", "- … 외 1개"])

    def test_private_files(self) -> None:
        self.write("private/contract.pdf", "x")
        lines = reference_context(load_project(self.root)), private_context(load_project(self.root)).splitlines()
        self.assertEqual(lines[0], "")
        self.assertTrue(lines[1][0].startswith("로컬 자료: private/에 자료 1개가 있다. 이 컴퓨터에만 있다."))
        self.assertEqual(lines[1][1:], ["- private/contract.pdf"])
        self.write("reference/notes.md", "x")
        code, output = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("목록에 없는 자료:\n- reference/notes.md\n\n로컬 자료:", output)

    def test_config_error_still_exits_zero(self) -> None:
        self.write("projinit.toml", "not toml [")
        self.write("reference/notes.md", "x")
        self.assertEqual(self.run_main(), (0, ""))


if __name__ == "__main__":
    unittest.main()
