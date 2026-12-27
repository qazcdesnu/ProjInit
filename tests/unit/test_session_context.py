"""Tests for the session start context.

@doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내
@doc: knowledge/semantic/design/LongRun.md#9-맥락-인계-m17-t3
"""

import contextlib
import io
import subprocess
import unittest
from unittest import mock

from tests.support import RepoTestCase
from projinit import lang, session_context
from projinit.config import load_project
from projinit.session_context import ensure_hooks_path, private_context, reference_context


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
        self.assertTrue(lines[1][0].startswith("로컬 자료: private/에 자료 1개가 있다. 커밋하지 않는 로컬 자료다. 읽어도 되지만 읽은 내용은 모델로 전송된다. 이 컴퓨터에만 있다."))
        self.assertEqual(lines[1][1:], ["- private/contract.pdf"])
        self.write("reference/notes.md", "x")
        code, output = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("목록에 없는 자료:\n- reference/notes.md\n\n로컬 자료:", output)

    def test_private_line_says_reading_sends_to_the_model_in_both_languages(self) -> None:
        self.write("private/contract.pdf", "x")
        self.write("localdata/app.db", "x")
        wanted = {
            "ko": "커밋하지 않는 로컬 자료다. 읽어도 되지만 읽은 내용은 모델로 전송된다.",
            "en": "It is local material that is not committed. You may read it, but what you read is sent to the model.",
        }
        for language, sentence in wanted.items():
            with self.subTest(language=language), lang.using(language):
                # Reading the settings makes their language the current one.
                self.write("projinit.toml", f'[projinit]\nlanguage = "{language}"\n')
                text = private_context(load_project(self.root))
                self.assertIn(sentence, text.splitlines()[0])
                code, output = self.run_main()
                self.assertEqual(code, 0)
                self.assertIn(sentence, output)
                self.assertNotIn("localdata/app.db", output)

    def test_config_error_still_exits_zero(self) -> None:
        self.write("projinit.toml", "not toml [")
        self.write("reference/notes.md", "x")
        self.assertEqual(self.run_main(), (0, ""))


class HandoffInContextTest(RepoTestCase):
    """@doc: knowledge/semantic/design/LongRun.md#92-세션-시작-안내에-넣기"""

    def output(self) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(session_context.main(["--root", str(self.root)]), 0)
        return out.getvalue()

    def setUp(self) -> None:
        super().setUp()
        self.write("reference/notes.md", "x")

    def test_comes_before_the_materials_only_while_work_is_under_way(self) -> None:
        self.write("knowledge/episodic/Ongoing.md", "# 진행 중\n\n없음\n")
        self.assertTrue(self.output().startswith("참고 자료:"))
        self.write("knowledge/episodic/Ongoing.md", "# 진행 중\n\n## M0-T1 첫\n\n- 시작일: 2026-12-10\n")
        output = self.output()
        self.assertTrue(output.startswith("맥락 인계"))
        self.assertIn("- 진행 중: M0-T1 첫\n\n참고 자료:", output)

    def test_a_failing_handoff_keeps_the_other_parts(self) -> None:
        self.write("knowledge/episodic/Ongoing.md", "").write_bytes(b"\xff")
        self.assertTrue(self.output().startswith("참고 자료:"))


class HooksPathTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내"""

    def hooks_path(self) -> str:
        return subprocess.run(["git", "-C", str(self.root), "config", "--get", "core.hooksPath"], capture_output=True, encoding="utf-8").stdout.strip()

    def test_sets_an_unset_hooks_path_in_a_fresh_clone(self) -> None:
        self.assertEqual(ensure_hooks_path(self.root), "")
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.assertEqual(ensure_hooks_path(self.root), "")
        self.write(".githooks/pre-commit", "#!/bin/sh\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(session_context.main(["--root", str(self.root)]), 0)
        self.assertIn("core.hooksPath가 비어 있어 .githooks로 설정했다", out.getvalue())
        self.assertEqual(self.hooks_path(), ".githooks")
        self.assertEqual(ensure_hooks_path(self.root), "")

    def test_keeps_another_hooks_path_and_subfolders(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write(".githooks/pre-commit", "#!/bin/sh\n")
        self.write("sub/.githooks/pre-commit", "#!/bin/sh\n")
        self.assertEqual(ensure_hooks_path(self.root / "sub"), "")
        self.assertEqual(self.hooks_path(), "")
        subprocess.run(["git", "-C", str(self.root), "config", "core.hooksPath", "other"], check=True)
        self.assertEqual(ensure_hooks_path(self.root), "")
        self.assertEqual(self.hooks_path(), "other")


if __name__ == "__main__":
    unittest.main()
