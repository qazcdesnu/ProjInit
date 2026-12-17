"""Tests for pointer pairs and suspect pointers.

@doc: knowledge/semantic/design/Trace.md#8-구현
"""

import io
import json
import subprocess
from contextlib import redirect_stderr, redirect_stdout

from tests.support import RepoTestCase
from projinit.config import load_project
from projinit.trace import BOTH, CODE_TO_DOC, main, pointer_pairs, query, section_of_line, section_text, suspects

_DOC = """# 설계

머리말.

## 1. 계산

- [add](../../src/calc.py#add): 두 수를 더한다.
- [sub](../../src/calc.py#sub): 두 수를 뺀다.

### 1.1 세부

세부 설명.

## 2. 다른 절

다른 내용.
"""

_CODE = '''"""Calculator.

@doc: knowledge/semantic/Design.md#1-계산
"""


def add(a, b):
    """Add.

    @doc: knowledge/semantic/Design.md#1-계산
    """
    return a + b


def sub(a, b):
    """Subtract.

    @doc: knowledge/semantic/Design.md#1-계산
    """
    return a - b


def mul(a, b):
    """Multiply.

    @doc: knowledge/semantic/Design.md#2-다른-절
    """
    return a * b
'''


class TraceTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Trace.md#8-구현"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/semantic/Design.md", _DOC)
        self.write("src/calc.py", _CODE)
        self.git("init", "-q")
        self.commit("base")

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=self.root, check=True, capture_output=True)

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def names(self, found) -> list[tuple[str, str]]:
        return [(item.pair.symbol.qualname, item.changed) for item in found]

    def test_sections(self) -> None:
        self.assertEqual(section_of_line("머리말\n\n# 제목\n", 1), "")
        self.assertEqual(section_of_line(_DOC, 3), "설계")
        self.assertEqual(section_of_line(_DOC, 7), "1-계산")
        self.assertEqual(section_of_line(_DOC, 12), "11-세부")
        section = section_text(_DOC, "1-계산")
        self.assertIn("세부 설명.", section)
        self.assertNotIn("다른 내용.", section)
        self.assertEqual(section_text("머리말\n\n# 제목\n", ""), "머리말\n")
        self.assertIsNone(section_text(_DOC, "없음"))

    def test_pairs_merge_both_directions(self) -> None:
        pairs = {(pair.anchor, pair.symbol.qualname): pair.direction for pair in pointer_pairs(load_project(self.root))}
        self.assertEqual(pairs[("1-계산", "add")], BOTH)
        self.assertEqual(pairs[("2-다른-절", "mul")], CODE_TO_DOC)

    def test_symbol_change_without_doc_change_is_suspect(self) -> None:
        self.write("src/calc.py", _CODE.replace("return a + b", "return b + a + 0"))
        self.assertEqual(self.names(suspects(load_project(self.root), "HEAD")), [("add", "code")])

    def test_doc_line_change_flags_only_its_symbol(self) -> None:
        self.write("knowledge/semantic/Design.md", _DOC.replace("두 수를 뺀다.", "두 수의 차를 돌려준다."))
        self.assertEqual(self.names(suspects(load_project(self.root), "HEAD")), [("sub", "doc")])

    def test_both_sides_changed_or_only_whitespace_and_marks_is_not_suspect(self) -> None:
        self.write("src/calc.py", _CODE.replace("return a + b", "return b + a").replace("    return a - b", "\n    return a - b"))
        self.write("knowledge/semantic/Design.md", _DOC.replace("두 수를 더한다.", "두 수를 더해 돌려준다."))
        self.assertEqual(suspects(load_project(self.root), "HEAD"), [])

    def test_module_pairs_are_not_suspects(self) -> None:
        self.write("src/calc.py", _CODE.replace('"""Calculator.', '"""A calculator.'))
        self.assertEqual(suspects(load_project(self.root), "HEAD"), [])


class TraceCommandTest(TraceTest):
    """@doc: knowledge/semantic/design/Trace.md#8-구현"""

    def run_main(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(io.StringIO()):
            code = main(["--root", str(self.root), *args])
        return code, output.getvalue()

    def test_query_by_symbol_file_section_and_document(self) -> None:
        project = load_project(self.root)
        pairs = pointer_pairs(project)
        self.assertEqual({pair.anchor for pair in query(project, "src/calc.py#add", pairs)}, {"1-계산"})
        self.assertEqual({pair.symbol.qualname for pair in query(project, "src/calc.py", pairs)}, {"", "add", "sub", "mul"})
        self.assertEqual({pair.symbol.qualname for pair in query(project, "knowledge/semantic/Design.md#2-다른-절", pairs)}, {"mul"})
        self.assertEqual(len(query(project, "knowledge/semantic/Design.md", pairs)), len(pairs))

    def test_command_json_and_exit_codes(self) -> None:
        code, output = self.run_main("src/calc.py#mul", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output)["result"], [{"doc": "knowledge/semantic/Design.md", "anchor": "2-다른-절", "file": "src/calc.py", "symbol": "mul", "direction": CODE_TO_DOC}])
        self.assertEqual(self.run_main("src/none.py")[0], 1)
        self.assertEqual(self.run_main()[0], 2)
        self.assertEqual(self.run_main("src/calc.py", "--all")[0], 2)
        self.write("src/calc.py", _CODE.replace("return a * b", "return b * a * 1"))
        code, output = self.run_main("--suspects", "--json")
        self.assertEqual([(item["symbol"], item["changed"]) for item in json.loads(output)["result"]], [("mul", "code")])
