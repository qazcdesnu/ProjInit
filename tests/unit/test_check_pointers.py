"""Tests for the document-code pointer checker.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import io
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tests.support import RepoTestCase
from projinit.check_pointers import main
from projinit.code_index import SymbolRef, index_module

_DOC = "# A\n\n## 1. Spec\n\n[run](../../src/mod.py#Thing.run) [d](../../src/mod.py#_decorated)\n"
_MODULE = """'''Module.

@doc: knowledge/semantic/A.md#1-spec
'''

# @doc: knowledge/semantic/A.md
@staticmethod
def _decorated():
    pass


class Thing:
    '''@doc: knowledge/semantic/A.md'''

    def run(self):
        return 1
"""


class CheckPointersTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/semantic/A.md", _DOC)
        self.module = self.write("src/mod.py", _MODULE)

    def run_checker(self) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root)])
        return code, output.getvalue()

    def test_valid_bidirectional_pointers_pass(self) -> None:
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)

    def test_comment_pointer_attaches_to_decorated_symbol_below(self) -> None:
        index = index_module(self.module, self.root)
        owners = {pointer.symbol.qualname for pointer in index.doc_pointers}
        self.assertEqual(owners, {"", "_decorated", "Thing"})
        self.assertEqual(index.problems, [])

    def test_reports_missing_symbol(self) -> None:
        self.write("knowledge/semantic/A.md", _DOC.replace("Thing.run", "Thing.gone"))
        code, output = self.run_checker()
        self.assertEqual(code, 1)
        self.assertIn("구문 트리에 심볼 없음: ../../src/mod.py#Thing.gone", output)

    def test_reports_line_number_pointer(self) -> None:
        self.write("knowledge/semantic/A.md", _DOC.replace("#Thing.run", "#L3"))
        self.assertIn("줄 번호 포인터는 금지됨", self.run_checker()[1])

    def test_reports_unattached_comment_pointers(self) -> None:
        self.write("src/mod.py", _MODULE + "\nLIMIT = 3  # @doc: knowledge/semantic/A.md\n# @doc: knowledge/semantic/A.md\n")
        output = self.run_checker()[1]
        self.assertIn("코드와 같은 줄의 @doc 주석은 허용되지 않음", output)
        self.assertIn("@doc 주석 아래에 심볼 정의가 없음", output)

    def test_reports_missing_document_and_anchor(self) -> None:
        self.write("src/mod.py", _MODULE.replace("knowledge/semantic/A.md#1-spec", "knowledge/semantic/A.md#nope\n@doc: knowledge/semantic/Gone.md"))
        output = self.run_checker()[1]
        self.assertIn("앵커 없음: knowledge/semantic/A.md#nope", output)
        self.assertIn("근거 문서 없음: knowledge/semantic/Gone.md", output)

    def test_reports_document_path_whose_case_differs(self) -> None:
        self.write("src/mod.py", _MODULE.replace("@doc: knowledge/semantic/A.md#1-spec", "@doc: knowledge/semantic/a.md#1-spec"))
        output = self.run_checker()[1]
        if (self.root / "knowledge/semantic/a.md").exists():
            self.assertIn("근거 문서의 대소문자가 다름: knowledge/semantic/a.md (실제: knowledge/semantic/A.md)", output)
        else:
            self.assertIn("근거 문서 없음: knowledge/semantic/a.md", output)

    def test_reports_missing_coverage(self) -> None:
        self.write("src/bare.py", "def helper():\n    pass\n")
        output = self.run_checker()[1]
        self.assertIn("src/bare.py:1: 파일에 @doc 포인터 없음", output)
        self.assertIn("공개 심볼 helper에 @doc 포인터 없음", output)

    def test_reports_missing_back_pointers(self) -> None:
        self.write("knowledge/semantic/B.md", "# B\n\n[thing](../../src/mod.py#Thing)\n")
        self.write("src/other.py", "'''@doc: knowledge/semantic/A.md'''\n")
        output = self.run_checker()[1]
        self.assertIn("src/mod.py:12: 역방향 포인터 없음: knowledge/semantic/B.md:3이 src/mod.py#Thing을 가리킴. Thing에 @doc: knowledge/semantic/B.md#b를 단다", output)
        self.assertIn("src/other.py:1: 받아 주는 문서 포인터 없음: knowledge/semantic/A.md가 src/other.py 또는 관련 심볼을", output)

    def test_suggested_back_pointer_uses_the_section_of_the_link(self) -> None:
        self.write("knowledge/semantic/B.md", "# B\n\n## 1. Intro\n\n## 2. Files\n\n[mod](../../src/mod.py)\n")
        output = self.run_checker()[1]
        self.assertIn("src/mod.py:1: 역방향 포인터 없음: knowledge/semantic/B.md:7이 src/mod.py을 가리킴. 파일 머리에 @doc: knowledge/semantic/B.md#2-files를 단다", output)

    def test_document_pointer_problems_hold_back_code_side_checks(self) -> None:
        self.write("knowledge/semantic/B.md", "# B\n\n[gone](../../src/mod.py#Gone) [thing](../../src/mod.py#Thing)\n")
        self.write("src/bare.py", "def helper():\n    pass\n")
        code, output = self.run_checker()
        self.assertEqual(code, 1)
        self.assertIn("구문 트리에 심볼 없음: ../../src/mod.py#Gone", output)
        self.assertIn("문서→코드 포인터 문제 1건을 먼저 고친다", output)
        self.assertNotIn("역방향", output)
        self.assertNotIn("@doc 포인터 없음", output)

    def test_module_pointer_alone_does_not_back_a_symbol_pointer(self) -> None:
        self.write("knowledge/semantic/B.md", "# B\n\n[run](../../src/mod.py#Thing.run) [file](../../src/mod.py)\n")
        self.write("src/mod.py", _MODULE.replace("@doc: knowledge/semantic/A.md#1-spec", "@doc: knowledge/semantic/A.md#1-spec\n@doc: knowledge/semantic/B.md"))
        output = self.run_checker()[1]
        self.assertIn("src/mod.py:16: 역방향 포인터 없음: knowledge/semantic/B.md:3이 src/mod.py#Thing.run을 가리킴", output)
        self.assertNotIn("src/mod.py 또는", output)
        self.write("src/mod.py", _MODULE.replace("\'\'\'@doc: knowledge/semantic/A.md\'\'\'", "\'\'\'@doc: knowledge/semantic/A.md\n    @doc: knowledge/semantic/B.md\'\'\'"))
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)

    def test_code_links_into_material_folders_are_not_pointers(self) -> None:
        self.write("legacy/old/app.py", "def run():\n    pass\n")
        self.write("reference/sample.rs", "fn main() {}\n")
        self.write("knowledge/semantic/A.md", _DOC + "[예전](../../legacy/old/app.py#run) [예시](../../reference/sample.rs#gone)\n")
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)

    def test_non_python_repository_passes_and_reports(self) -> None:
        self.write("knowledge/semantic/A.md", "# A\n\n[parse](../../src/lib.rs#Parser.parse) [mod](../../src/lib.rs)\n")
        self.module.unlink()
        self.write(
            "src/lib.rs",
            "//! @doc: knowledge/semantic/A.md\n\n/// @doc: knowledge/semantic/A.md\npub struct Parser;\n\nimpl Parser {\n    fn parse() {}\n}\n",
        )
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)
        self.write("src/util.ts", "// @doc: knowledge/semantic/A.md\n\nexport function helper() {}\nfunction hidden() {}\n")
        output = self.run_checker()[1]
        self.assertIn("src/util.ts:3: 공개 심볼 helper에 @doc 포인터 없음", output)
        self.assertNotIn("hidden", output)


class ConfirmationTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/semantic/A.md", _DOC)
        self.write("knowledge/semantic/B.md", "# B\n\n## 1. Run\n\n[thing](../../src/mod.py#Thing)\n")
        self.write("src/mod.py", _MODULE.replace("'''@doc: knowledge/semantic/A.md'''", "'''@doc: knowledge/semantic/A.md\n    @doc: knowledge/semantic/B.md'''"))
        self.write("knowledge/episodic/Ongoing.md", "# 진행 중\n\n없음\n")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def run_checker(self) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root)])
        return code, output.getvalue()

    def test_committed_pointers_need_no_confirmation(self) -> None:
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)

    def test_document_pointer_that_followed_an_older_code_pointer_needs_confirmation(self) -> None:
        # The link to Thing.run is retargeted to Thing, which already named knowledge/semantic/A.md in HEAD.
        self.write("knowledge/semantic/A.md", _DOC.replace("#Thing.run", "#Thing"))
        code, output = self.run_checker()
        self.assertEqual(code, 1)
        self.assertIn("knowledge/semantic/A.md:5: 포인터 확인 필요: src/mod.py#Thing의 @doc이 이 문서 포인터보다 먼저 있었음", output)
        self.assertIn("`- 포인터 확인: knowledge/semantic/A.md → src/mod.py#Thing: <이유>`", output)
        self.write("knowledge/episodic/Ongoing.md", "# 진행 중\n\n- 포인터 확인: knowledge/semantic/A.md → src/mod.py#Thing:\n")
        self.assertEqual(self.run_checker()[0], 1)
        self.write("knowledge/episodic/Ongoing.md", "# 진행 중\n\n- 포인터 확인: knowledge/semantic/A.md → src/mod.py#Thing: 1절은 클래스 전체를 말한다\n")
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)

    def test_pointers_added_with_their_code_pointer_need_no_confirmation(self) -> None:
        self.write("knowledge/semantic/B.md", "# B\n\n## 1. Run\n\n[thing](../../src/mod.py#Thing) [extra](../../src/mod.py#extra)\n")
        self.write("src/mod.py", _MODULE.replace("'''@doc: knowledge/semantic/A.md'''", "'''@doc: knowledge/semantic/A.md\n    @doc: knowledge/semantic/B.md'''") + "\n\ndef extra():\n    '''@doc: knowledge/semantic/B.md'''\n")
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)

    def test_new_symbol_needs_no_confirmation(self) -> None:
        # Thing named knowledge/semantic/A.md in HEAD, but Thing.stop is new, so no code pointer could have led to it.
        module = (self.root / "src/mod.py").read_text(encoding="utf-8")
        self.write("src/mod.py", module + "\n    def stop(self):\n        pass\n")
        self.write("knowledge/semantic/A.md", _DOC.replace(" [d]", " [stop](../../src/mod.py#Thing.stop) [d]"))
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)

    def test_module_pointer_does_not_count_for_a_symbol(self) -> None:
        # Only the file header pointed to knowledge/semantic/C.md in HEAD, so the new pointer to Thing.run followed no code pointer.
        module = (self.root / "src/mod.py").read_text(encoding="utf-8").replace("@doc: knowledge/semantic/A.md#1-spec", "@doc: knowledge/semantic/A.md#1-spec\n@doc: knowledge/semantic/C.md")
        self.write("knowledge/semantic/C.md", "# C\n\n[mod](../../src/mod.py)\n")
        self.write("src/mod.py", module)
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "c")
        self.write("knowledge/semantic/C.md", "# C\n\n[mod](../../src/mod.py) [run](../../src/mod.py#Thing.run)\n")
        self.write("src/mod.py", module.replace("    def run(self):", "    def run(self):\n        '''@doc: knowledge/semantic/C.md'''"))
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)

    def test_skips_outside_git(self) -> None:
        self.git("update-ref", "-d", "HEAD")
        self.write("knowledge/semantic/A.md", _DOC.replace("#Thing.run", "#Thing"))
        code, output = self.run_checker()
        self.assertEqual(code, 0, output)


class StubTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/semantic/A.md", "# A\n\n[run](../../src/mod.rs#run)\n")
        self.write("knowledge/prospective/Roadmap.md", "# R\n\n## M0 a\n\n- [~] M0-T1 a\n- [x] M0-T2 b\n- [ ] M0-T3 c\n")
        self.write("knowledge/prospective/Issue.md", "# I\n\n- [~] I1 linked\n  - 연결 작업: M0-T2\n")

    def stub(self, task: str) -> str:
        self.write("src/mod.rs", f"//! @doc: knowledge/semantic/A.md\n\n/// @doc: knowledge/semantic/A.md\n/// @stub: {task}\npub fn run() {{ todo!() }}\n")
        output = io.StringIO()
        with redirect_stdout(output):
            main(["--root", str(self.root)])
        return output.getvalue()

    def test_stub_of_task_in_progress_passes(self) -> None:
        self.assertIn("목업 1개", self.stub("M0-T1"))

    def test_reports_stub_of_finished_unstarted_or_unknown_task(self) -> None:
        self.assertIn("src/mod.rs:4: 작업 M0-T2가 진행 중([~])이 아닌데 목업이 남아 있음", self.stub("M0-T2"))
        self.assertIn("작업 M0-T3가 진행 중([~])이 아닌데 목업이 남아 있음", self.stub("M0-T3"))
        self.assertIn("목업의 작업 M9-T9가 로드맵·이슈에 없음", self.stub("M9-T9"))

    def test_linked_issue_follows_its_linked_task(self) -> None:
        self.assertIn("작업 I1가 진행 중([~])이 아닌데 목업이 남아 있음", self.stub("I1"))


class SymbolRefTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_related_means_same_ancestor_or_descendant(self) -> None:
        def ref(name: str, file: str = "a.py") -> SymbolRef:
            return SymbolRef(Path(file), name)

        self.assertTrue(ref("A").is_related(ref("A.b")))
        self.assertTrue(ref("A.b").is_related(ref("")))
        self.assertFalse(ref("A").is_related(ref("AB")))
        self.assertFalse(ref("A").is_related(ref("A", "b.py")))


if __name__ == "__main__":
    unittest.main()


class FragmentStatusTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태"""

    def setUp(self) -> None:
        import contextlib
        import tempfile

        from projinit.records import main as task_main

        super().setUp()
        self.write("projinit.toml", "[integrations.orca]\nenabled = true\n")
        self.write("knowledge/prospective/Roadmap.md", "# 로드맵\n\n## M0 기반\n\n- [x] M0-T1 첫 작업\n- [ ] M0-T2 둘째\n\n## M1 다음\n\n- [ ] M1-T1 할 일\n- [ ] M1-T2 다른 일\n")
        self.write("knowledge/prospective/Issue.md", "# 이슈\n")
        self.write("knowledge/episodic/Ongoing.md", "# 진행 중\n\n없음\n")
        done = "# 완료\n\n## M0-T1 첫 작업\n\n- 시작일: 2026-10-30\n- 완료일: 2026-10-30\n\n### 계획\n- 한다.\n\n### 진행 기록\n- 했다.\n\n### 결정 사항\n- 없음\n\n### 변경 파일\n- 없음\n\n### 결과\n- 됨.\n\n### 검증\n- 통과\n"
        self.write("knowledge/episodic/Done.md", done)
        identity = ("-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null")
        for args in (("init", "-q"), ("add", "-A"), ("commit", "-qm", "base")):
            subprocess.run(["git", "-C", str(self.root), *identity, *args], check=True, capture_output=True)
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.linked = Path(holder.name).resolve() / "wt"
        subprocess.run(["git", "-C", str(self.root), "worktree", "add", "-q", str(self.linked)], check=True, capture_output=True)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = task_main(["start", "M1-T1", "--root", str(self.linked)])
        self.assertEqual(code, 0, output.getvalue())
        code = '"""Mod.\n\n@stub: M1-T1\n"""\n\n\ndef later():\n    """Later.\n\n    @stub: M1-T2\n    """\n'
        for root in (self.root, self.linked):
            (root / "src").mkdir(exist_ok=True)
            (root / "src/a.py").write_text(code, encoding="utf-8")

    def stub_problems(self, root: Path) -> list[str]:
        from projinit.check_pointers import check_stubs
        from projinit.config import load_project

        path = (root / "src/a.py").resolve()
        return [problem.message for problem in check_stubs(load_project(root), {path: index_module(path, root)})]

    def test_stub_of_work_started_in_a_fragment_passes(self) -> None:
        self.assertEqual(self.stub_problems(self.linked), ["작업 M1-T2가 진행 중([~])이 아닌데 목업이 남아 있음"])
        self.assertEqual(len(self.stub_problems(self.root)), 2)

    def test_commit_of_work_started_in_a_fragment_passes(self) -> None:
        from projinit.check_commits import check_message, work_statuses
        from projinit.config import load_project

        self.assertEqual(work_statuses(load_project(self.linked))["M1-T1"], "~")
        self.assertEqual(check_message("M1-T1(진행 중): 목업", work_statuses(load_project(self.linked)), True), [])
        self.assertNotEqual(check_message("M1-T1(진행 중): 목업", work_statuses(load_project(self.root)), True), [])
