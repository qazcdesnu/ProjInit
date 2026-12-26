"""Tests that the English templates and help say the same as the Korean ones.

@doc: knowledge/semantic/design/Language.md#6-두-언어가-어긋나지-않게-하는-검사
"""

import io
import re
import unittest
from collections import Counter
from contextlib import redirect_stdout

from projinit.config import load_project
from projinit.help import HELP_DIR
from projinit.init import init_project
from projinit.lang import en, ko
from projinit.run_checks import run_all
from projinit.team import main as team_main
from projinit.template import template_dir
from tests.support import RepoTestCase

_HANGUL_RE = re.compile(r"[\u3131-\u318e\uac00-\ud7a3]")
_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_NUMBER_RE = re.compile(r"^(\d+(?:\.\d+)*)\.?(?:\s|$)")
_PLACEHOLDER_RE = re.compile(r"\{\{[a-z0-9_]+\}\}")
_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
_INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1")
_QUOTED_RE = re.compile(r"\"(?:[^\"\\]|\\.)*\"|'[^']*'")
_COMMENT_RE = re.compile(r"(^|\s)#\s.*$")
_NAME_RE = re.compile(r"^(\s*-?\s*name:\s).+$")


def _files(language: str) -> list[str]:
    folder = template_dir(language)
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file() and path.name != ".DS_Store")


def _read(language: str, relative: str) -> str:
    return (template_dir(language) / relative).read_text(encoding="utf-8")


def _split(text: str) -> tuple[list[str], list[str]]:
    """Return the prose lines and the code blocks (each block joined into one string)."""
    prose, blocks, block, fence = [], [], [], None
    for line in text.splitlines():
        match = _FENCE_RE.match(line)
        if fence is None:
            if match:
                fence, block = match.group(1), []
            else:
                prose.append(line)
        elif match and match.group(1).startswith(fence[0] * len(fence)) and line.strip() == match.group(1):
            blocks.append("\n".join(block))
            fence = None
        else:
            block.append(line)
    return prose, blocks


def _headings(text: str) -> list[tuple[int, str | None]]:
    result = []
    for line in _split(text)[0]:
        match = _HEADING_RE.match(line)
        if match:
            number = _NUMBER_RE.match(match.group(2))
            result.append((len(match.group(1)), number.group(1) if number else None))
    return result


def _tables(text: str) -> list[int]:
    sizes, count = [], 0
    for line in _split(text)[0] + [""]:
        if line.lstrip().startswith("|"):
            count += 1
        elif count:
            sizes.append(count)
            count = 0
    return sizes


def _links(text: str) -> Counter[str]:
    targets = Counter()
    for line in _split(text)[0]:
        for target in _LINK_RE.findall(_INLINE_CODE_RE.sub("", line)):
            path = target.split("#", 1)[0]
            if path:
                targets[path] += 1
    return targets


def _line_pattern(line: str) -> re.Pattern[str]:
    """Return the pattern an English line must match: the Korean line with its Korean words left free."""
    if not _HANGUL_RE.search(line):
        return re.compile(re.escape(line))
    name = _NAME_RE.match(line)
    if name:
        return re.compile(re.escape(name.group(1)) + r"[^\uac00-\ud7a3]+")
    pattern, rest = "", line
    comment = _COMMENT_RE.search(rest)
    tail = ""
    if comment and _HANGUL_RE.search(comment.group(0)):
        rest, tail = rest[: comment.start()], re.escape(comment.group(1)) + r"#\s.*"
    end = 0
    for quoted in _QUOTED_RE.finditer(rest):
        pattern += re.escape(rest[end : quoted.start()])
        if _HANGUL_RE.search(quoted.group(0)):
            pattern += r"\"(?:[^\"\\]|\\.)*\"" if quoted.group(0)[0] == '"' else r"'[^']*'"
        else:
            pattern += re.escape(quoted.group(0))
        end = quoted.end()
    pattern += re.escape(rest[end:]) + tail
    return re.compile(pattern)


class TemplateParityTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Language.md#6-두-언어가-어긋나지-않게-하는-검사"""

    def test_both_folders_hold_the_same_files(self) -> None:
        self.assertEqual(_files("en"), _files("ko"))

    def test_english_templates_have_no_korean(self) -> None:
        for relative in _files("en"):
            for number, line in enumerate(_read("en", relative).splitlines(), start=1):
                self.assertIsNone(_HANGUL_RE.search(line), f"{relative}:{number}: {line}")

    def markdown(self) -> list[str]:
        return [relative for relative in _files("ko") if relative.endswith(".md")]

    def test_headings_keep_their_levels_and_numbers(self) -> None:
        for relative in self.markdown():
            self.assertEqual(_headings(_read("en", relative)), _headings(_read("ko", relative)), relative)

    def test_placeholders_code_blocks_and_protect_marks_match(self) -> None:
        for relative in self.markdown():
            korean, english = _read("ko", relative), _read("en", relative)
            self.assertEqual(Counter(_PLACEHOLDER_RE.findall(english)), Counter(_PLACEHOLDER_RE.findall(korean)), relative)
            self.assertEqual(english.count(en.WORDS.protect_mark), korean.count(ko.WORDS.protect_mark), relative)
            korean_blocks, english_blocks = _split(korean)[1], _split(english)[1]
            self.assertEqual(len(english_blocks), len(korean_blocks), relative)
            for one, other in zip(korean_blocks, english_blocks):
                if not _HANGUL_RE.search(one):
                    self.assertEqual(other, one, relative)

    def test_tables_keep_their_rows(self) -> None:
        for relative in self.markdown():
            self.assertEqual(_tables(_read("en", relative)), _tables(_read("ko", relative)), relative)

    def test_documents_link_to_the_same_files(self) -> None:
        for relative in self.markdown():
            self.assertEqual(_links(_read("en", relative)), _links(_read("ko", relative)), relative)

    def test_skills_keep_their_names(self) -> None:
        for relative in self.markdown():
            if relative.startswith("skills/"):
                korean, english = _read("ko", relative).split("---\n")[1], _read("en", relative).split("---\n")[1]
                self.assertEqual(english.splitlines()[0], korean.splitlines()[0], relative)
                self.assertTrue(english.splitlines()[1].startswith("description: "), relative)

    def test_language_independent_files_keep_their_commands(self) -> None:
        for relative in _files("ko"):
            if relative.endswith(".md"):
                continue
            korean, english = _read("ko", relative).splitlines(), _read("en", relative).splitlines()
            self.assertEqual(len(english), len(korean), relative)
            for number, (one, other) in enumerate(zip(korean, english), start=1):
                self.assertRegex(other, f"^(?:{_line_pattern(one).pattern})$", f"{relative}:{number}")


def _help_files(language: str) -> list[str]:
    return sorted(path.name for path in (HELP_DIR / language).glob("*.md"))


def _help(language: str, name: str) -> str:
    return (HELP_DIR / language / name).read_text(encoding="utf-8")


class HelpParityTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Language.md#6-두-언어가-어긋나지-않게-하는-검사"""

    def test_both_folders_hold_the_same_topics(self) -> None:
        self.assertEqual(_help_files("en"), _help_files("ko"))
        self.assertEqual(len(_help_files("ko")), 12)

    def test_english_help_has_no_korean(self) -> None:
        for name in _help_files("en"):
            for number, line in enumerate(_help("en", name).splitlines(), start=1):
                self.assertIsNone(_HANGUL_RE.search(line), f"{name}:{number}: {line}")

    def test_topics_keep_their_headings_tables_and_code_blocks(self) -> None:
        for name in _help_files("ko"):
            korean, english = _help("ko", name), _help("en", name)
            self.assertEqual(_headings(english), _headings(korean), name)
            self.assertEqual(_tables(english), _tables(korean), name)
            self.assertEqual(len(_split(english)[1]), len(_split(korean)[1]), name)

    def test_setup_topic_uses_the_settings_heading_of_each_language(self) -> None:
        for language, table in (("ko", ko.WORDS), ("en", en.WORDS)):
            self.assertIn(f"\n{table.help_settings_heading}\n", _help(language, "setup.md"), language)


class EnglishProjectTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Language.md#6-두-언어가-어긋나지-않게-하는-검사"""

    def test_empty_english_project_passes_the_checks(self) -> None:
        init_project(self.root, "git@github.com:me/demo.git", ("claude", "codex"), language="en")
        self.assert_checks_pass()

    def test_english_project_with_the_team_on_passes_the_checks(self) -> None:
        init_project(self.root, "git@github.com:me/demo.git", language="en")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(team_main(["--root", str(self.root), "on"]), 0)
        self.assertTrue((self.root / ".claude/agents/worker-1.md").is_file())
        self.assert_checks_pass()

    def assert_checks_pass(self) -> None:
        results = run_all(load_project(self.root))
        self.assertEqual([(r.name, r.returncode) for r in results if r.returncode], [], [r.output for r in results])


if __name__ == "__main__":
    unittest.main()
