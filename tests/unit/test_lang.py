"""Tests for the language setting, the language folders and the lang package.

@doc: knowledge/semantic/design/Language.md#9-구현
"""

import io
import os
import re
import shutil
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from projinit import help as guide
from projinit import lang, template
from projinit.check_template import check_common_files
from projinit.config import CONFIG_FILE, Config, ConfigError, load_config, load_project
from projinit.init import InitError, language_note, init_project, main
from projinit.lang import en, ko
from projinit.lang.table import Words
from tests.support import RepoTestCase


class DetectTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Language.md#22-초기화할-때-고르기"""

    def detect(self, system: str = "", **environ: str) -> str:
        return lang.detect(environ, lambda: system)

    def test_forcing_variable_comes_first(self) -> None:
        self.assertEqual(self.detect(PROJINIT_LANGUAGE="en", LC_ALL="ko_KR.UTF-8"), "en")
        self.assertEqual(self.detect(PROJINIT_LANGUAGE="ko", LANG="en_US.UTF-8"), "ko")
        self.assertEqual(self.detect(PROJINIT_LANGUAGE="fr", LANG="ko_KR.UTF-8"), "ko")

    def test_first_locale_variable_that_is_set_decides(self) -> None:
        self.assertEqual(self.detect(LC_ALL="ko_KR.UTF-8", LC_MESSAGES="en_US", LANG="en_US"), "ko")
        self.assertEqual(self.detect(LC_ALL="", LC_MESSAGES="en_US.UTF-8", LANG="ko_KR"), "en")
        self.assertEqual(self.detect(LANG="ko"), "ko")
        self.assertEqual(self.detect("Korean_Korea", LANG="de_DE.UTF-8"), "en")

    def test_c_and_posix_count_as_unset(self) -> None:
        self.assertEqual(self.detect(LC_ALL="C", LC_MESSAGES="POSIX", LANG="ko_KR.UTF-8"), "ko")
        self.assertEqual(self.detect("ko_KR", LC_ALL="C.UTF-8", LANG="C"), "ko")

    def test_operating_system_comes_last(self) -> None:
        self.assertEqual(self.detect("Korean_Korea"), "ko")
        self.assertEqual(self.detect("ko_KR"), "ko")
        self.assertEqual(self.detect("English_United States"), "en")

    def test_unknown_is_english(self) -> None:
        self.assertEqual(self.detect(""), "en")
        self.assertEqual(self.detect(LANG="kok_IN"), "en")

    def test_reads_the_real_environment_by_default(self) -> None:
        with mock.patch.dict(os.environ, {"PROJINIT_LANGUAGE": "en"}):
            self.assertEqual(lang.detect(), "en")

    def test_tests_run_in_korean(self) -> None:
        self.assertEqual(os.environ["PROJINIT_LANGUAGE"], "ko")
        self.assertEqual(lang.detect(), "ko")


class CurrentTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Language.md#23-지금-언어"""

    def test_current_is_the_computers_language_until_one_is_used(self) -> None:
        self.assertEqual(lang.current(), "ko")
        with mock.patch.dict(os.environ, {"PROJINIT_LANGUAGE": "en"}):
            self.assertEqual(lang.current(), "en")
            lang.use("ko")
            self.assertEqual(lang.current(), "ko")
            lang.use(None)
            self.assertEqual(lang.current(), "en")

    def test_use_refuses_an_unknown_language(self) -> None:
        with self.assertRaises(ValueError):
            lang.use("fr")
        self.assertEqual(lang.current(), "ko")

    def test_using_puts_the_earlier_language_back(self) -> None:
        with lang.using("en"):
            self.assertEqual(lang.current(), "en")
            with self.assertRaises(RuntimeError), lang.using("ko"):
                raise RuntimeError
            self.assertEqual(lang.current(), "en")
        self.assertEqual(lang.current(), "ko")

    def test_reading_the_settings_makes_their_language_current(self) -> None:
        self.write(CONFIG_FILE, '[projinit]\nlanguage = "en"\n')
        self.assertEqual(load_project(self.root).config.language, "en")
        self.assertEqual(lang.current(), "en")
        self.write(CONFIG_FILE, "[projinit]\n")
        load_config(self.root)
        self.assertEqual(lang.current(), "ko")

    def test_a_folder_without_settings_leaves_the_current_language(self) -> None:
        lang.use("en")
        self.assertEqual(load_config(self.root / "none").language, "ko")
        self.assertEqual(lang.current(), "en")


class TablesTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Language.md#9-구현"""

    def test_words_are_the_table_of_the_current_language(self) -> None:
        self.assertIs(lang.words(), ko.WORDS)
        with lang.using("en"):
            self.assertIs(lang.words(), en.WORDS)
        self.assertIsInstance(ko.WORDS, Words)
        self.assertIsInstance(en.WORDS, Words)

    def test_korean_message_is_its_key_with_the_values(self) -> None:
        self.assertEqual(lang.t("{id}: 기록 조각이 이미 있음", id="M1-T1"), "M1-T1: 기록 조각이 이미 있음")

    def test_english_message_comes_from_the_table_or_stays_korean(self) -> None:
        with lang.using("en"), mock.patch.dict(en.MESSAGES, {"{id}: 있음": "{id}: exists"}):
            self.assertEqual(lang.t("{id}: 있음", id="I3"), "I3: exists")
            self.assertEqual(lang.t("{id}: 없음", id="I3"), "I3: 없음")

    def test_every_language_has_a_name_and_tables(self) -> None:
        self.assertEqual(lang.LANGUAGES, ("ko", "en"))
        self.assertEqual(set(lang.NAMES), set(lang.LANGUAGES))
        self.assertIn(lang.DEFAULT, lang.LANGUAGES)


class SettingTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Language.md#21-설정-키"""

    def test_language_defaults_to_korean(self) -> None:
        self.assertEqual(Config().language, "ko")
        self.write(CONFIG_FILE, '[projinit]\nversion = "0.14.0"\n')
        self.assertEqual(load_config(self.root).language, "ko")

    def test_reads_both_languages(self) -> None:
        for language in ("ko", "en"):
            self.write(CONFIG_FILE, f'[projinit]\nlanguage = "{language}"\n')
            self.assertEqual(load_config(self.root).language, language)

    def test_other_values_are_settings_errors(self) -> None:
        for value in ('"fr"', '"KO"', '""', "1", '["ko"]'):
            with self.subTest(value=value):
                self.write(CONFIG_FILE, f"[projinit]\nlanguage = {value}\n")
                with self.assertRaises(ConfigError):
                    load_config(self.root)
                self.assertEqual(lang.current(), "ko")


class FolderTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Language.md#3-폴더-구조"""

    def test_templates_live_in_the_folder_of_their_language(self) -> None:
        self.assertEqual(template.template_dir(), template.TEMPLATES_ROOT / "ko")
        self.assertTrue((template.template_dir() / "knowledge/procedural/TaskRule.md").is_file())
        self.assertEqual(template.template_dir("en"), template.TEMPLATES_ROOT / "en")
        with lang.using("en"):
            self.assertEqual(template.template_dir(), template.TEMPLATES_ROOT / "en")

    def test_nothing_but_language_folders_is_in_the_template_root(self) -> None:
        names = {path.name for path in template.TEMPLATES_ROOT.iterdir() if path.name not in (".DS_Store", "__pycache__")}
        self.assertLessEqual(names, set(lang.LANGUAGES))
        self.assertIn("ko", names)

    def test_render_reads_the_current_language(self) -> None:
        root = self.root / "templates"
        for language in lang.LANGUAGES:
            self.write(f"templates/{language}/a.md", f"{language} {{{{x}}}}\n")
        with mock.patch.object(template, "TEMPLATES_ROOT", root):
            self.assertEqual(template.render("a.md", {"x": "1"}), "ko 1\n")
            with lang.using("en"):
                self.assertEqual(template.render("a.md", {"x": "1"}), "en 1\n")

    def test_help_topics_come_from_the_current_language(self) -> None:
        self.assertEqual(guide.help_dir(), guide.HELP_DIR / "ko")
        self.assertEqual(guide.topic_path("start"), guide.HELP_DIR / "ko" / "start.md")
        for language in lang.LANGUAGES:
            self.write(f"help/{language}/start.md", "# 제목\n")
        with mock.patch.object(guide, "HELP_DIR", self.root / "help"), lang.using("en"):
            self.assertEqual(guide.topic_path("start"), self.root / "help/en/start.md")

    def test_help_falls_back_to_korean_without_a_folder_for_the_language(self) -> None:
        self.write("help/ko/start.md", "# 제목\n")
        with mock.patch.object(guide, "HELP_DIR", self.root / "help"), lang.using("en"):
            self.assertEqual(guide.help_dir(), self.root / "help/ko")


class _InitCase(RepoTestCase):
    def run_main(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), *args])
        return code, output.getvalue()

    def with_english_templates(self) -> None:
        """Give the package an English template folder: a copy of the Korean one with one changed rule document."""
        root = self.root.parent / (self.root.name + "-templates")
        self.addCleanup(shutil.rmtree, root, True)
        for language in lang.LANGUAGES:
            shutil.copytree(template.TEMPLATES_ROOT / "ko", root / language)
        rule = root / "en/knowledge/procedural/CodeRule.md"
        rule.write_text(rule.read_text(encoding="utf-8") + "\nEnglish.\n", encoding="utf-8", newline="\n")
        patch = mock.patch.object(template, "TEMPLATES_ROOT", root)
        patch.start()
        self.addCleanup(patch.stop)


class InitLanguageTest(_InitCase):
    """@doc: knowledge/semantic/design/Language.md#22-초기화할-때-고르기"""

    def test_given_language_is_written_and_told(self) -> None:
        code, output = self.run_main("--language", "ko")
        self.assertEqual(code, 0, output)
        self.assertIn('\nlanguage = "ko"\n', (self.root / CONFIG_FILE).read_text(encoding="utf-8"))
        self.assertEqual(load_config(self.root).language, "ko")
        self.assertIn(language_note("ko"), output.splitlines())

    def test_without_a_language_the_computers_is_used(self) -> None:
        with mock.patch.dict(os.environ, {"PROJINIT_LANGUAGE": "", "LC_ALL": "ko_KR.UTF-8"}):
            code, output = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertEqual(load_config(self.root).language, "ko")
        self.assertIn(language_note("ko"), output.splitlines())

    def test_a_language_without_templates_fails_and_writes_nothing(self) -> None:
        self.with_english_templates()
        shutil.rmtree(template.TEMPLATES_ROOT / "en")
        for args, environ in ((("--language", "en"), {}), ((), {"PROJINIT_LANGUAGE": "en"})):
            with self.subTest(args=args), mock.patch.dict(os.environ, environ):
                code, output = self.run_main(*args)
                self.assertEqual(code, 1, output)
                self.assertIn("templates/en", output)
                # The message is in the language chosen so far: Korean with --language, English from the environment.
                self.assertIn("English (en)" if environ else "English(en)", output)
                self.assertEqual(list(self.root.iterdir()), [])
        with self.assertRaises(InitError):
            init_project(self.root, None, language="en")
        self.assertEqual(lang.current(), "ko")

    def test_unknown_language_is_refused(self) -> None:
        with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()), mock.patch("sys.stderr", io.StringIO()):
            main(["--root", str(self.root), "--language", "fr"])
        with self.assertRaises(InitError):
            init_project(self.root, None, language="fr")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_english_project_is_made_from_the_english_folder(self) -> None:
        self.with_english_templates()
        code, output = self.run_main("--language", "en")
        self.assertEqual(code, 0, output)
        self.assertEqual(load_config(self.root).language, "en")
        self.assertEqual(lang.current(), "en")
        self.assertTrue((self.root / "knowledge/procedural/CodeRule.md").read_text(encoding="utf-8").endswith("\nEnglish.\n"))
        self.assertIn(language_note("en"), output.splitlines())
        self.assertEqual(check_common_files(load_project(self.root)), [])

    def test_refresh_does_not_choose_a_language(self) -> None:
        self.assertEqual(self.run_main("--language", "ko")[0], 0)
        code, output = self.run_main("--refresh-common", "--language", "ko")
        self.assertEqual(code, 1, output)
        self.assertIn("--language", output)
        with mock.patch.dict(os.environ, {"PROJINIT_LANGUAGE": "en"}):
            code, output = self.run_main("--refresh-common")
        self.assertEqual(code, 0, output)
        self.assertEqual(output.splitlines()[-1], "init: 공통 문서 0개를 다시 씀")

    def test_old_project_without_the_key_stays_korean(self) -> None:
        self.assertEqual(self.run_main()[0], 0)
        path = self.root / CONFIG_FILE
        lines = [line for line in path.read_text(encoding="utf-8").splitlines() if "language" not in line and "언어" not in line]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        with mock.patch.dict(os.environ, {"PROJINIT_LANGUAGE": "en"}):
            project = load_project(self.root)
            self.assertEqual(project.config.language, "ko")
            self.assertEqual(check_common_files(project), [])
            code, output = self.run_main("--refresh-common")
        self.assertEqual(code, 0, output)
        self.assertNotIn("language", path.read_text(encoding="utf-8"))


class ChangedLanguageTest(_InitCase):
    """@doc: knowledge/semantic/design/Language.md#24-언어를-바꾸려-할-때"""

    def set_language(self, language: str) -> None:
        path = self.root / CONFIG_FILE
        text = path.read_text(encoding="utf-8")
        path.write_text(re.sub(r'language = "\w+"', f'language = "{language}"', text), encoding="utf-8", newline="\n")

    def messages(self) -> list[tuple[str, str]]:
        problems = check_common_files(load_project(self.root))
        return [(Path(problem.path).relative_to(self.root).as_posix(), problem.message) for problem in problems]

    def test_a_language_without_templates_is_one_problem_on_the_settings(self) -> None:
        self.with_english_templates()
        shutil.rmtree(template.TEMPLATES_ROOT / "en")
        self.assertEqual(self.run_main("--language", "ko")[0], 0)
        self.set_language("en")
        messages = self.messages()
        self.assertEqual([path for path, _ in messages], [CONFIG_FILE])
        # The settings now say English, so the message is in English.
        self.assertIn('No templates for language = "en"', messages[0][1])
        self.assertIn("Changing the language after init is not supported", messages[0][1])

    def test_documents_of_the_other_language_are_one_problem_on_the_settings(self) -> None:
        self.with_english_templates()
        self.assertEqual(self.run_main("--language", "ko")[0], 0)
        self.assertEqual(self.messages(), [])
        self.set_language("en")
        messages = self.messages()
        self.assertEqual([path for path, _ in messages], [CONFIG_FILE])
        self.assertIn('comes from the "ko" templates', messages[0][1])
        self.assertIn("Changing the language after init is not supported", messages[0][1])
        self.set_language("ko")
        self.assertEqual(self.messages(), [])

