"""Tests for the message table: every message the code shows goes through t, and the English table covers it.

@doc: knowledge/semantic/design/Language.md#98-메시지-표
"""

import ast
import io
import os
import re
import string
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from tests.support import RepoTestCase
from projinit import feedback, lang, records, run_checks
from projinit.check_commits import check_message
from projinit.config import load_project
from projinit.doclib import problem_count
from projinit.init import init_project
from projinit.lang import MessageTable, en, ko, t

_SOURCE = Path(lang.__file__).resolve().parent.parent
_HANGUL_RE = re.compile(r"[\u3131-\u318e\uac00-\ud7a3]")
# Modules whose Korean text stays: the old migration steps only ever run on Korean projects.
_KOREAN_MODULES = ("migrate.py", "migrations.py")
# Names in memory.py that hold the Korean word endings the search strips.
_KOREAN_NAMES = ("_KOREAN_ENDINGS", "_HANGUL_RE", "korean_stem")


def _modules() -> list[tuple[Path, ast.Module]]:
    return [(path, ast.parse(path.read_text(encoding="utf-8"))) for path in sorted(_SOURCE.glob("*.py"))]


def _t_calls(tree: ast.Module) -> list[ast.Call]:
    return [node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "t"]


def _names(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name is not None}


def _code_keys() -> dict[str, set[str]]:
    keys: dict[str, set[str]] = {}
    for _, tree in _modules():
        for call in _t_calls(tree):
            first = call.args[0] if call.args else None
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                keys[first.value] = {keyword.arg for keyword in call.keywords if keyword.arg}
    return keys


def _kept_nodes(path: Path, tree: ast.Module) -> set[int]:
    """Return the ids of the string nodes that may hold Korean: docstrings, t keys and the Korean search words."""
    kept: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                kept.add(id(first.value))
        if path.name == "memory.py" and (
            (isinstance(node, ast.FunctionDef) and node.name in _KOREAN_NAMES)
            or (isinstance(node, ast.Assign) and any(getattr(target, "id", None) in _KOREAN_NAMES for target in node.targets))
        ):
            kept.update(id(inner) for inner in ast.walk(node))
    for call in _t_calls(tree):
        if call.args:
            kept.add(id(call.args[0]))
    return kept


class MessageTableTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Language.md#98-메시지-표"""

    def test_every_key_is_a_literal(self) -> None:
        for path, tree in _modules():
            for call in _t_calls(tree):
                with self.subTest(at=f"{path.name}:{call.lineno}"):
                    self.assertTrue(call.args, "t needs the Korean text")
                    self.assertIsInstance(call.args[0], ast.Constant)
                    self.assertIsInstance(call.args[0].value, str)

    def test_every_key_names_the_values_it_is_given(self) -> None:
        for key, given in _code_keys().items():
            with self.subTest(key=key):
                self.assertEqual(_names(key), given)

    def test_the_english_table_has_every_key_and_no_other(self) -> None:
        keys = _code_keys()
        self.assertEqual(sorted(set(keys) - set(en.MESSAGES)), [], "keys missing from the English table")
        self.assertEqual(sorted(set(en.MESSAGES) - set(keys)), [], "English messages the code does not use")
        self.assertEqual(ko.MESSAGES, {})

    def test_english_messages_have_the_same_values_and_no_hangul(self) -> None:
        for key, text in en.MESSAGES.items():
            with self.subTest(key=key):
                self.assertEqual(_names(text), _names(key))
                self.assertIsNone(_HANGUL_RE.search(text))
                self.assertTrue(text.strip() or not key.strip())

    def test_korean_text_in_the_code_is_only_keys_and_kept_text(self) -> None:
        for path, tree in _modules():
            if path.name in _KOREAN_MODULES:
                continue
            kept = _kept_nodes(path, tree)
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in kept:
                    with self.subTest(at=f"{path.name}:{node.lineno}"):
                        self.assertIsNone(_HANGUL_RE.search(node.value), node.value)

    def test_a_message_is_korean_or_english_with_its_values(self) -> None:
        key = "{id}: 기록 조각이 이미 있음"
        with lang.using("ko"):
            self.assertEqual(t(key, id="M1-T1"), "M1-T1: 기록 조각이 이미 있음")
        with lang.using("en"), mock.patch.dict(en.MESSAGES, {key: "{id}: the record fragment already exists"}):
            self.assertEqual(t(key, id="M1-T1"), "M1-T1: the record fragment already exists")

    def test_a_problem_count_is_singular_in_english_for_one_and_korean_as_before(self) -> None:
        with lang.using("ko"):
            self.assertEqual([problem_count("check_docs", count) for count in (1, 2)], ["check_docs: 문제 1건", "check_docs: 문제 2건"])
        with lang.using("en"):
            self.assertEqual([problem_count("check_docs", count) for count in (1, 2)], ["check_docs: 1 problem", "check_docs: 2 problems"])

    def test_a_format_with_a_bar_picks_the_text_for_one_or_for_any_other_count(self) -> None:
        key = "문서 {count}개"
        with lang.using("en"), mock.patch.dict(en.MESSAGES, {key: "{count} {count:document|documents}"}):
            self.assertEqual([t(key, count=count) for count in (0, 1, 2)], ["0 documents", "1 document", "2 documents"])
        with lang.using("ko"):
            self.assertEqual([t(key, count=count) for count in (0, 1, 2)], ["문서 0개", "문서 1개", "문서 2개"])

    def test_every_english_message_with_a_bar_format_can_be_built_for_one_and_two(self) -> None:
        plural = [key for key, text in en.MESSAGES.items() if any("|" in (spec or "") for _, _, spec, _ in string.Formatter().parse(text))]
        self.assertTrue(plural)
        with lang.using("en"):
            for key in plural:
                with self.subTest(key=key):
                    one, two = (t(key, **{name: count for name in _names(key)}) for count in (1, 2))
                    self.assertNotIn("|", one + two)
                    self.assertNotEqual(one.replace("1", "2"), two)

    def test_a_missing_english_message_shows_the_korean_text(self) -> None:
        with lang.using("en"):
            self.assertEqual(t("{id}: 표에 없는 글", id="I1"), "I1: 표에 없는 글")

    def test_a_message_table_is_built_in_the_language_of_each_read(self) -> None:
        table = MessageTable(lambda: {"empty": t("(비어 있음)")})
        with lang.using("ko"):
            self.assertEqual(dict(table), {"empty": "(비어 있음)"})
        with lang.using("en"):
            self.assertEqual(table["empty"], "(empty)")
            self.assertEqual(len(table), 1)


class EnglishProjectTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Language.md#98-메시지-표"""

    def setUp(self) -> None:
        super().setUp()
        init_project(self.root, None, language="en")
        lang.use(None)
        self.project = load_project(self.root)

    def test_the_project_language_is_english(self) -> None:
        self.assertEqual(lang.current(), "en")

    def test_a_checker_problem_is_english(self) -> None:
        problems = check_message("M1-T1: Summary.", {"M1-T1": "~"}, False)
        self.assertIn("Do not end the summary with a period", problems)
        problems = check_message("summary only", {}, False)
        self.assertTrue(any(problem.startswith("Wrong subject format") and "(in progress)" in problem for problem in problems), problems)

    def test_a_record_command_error_is_english(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            code = records.main(["start", "M9-T9", "--root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("M9-T9: task ID not in the roadmap or issues", output.getvalue())
        self.assertIn("task: nothing written", output.getvalue())

    def test_the_stop_hook_guide_is_english(self) -> None:
        result = run_checks.CheckResult("check_docs", 1, "broken\n")
        response = run_checks.stop_hook_response([result], False)
        self.assertTrue(response.stderr.startswith("The verification checks failed."), response.stderr)
        self.assertIn("[check_docs] failed (exit code 1)", response.stderr)
        self.assertIn("How to fix: Fix the target path or anchor of a broken link", response.stderr)

    def test_the_feedback_link_opens_the_english_form(self) -> None:
        draft = feedback.Draft("F1", self.root / "F1.md", lang.words().feedback_draft, "check-fail", "key", 3, {"title": "[Feedback] x"})
        self.assertIn("template=feedback-en.yml", feedback.issue_link(draft))
        with lang.using("ko"):
            self.assertIn("template=feedback.yml", feedback.issue_link(draft))


class EnglishHelpTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Language.md#98-메시지-표"""

    def test_projinit_help_is_english_outside_a_project(self) -> None:
        environ = {**os.environ, lang.ENV: "en"}
        done = subprocess.run(
            [sys.executable, "-m", "projinit.cli", "--help"], cwd=self.root, env=environ, capture_output=True, encoding="utf-8"
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.startswith("ProjInit: sets up rules"), done.stdout)
        self.assertIn("Commands for people", done.stdout)
        self.assertIsNone(_HANGUL_RE.search(done.stdout))


if __name__ == "__main__":
    unittest.main()
