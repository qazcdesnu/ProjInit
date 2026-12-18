"""Tests for the document link checker.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import unittest

from tests.support import RepoTestCase
from projinit.check_docs import check_claude_import, check_entry, check_entry_format, check_links, find_orphans
from projinit.config import load_project


class CheckDocsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("AGENTS.md", "# C\n\n[index](knowledge/index.md)\n")
        self.write("CLAUDE.md", "# CLAUDE.md\n\n@AGENTS.md\n")
        self.write("knowledge/index.md", "# Index\n\n[rule](semantic/Rule.md#1-intro)\n")
        self.write("knowledge/semantic/Rule.md", "# Rule\n\n## 1. Intro\n\n[back](../index.md)\n")

    def test_clean_repository_passes(self) -> None:
        self.assertEqual(check_links(load_project(self.root)) + check_entry(load_project(self.root)) + find_orphans(load_project(self.root)), [])

    def test_reports_missing_file_and_anchor(self) -> None:
        self.write("knowledge/semantic/Rule.md", "# Rule\n\n## 1. Intro\n\n[gone](Gone.md) [bad](../index.md#nope)\n")
        messages = [problem.message for problem in check_links(load_project(self.root))]
        self.assertEqual(messages, ["링크 대상 없음: Gone.md", "앵커 없음: ../index.md#nope"])

    def test_skips_external_and_code_links(self) -> None:
        self.write("knowledge/semantic/Rule.md", "# Rule\n\n## 1. Intro\n\n[w](https://x.y) [c](../missing.py#f)\n")
        self.assertEqual(check_links(load_project(self.root)), [])

    def test_readme_links_are_checked(self) -> None:
        self.write("README.md", "# R\n\n[규칙](knowledge/semantic/Rule.md#1-intro) [없음](knowledge/semantic/Gone.md)\n")
        self.assertEqual([problem.message for problem in check_links(load_project(self.root))], ["링크 대상 없음: knowledge/semantic/Gone.md"])

    def test_reference_docs_are_checked_only_for_links_out_of_the_materials(self) -> None:
        self.write(
            "reference/study/note.md",
            "# N\n\n[규칙](../../knowledge/semantic/Rule.md#1-intro) [옛](../../docs/Rule.md) [앵커](../../knowledge/semantic/Rule.md#9) [자료](missing.md)\n",
        )
        self.assertEqual(
            [problem.message for problem in check_links(load_project(self.root))],
            ["링크 대상 없음: ../../docs/Rule.md", "앵커 없음: ../../knowledge/semantic/Rule.md#9"],
        )
        self.assertEqual(find_orphans(load_project(self.root)), [])

    def test_checks_that_code_files_in_material_folders_exist(self) -> None:
        self.write("legacy/old/app.py", "x\n")
        self.write("knowledge/semantic/Rule.md", "# Rule\n\n## 1. Intro\n\n[a](../../legacy/old/app.py#run) [b](../../legacy/old/gone.py) [c](../../src/gone.py)\n")
        self.assertEqual([problem.message for problem in check_links(load_project(self.root))], ["링크 대상 없음: ../../legacy/old/gone.py"])

    def test_reports_links_into_the_private_folder(self) -> None:
        self.write("private/contract.pdf", "x")
        self.write(
            "knowledge/semantic/Rule.md",
            '# Rule\n\n## 1. Intro\n\n[a](../../private/contract.pdf) [b](../../private/gone.md "선택") [c](../../private/) [d](../../private/x.py#f) `private/contract.pdf`\n',
        )
        messages = [problem.message for problem in check_links(load_project(self.root))]
        self.assertEqual(
            messages,
            [
                f"로컬 자료로 링크할 수 없음: {target}. 경로는 인라인 코드로 적는다"
                for target in ("../../private/contract.pdf", "../../private/gone.md", "../../private/", "../../private/x.py#f")
            ],
        )

    def test_reports_links_whose_case_differs(self) -> None:
        self.write("src/App.py", "x = 1\n")
        self.write("knowledge/semantic/Rule.md", "# Rule\n\n## 1. Intro\n\n[i](../INDEX.md) [c](../../src/app.py#x) [ok](../index.md)\n")
        messages = [problem.message for problem in check_links(load_project(self.root))]
        if (self.root / "knowledge/INDEX.md").exists():
            self.assertEqual(
                messages,
                ["링크 대상의 대소문자가 다름: ../INDEX.md (실제: knowledge/index.md)", "링크 대상의 대소문자가 다름: ../../src/app.py#x (실제: src/App.py)"],
            )
        else:
            self.assertEqual(messages, ["링크 대상 없음: ../INDEX.md"])

    def test_claude_file_must_import_the_entry(self) -> None:
        project = load_project(self.root)
        self.assertEqual(check_claude_import(project), [])
        self.write("CLAUDE.md", "# CLAUDE.md\n\n규칙을 여기에 둠\n")
        self.assertEqual([problem.message for problem in check_claude_import(project)], ["진입 문서를 가져오는 줄 없음: @AGENTS.md"])
        self.write("CLAUDE.md", "# CLAUDE.md\n\n```\n@AGENTS.md\n```\n")
        self.assertEqual(len(check_claude_import(project)), 1)
        (self.root / "CLAUDE.md").unlink()
        self.assertEqual([problem.message for problem in check_claude_import(project)], ["CLAUDE.md 없음"])
        self.write("projinit.toml", '[projinit]\nagents = ["codex"]\n')
        self.assertEqual(check_claude_import(load_project(self.root)), [])

    def test_optional_link_may_have_no_target(self) -> None:
        self.write("knowledge/semantic/Rule.md", '# Rule\n\n## 1. Intro\n\n[R](../../README.md "선택") [S](Gone.md "설명")\n')
        self.assertEqual([problem.message for problem in check_links(load_project(self.root))], ["링크 대상 없음: Gone.md"])

    def test_optional_link_is_checked_and_followed_when_its_target_exists(self) -> None:
        self.write("README.md", "# R\n")
        self.write("knowledge/semantic/Rule.md", '# Rule\n\n## 1. Intro\n\n[R](../../README.md#nope "선택")\n')
        project = load_project(self.root)
        self.assertEqual([problem.message for problem in check_links(project)], ["앵커 없음: ../../README.md#nope"])
        self.assertEqual(find_orphans(project), [])

    def test_reports_readme_unlinked_from_index(self) -> None:
        readme = self.write("README.md", "# R\n\n[규칙](knowledge/semantic/Rule.md)\n")
        self.assertEqual([problem.path for problem in find_orphans(load_project(self.root))], [readme])

    def test_readme_linked_from_index_is_not_an_orphan(self) -> None:
        self.write("README.md", "# R\n")
        self.write("knowledge/index.md", "# Index\n\n[rule](semantic/Rule.md#1-intro) [README](../README.md)\n")
        self.assertEqual(find_orphans(load_project(self.root)), [])

    def test_reports_orphan(self) -> None:
        orphan = self.write("knowledge/semantic/Orphan.md", "# Orphan\n\n[index](../index.md)\n")
        self.assertEqual([problem.path for problem in find_orphans(load_project(self.root))], [orphan])

    def test_record_fragments_are_not_orphans(self) -> None:
        """@doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태"""
        self.write("knowledge/episodic/tasks/M1-T1.md", "# M1-T1 작업 기록 조각\n\n[인덱스](../../index.md)\n")
        orphan = self.write("knowledge/episodic/tasks2/M1-T1.md", "# 다른 폴더\n")
        self.assertEqual([problem.path for problem in find_orphans(load_project(self.root))], [orphan])

    def test_reports_entry_without_index_link(self) -> None:
        self.write("AGENTS.md", "# C\n")
        self.assertEqual(len(check_entry(load_project(self.root))), 1)


class EntryFormatTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/index.md", "# Index\n")

    def problems(self, text: str) -> list[tuple[int, str]]:
        self.write("AGENTS.md", text)
        return [(problem.line, problem.message) for problem in check_entry_format(load_project(self.root))]

    def test_title_purpose_and_link_lists_pass(self) -> None:
        text = "# C\n\n이 문서는 루트다.\n여러 줄 문단.\n\n## 읽는 순서\n\n- [인덱스](knowledge/index.md)를 읽는다.\n"
        self.assertEqual(self.problems(text), [])

    def test_reports_code_blocks_and_inline_code(self) -> None:
        text = "# C\n\n목적.\n\n- [인덱스](knowledge/index.md)와 `uv run`\n\n```sh\nuv run x\n```\n"
        self.assertEqual(
            self.problems(text),
            [
                (5, "진입 문서에 인라인 코드를 쓸 수 없음"),
                (7, "진입 문서에 코드 블록을 쓸 수 없음"),
                (8, "진입 문서에 코드 블록을 쓸 수 없음"),
                (9, "진입 문서에 코드 블록을 쓸 수 없음"),
            ],
        )

    def test_reports_items_without_doc_links_and_extra_paragraphs(self) -> None:
        text = "# C\n\n목적.\n\n- 링크 없음\n- [밖](https://x.y)\n1. [번호](knowledge/index.md)\n\n둘째 문단.\n"
        messages = self.problems(text)
        self.assertEqual([line for line, _ in messages], [5, 6, 7, 9])

    def test_reports_missing_title(self) -> None:
        self.assertIn((1, "진입 문서는 '# ' 제목으로 시작해야 함"), self.problems("C\n\n- [i](knowledge/index.md)\n"))


if __name__ == "__main__":
    unittest.main()
