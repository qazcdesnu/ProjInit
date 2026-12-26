"""Tests of the help topics and the help command (help.py), and of help that is missing.

@doc: knowledge/semantic/design/Guide.md#7-빠진-도움말-검사
@doc: knowledge/semantic/design/Guide.md#31-projinit-help
@doc: knowledge/semantic/design/Language.md#99-도움말과-readme의-두-언어
"""

import contextlib
import io
import re
import unittest
from collections.abc import Iterator
from pathlib import Path

from projinit import cli, config, help as guide, lang, template
from projinit.run_checks import CHECKS
from tests.support import RepoTestCase

_PLAIN = ("setup", "terms")
_USAGE = ("memory", "checks")
_SKILL_RE = re.compile(r"\.(?:claude|agents)/skills/([a-z0-9-]+)/SKILL\.md")


def _headings(text: str, level: int = 2) -> list[str]:
    mark = "#" * level + " "
    fenced = False
    found = []
    for line in text.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith(mark):
            found.append(line[len(mark):])
    return found


def _section(text: str, heading: str) -> str:
    body = text.split(f"\n## {heading}\n", 1)[1]
    return re.split(r"\n## ", body, maxsplit=1)[0]


def _settings_keys() -> set[str]:
    keys = {f"{table}.{key}" for table, key in config._KEYS}
    keys |= {f"team.{key}" for key in ("enabled", "roles", "slots", "isolation", *config._TEAM_KEYS)}
    return keys | {"workflow.stop_limit", "integrations.orca.enabled"}


def _skill_names() -> set[str]:
    files = [name for names in template.AGENT_FILES.values() for name in names] + list(template.TEAM_FILES)
    return {match.group(1) for name in files if (match := _SKILL_RE.fullmatch(name))}


def _run(*args: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = guide.main(list(args))
    return code, out.getvalue(), err.getvalue()


class MissingHelpTests(unittest.TestCase):
    """The tables, the topic files of every language and the code they guide stay in step.

    @doc: knowledge/semantic/design/Guide.md#7-빠진-도움말-검사
    """

    def languages(self) -> Iterator[str]:
        """Yield each language with it made the current one, inside a subtest of that language."""
        for language in lang.LANGUAGES:
            with self.subTest(language=language), lang.using(language):
                yield language

    def test_every_subcommand_is_in_the_command_table_and_back(self) -> None:
        names = [command.name for command in guide.COMMANDS]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(set(names), set(cli._SUBCOMMANDS))

    def test_commands_have_a_kind_and_human_ones_a_summary_and_a_topic_file(self) -> None:
        for _ in self.languages():
            for command in guide.COMMANDS:
                with self.subTest(command=command.name):
                    self.assertIn(command.kind, (guide.HUMAN, guide.RECORD, guide.HOOK))
                    self.assertIn(command.topic, guide.TOPICS)
                    if command.kind == guide.HUMAN:
                        self.assertTrue(command.summary.strip())
                        self.assertTrue(guide.topic_path(command.topic).is_file())

    def test_every_settings_key_is_guided_or_listed_with_a_reason(self) -> None:
        guided = {key for keys in guide.TOPICS.values() for key in keys}
        self.assertEqual(_settings_keys(), guided | set(guide.UNGUIDED))
        self.assertFalse(guided & set(guide.UNGUIDED))
        for _ in self.languages():
            self.assertTrue(all(reason.strip() for reason in guide.UNGUIDED.values()))
        for key in guided:
            with self.subTest(key=key):
                self.assertTrue(guide.setting_value(config.Config(), key))

    def test_topic_keys_and_files_are_the_same(self) -> None:
        self.assertEqual(len(guide.TOPICS), 12)
        for language in self.languages():
            folder = guide.HELP_DIR / language
            self.assertEqual(guide.help_dir(), folder)
            self.assertEqual({path.stem for path in folder.glob("*.md")}, set(guide.TOPICS))

    def test_topics_start_with_a_title_and_a_one_line_summary(self) -> None:
        for _ in self.languages():
            for key in guide.TOPICS:
                with self.subTest(topic=key):
                    lines = guide.read_topic(key).splitlines()
                    self.assertRegex(lines[0], r"^# \S")
                    self.assertEqual(lines[1], "")
                    self.assertTrue(lines[2].strip())
                    self.assertFalse(lines[2].startswith(("#", "-", "|")))
                    self.assertEqual(lines[3], "")
                    self.assertEqual(guide.topic_heading(key), (lines[0][2:], lines[2]))

    def test_topics_keep_the_sections_of_the_format(self) -> None:
        for _ in self.languages():
            table = lang.words()
            for key in guide.TOPICS:
                if key in _PLAIN:
                    continue
                with self.subTest(topic=key):
                    text = guide.read_topic(key)
                    if key in _USAGE:
                        wanted = [table.help_section_when, table.help_section_usage]
                    else:
                        wanted = [table.help_section_when, table.help_section_default, table.help_section_change]
                    self.assertEqual(_headings(text)[: len(wanted)], wanted)
                    self.assertEqual(_headings(text)[-1], table.help_section_more)
                    how = _section(text, wanted[-1])
                    self.assertRegex(how, rf"(?m)^{re.escape(table.help_command_line)}")
                    self.assertRegex(how, rf"(?m)^{re.escape(table.help_say_line)}")

    def test_terms_is_a_list_of_words(self) -> None:
        for _ in self.languages():
            lines = [line for line in guide.read_topic("terms").splitlines()[4:] if line.strip()]
            self.assertGreater(len(lines), 10)
            for line in lines:
                self.assertRegex(line, r"^- \*\*[^*]+\*\*: \S")

    def test_setup_table_uses_the_summaries_of_the_topics(self) -> None:
        for _ in self.languages():
            setup = guide.read_topic("setup")
            for key in ("workflow", "team", "feedback", "agents", "upgrade"):
                with self.subTest(topic=key):
                    self.assertIn(f"| {guide.topic_heading(key)[1]} |", setup)
            for step in range(1, 7):
                self.assertRegex(setup, rf"(?m)^{step}\. ")
            self.assertIn(f"\n{lang.words().help_settings_heading}\n", setup)
            self.assertIn("`language`", _section(setup, lang.words().help_settings_heading.removeprefix("## ")))

    def test_checks_topic_has_a_section_for_every_checker(self) -> None:
        for _ in self.languages():
            text = guide.read_topic("checks")
            heading = lang.words().help_section_checkers
            self.assertIn(heading, _headings(text))
            sections = _headings(_section(text, heading), 3)
            for name, _ in CHECKS:
                with self.subTest(checker=name):
                    self.assertIn(name, sections)

    def test_every_skill_is_named_in_a_command_or_a_topic(self) -> None:
        skills = _skill_names()
        self.assertIn("start", skills)
        self.assertIn("team-review", skills)
        commands = {command.name for command in guide.COMMANDS}
        for _ in self.languages():
            texts = "\n".join(guide.read_topic(key) for key in guide.TOPICS)
            for name in skills:
                with self.subTest(skill=name):
                    self.assertTrue(name in commands or f"`{name}`" in texts or f"`/{name}`" in texts)


_KINDS = {
    "human": ["init", "upgrade", "help", "status", "workflow", "team", "check", "memory", "rules", "feedback", "tasks", "trace"],
    "record": ["task", "issue", "event", "fact", "run", "handoff", "worktree"],
    "hook": ["commit-msg", "commits", "pr-order", "context", "team-board", "team-guard", "team-report"],
}


class UsageTests(unittest.TestCase):
    """The text of projinit --help and of an unknown command.

    @doc: knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류
    """

    def test_kinds_of_the_commands_are_those_of_the_design(self) -> None:
        for kind, names in _KINDS.items():
            with self.subTest(kind=kind):
                self.assertEqual([command.name for command in guide.COMMANDS if command.kind == kind], names)

    def test_usage_shows_the_three_kinds_in_order_and_ends_with_the_help_command(self) -> None:
        text = guide.usage()
        human, record, hook = (text.index(title) for title in ("사람이 쓰는 명령", "에이전트가 쓰는 명령", "hook과 CI가 부르는 명령"))
        self.assertLess(human, record)
        self.assertLess(record, hook)
        for command in guide.COMMANDS:
            with self.subTest(command=command.name):
                position = text.index(command.name, {"human": human, "record": record, "hook": hook}[command.kind])
                if command.kind != guide.HOOK:
                    self.assertIn(f"  {command.summary}\n", text)
                    self.assertLess(position, hook)
        self.assertIn("  " + ", ".join(_KINDS["hook"]) + "\n", text)
        self.assertNotIn("커밋 메시지를 검사한다", text)
        self.assertIn("`projinit help`", text.rstrip().splitlines()[-1])

    def test_unknown_command_names_it_and_lists_the_human_commands_only(self) -> None:
        text = guide.unknown_command("stauts")
        self.assertTrue(text.startswith("모르는 명령: stauts\n"))
        for name in _KINDS["human"]:
            self.assertRegex(text, rf"(?m)^  {name} ")
        self.assertNotIn("team-guard", text)
        self.assertNotIn("에이전트가 쓰는 명령", text)
        self.assertIn("`projinit help`", text)


class HelpCommandTests(RepoTestCase):
    """What the help command shows inside and outside a project.

    @doc: knowledge/semantic/design/Guide.md#31-projinit-help
    """

    def test_topic_list_shows_key_title_and_summary_of_every_topic(self) -> None:
        code, out, err = _run("--root", str(self.root))
        self.assertEqual((code, err), (0, ""))
        for key in guide.TOPICS:
            title, summary = guide.topic_heading(key)
            self.assertIn(f"| `{key}` | {title} | {summary} |", out)
        self.assertIn("`projinit help <주제>`로 자세히, `projinit status`로 지금 설정", out)

    def test_topic_outside_a_project_is_the_text_with_the_plain_command(self) -> None:
        code, out, _ = _run("team", "--root", str(self.root))
        self.assertEqual(code, 0)
        self.assertEqual(out, guide.read_topic("team").replace("<projinit>", "projinit"))
        self.assertNotIn("## 지금 값", out)

    def test_topic_in_a_project_uses_its_command_and_adds_the_values_now(self) -> None:
        self.write("projinit.toml", '[projinit]\ncommand = "uv run projinit"\n\n[workflow]\npr_unit = "milestone"\nupgrade_pr = false\n')
        code, out, _ = _run("workflow", "--root", str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("`uv run projinit workflow --pr-unit milestone --questions batch`", out)
        self.assertNotIn("<projinit>", out)
        values = out.split("\n## 지금 값\n", 1)[1]
        self.assertIn("- `workflow.pr_unit`: `milestone`", values)
        self.assertIn("- `workflow.questions`: `now`", values)
        self.assertIn("- `workflow.upgrade_pr`: `false`", values)
        self.assertIn("- `workflow.host_branches`: `claude/*`", values)

    def test_project_command_comes_from_source_and_version(self) -> None:
        self.write("projinit.toml", '[projinit]\nversion = "1.2.3"\nsource = "git+https://example.com/p"\n')
        _, out, _ = _run("feedback", "--root", str(self.root))
        self.assertIn("`uvx --from git+https://example.com/p@v1.2.3 projinit feedback --mode batch`", out)

    def test_topic_without_settings_and_unreadable_settings_get_no_values(self) -> None:
        self.write("projinit.toml", '[projinit]\ncommand = "uv run projinit"\n')
        self.assertNotIn("## 지금 값", _run("terms", "--root", str(self.root))[1])
        self.write("projinit.toml", "[workflow]\npr_unit = 3\n")
        code, out, _ = _run("workflow", "--root", str(self.root))
        self.assertEqual(code, 0)
        self.assertEqual(out, guide.read_topic("workflow").replace("<projinit>", "projinit"))

    def test_long_lists_show_only_their_count(self) -> None:
        paths = ", ".join(f'"src/{number}/**"' for number in range(9))
        self.write("projinit.toml", f"[team]\nlead_paths = [{paths}]\n")
        _, out, _ = _run("team", "--root", str(self.root))
        self.assertIn("- `team.lead_paths`: `9개`", out)
        self.assertIn("- `team.shared_read`: `(비어 있음)`", out)

    def test_command_name_shows_the_topic_of_the_command(self) -> None:
        self.assertEqual(_run("check", "--root", str(self.root))[1], _run("checks", "--root", str(self.root))[1])
        self.assertEqual(_run("team-guard", "--root", str(self.root))[1], _run("team", "--root", str(self.root))[1])

    def test_unknown_name_writes_the_topic_list_to_stderr_and_fails(self) -> None:
        code, out, err = _run("nope", "--root", str(self.root))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("모르는 주제나 명령: nope", err)
        self.assertIn("| `team` | 팀 |", err)

    def test_cli_hands_help_to_the_module(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.main(["help", "terms", "--root", str(self.root)]), 0)
        self.assertTrue(out.getvalue().startswith("# 용어\n"))


_REPO = Path(__file__).resolve().parents[2]
# Each README of the repository and the language of the help source its regions come from (Language.md 5.4).
_REPO_READMES = {"README.md": "en", "README.ko.md": "ko"}
# The header of the settings region in each language.
_SETUP_HEADERS = {"ko": "| 설정 | 쉬운 설명 | 기본 |", "en": "| Setting | Plain description | Default |"}
_README = "# 제목\n\n앞 글 `<projinit>`\n\n<!-- projinit:help {name} -->\n옛 글\n<!-- /projinit:help -->\n\n뒤 글\n"


def _readme(*args: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = guide.readme_main(list(args))
    return code, out.getvalue(), err.getvalue()


class ReadmeRegionTests(RepoTestCase):
    """The help regions of a README, rewritten from the help source and checked against it.

    @doc: knowledge/semantic/design/Guide.md#83-readme의-도움말-구역
    @doc: knowledge/semantic/design/Guide.md#7-빠진-도움말-검사
    """

    def test_regions_come_from_the_source_with_the_plain_command(self) -> None:
        commands = guide.readme_region("commands")
        for command in guide.COMMANDS:
            self.assertEqual(f"| `projinit {command.name}` | {command.summary} |\n" in commands, command.kind == guide.HUMAN)
        topics = guide.readme_region("topics")
        for key in guide.TOPICS:
            title, summary = guide.topic_heading(key)
            self.assertIn(f"| `{key}` | {title} | {summary} |\n", topics)
        for language, header in _SETUP_HEADERS.items():
            with self.subTest(language=language):
                setup = guide.readme_region("setup", language)
                self.assertTrue(setup.startswith(f"{header}\n| --- | --- | --- |\n"))
                # The header, the rule and nine settings, the language last; not the table of how each is applied.
                self.assertEqual(len(setup.splitlines()), 11)
                self.assertIn("`language`", setup.splitlines()[-1])
                self.assertNotIn("<projinit>", setup)
                for name in guide.README_REGIONS:
                    text = guide.readme_region(name, language)
                    self.assertNotIn("<projinit>", text)
                    self.assertTrue(all(line.startswith("|") for line in text.splitlines()))

    def test_the_language_picks_the_help_source_and_keeps_the_current_one(self) -> None:
        with lang.using("en"):
            english = guide.readme_region("topics")
            self.assertEqual(guide.readme_region("topics", "en"), english)
            self.assertNotEqual(guide.readme_region("topics", "ko"), english)
            self.assertEqual(lang.current(), "en")
            for key in guide.TOPICS:
                title, summary = guide.topic_heading(key)
                self.assertIn(f"| `{key}` | {title} | {summary} |\n", english)
        self.assertIn("| Command | What it does |\n", guide.readme_region("commands", "en"))
        self.assertEqual(guide.readme_region("commands"), guide.readme_region("commands", "ko"))

    def test_readme_tool_takes_the_language_and_defaults_to_korean(self) -> None:
        text = _README.format(name="setup")
        path = self.write("README.md", text)
        self.assertEqual(_readme("--readme", str(path), "--language", "en")[0], 0)
        self.assertIn(_SETUP_HEADERS["en"], path.read_text(encoding="utf-8"))
        self.assertEqual(_readme("--readme", str(path), "--check", "--language", "en")[0], 0)
        self.assertEqual(_readme("--readme", str(path), "--check")[0], 1)
        self.assertEqual(_readme("--readme", str(path))[0], 0)
        self.assertIn(_SETUP_HEADERS["ko"], path.read_text(encoding="utf-8"))
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            guide.readme_main(["--readme", str(path), "--language", "fr"])

    def test_rewrites_only_between_the_marks_with_lf(self) -> None:
        text = "".join(_README.format(name=name) for name in guide.README_REGIONS)
        path = self.write("README.md", text)
        code, out, _ = _readme("--readme", str(path))
        self.assertEqual(code, 0)
        self.assertIn("commands, topics, setup", out)
        written = path.read_bytes()
        self.assertNotIn(b"\r", written)
        expected = text
        for name in guide.README_REGIONS:
            expected = expected.replace(f"{name} -->\n옛 글\n", f"{name} -->\n{guide.readme_region(name)}", 1)
        self.assertEqual(written.decode("utf-8"), expected)
        self.assertEqual(_readme("--readme", str(path), "--check")[0], 0)
        self.assertEqual(path.read_bytes(), written)

    def test_check_writes_nothing_and_names_the_regions_that_differ(self) -> None:
        text = _README.format(name="topics").replace("옛 글\n", guide.readme_region("topics")) + _README.format(name="setup")
        path = self.write("README.md", text)
        code, _, err = _readme("--readme", str(path), "--check")
        self.assertEqual(code, 1)
        self.assertIn("원본과 다른 도움말 구역: setup", err)
        self.assertNotIn("topics", err)
        self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_unknown_region_open_region_and_missing_file_fail_without_writing(self) -> None:
        cases = {
            "모르는 구역: nope": _README.format(name="nope"),
            "닫는 표시": _README.format(name="topics").replace("<!-- /projinit:help -->\n", ""),
            "구역 commands을 닫는 표시": "<!-- projinit:help commands -->\n<!-- projinit:help topics -->\n<!-- /projinit:help -->\n",
        }
        for message, text in cases.items():
            with self.subTest(message=message):
                path = self.write("README.md", text)
                code, _, err = _readme("--readme", str(path))
                self.assertEqual(code, 1)
                self.assertIn(message, err)
                self.assertEqual(path.read_text(encoding="utf-8"), text)
        self.assertEqual(_readme("--readme", str(self.root / "none.md"))[0], 1)

    def test_region_with_crlf_and_the_same_text_is_the_same(self) -> None:
        text = "".join(_README.format(name=name).replace("옛 글\n", guide.readme_region(name)) for name in guide.README_REGIONS)
        crlf = text.replace("\n", "\r\n").encode("utf-8")
        path = self.root / "README.md"
        path.write_bytes(crlf)
        self.assertEqual(_readme("--readme", str(path), "--check")[0], 0)
        self.assertEqual(_readme("--readme", str(path))[0], 0)
        self.assertEqual(path.read_bytes(), crlf)
        self.assertEqual(guide.rewrite_readme(crlf.decode("utf-8")), (crlf.decode("utf-8"), []))

    def test_rewriting_a_crlf_file_writes_the_region_with_lf_and_keeps_the_rest(self) -> None:
        path = self.root / "README.md"
        path.write_bytes(_README.format(name="topics").replace("\n", "\r\n").encode("utf-8"))
        self.assertEqual(_readme("--readme", str(path), "--check")[0], 1)
        self.assertEqual(_readme("--readme", str(path))[0], 0)
        expected = _README.format(name="topics").replace("\n", "\r\n").replace("옛 글\r\n", guide.readme_region("topics"))
        self.assertEqual(path.read_bytes(), expected.encode("utf-8"))
        self.assertEqual(_readme("--readme", str(path), "--check")[0], 0)

    def test_text_without_regions_is_left_alone(self) -> None:
        self.assertEqual(guide.rewrite_readme("# 제목\r\n\r\n글\r\n"), ("# 제목\r\n\r\n글\r\n", []))

    def test_help_command_does_not_take_readme(self) -> None:
        path = self.write("README.md", _README.format(name="topics"))
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as raised:
            guide.main(["--readme", str(path)])
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("옛 글", path.read_text(encoding="utf-8"))

    def test_regions_of_the_repository_readmes_are_the_source(self) -> None:
        for name, language in _REPO_READMES.items():
            with self.subTest(readme=name):
                with (_REPO / name).open(encoding="utf-8", newline="") as file:
                    text = file.read()
                self.assertEqual(guide.rewrite_readme(text, language)[1], [])

