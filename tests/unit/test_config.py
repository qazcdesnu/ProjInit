"""Tests for reading the project settings file.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import io
from contextlib import redirect_stdout

from tests.support import RepoTestCase
from projinit.check_docs import main as check_docs_main
from projinit.config import Config, ConfigError, load_config, load_project, settings_keys


class ConfigTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_defaults_without_a_settings_file(self) -> None:
        self.assertEqual(load_config(self.root), Config())
        self.assertEqual(Config().code_roots, ("src", "tests"))

    def test_reads_settings(self) -> None:
        self.write(
            "projinit.toml",
            '[projinit]\nversion = "0.2.0"\n\n[paths]\nknowledge = "doc"\ncode_roots = ["lib"]\n\n'
            '[check]\ncommands = ["cargo test"]\ncommit_baseline = "abc1234"\n',
        )
        config = load_config(self.root)
        self.assertEqual((config.version, config.knowledge, config.entry), ("0.2.0", "doc", "AGENTS.md"))
        self.assertEqual((config.code_roots, config.check_commands), (("lib",), ("cargo test",)))
        self.assertEqual(config.commit_baseline, "abc1234")

    def test_reuse_of_passed_commands_is_on_unless_turned_off(self) -> None:
        self.write("projinit.toml", "[check]\ncommands = []\n")
        self.assertIs(load_config(self.root).reuse_passed, True)
        self.write("projinit.toml", "[check]\nreuse_passed = false\n")
        self.assertIs(load_config(self.root).reuse_passed, False)

    def test_reports_bad_settings(self) -> None:
        cases = {
            "[paths]\nknowledge = \n": "TOML 형식 오류",
            "[paths]\ndoc = \"x\"\n": "모르는 키: paths.doc",
            "[extra]\nx = 1\n": "모르는 키: extra.x",
            "name = \"x\"\n": "모르는 키: name",
            "[paths]\nknowledge = 3\n": "paths.knowledge는 문자열이어야 함",
            "[paths]\ndocs = \"docs\"\n": "paths.docs는 paths.knowledge로 바뀜",
            "[check]\ncommands = \"cargo test\"\n": "check.commands는 문자열 목록이어야 함",
            "[check]\nreuse_passed = \"no\"\n": "check.reuse_passed는 true나 false여야 함",
        }
        for text, message in cases.items():
            self.write("projinit.toml", text)
            with self.assertRaises(ConfigError, msg=text) as raised:
                load_config(self.root)
            self.assertIn(message, str(raised.exception))
        self.write("projinit.toml", "[paths]\n\nknowledge = \n")
        with self.assertRaises(ConfigError) as raised:
            load_config(self.root)
        self.assertEqual(raised.exception.line, 3)

    def test_project_paths(self) -> None:
        self.write("projinit.toml", '[paths]\nknowledge = "doc"\nentry = "AGENTS.md"\ncode_roots = ["a", "b"]\n')
        project = load_project(self.root)
        self.assertEqual(project.knowledge_dir, self.root / "doc")
        self.assertEqual(project.doc_path("Roadmap.md"), self.root / "doc" / "prospective" / "Roadmap.md")
        self.assertEqual(project.doc_path("Done-M3.md"), self.root / "doc" / "episodic" / "Done-M3.md")
        self.assertEqual(project.doc_path("Feature.md"), self.root / "doc" / "semantic" / "Feature.md")
        self.assertEqual(project.entry_doc, self.root / "AGENTS.md")
        self.assertEqual(project.index_doc, self.root / "doc" / "index.md")
        self.assertEqual(project.code_roots, [self.root / "a", self.root / "b"])

    def test_checkers_report_settings_errors(self) -> None:
        self.write("projinit.toml", "[paths]\nnope = 1\n")
        output = io.StringIO()
        with redirect_stdout(output):
            code = check_docs_main(["--root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertEqual(output.getvalue(), "projinit.toml:1: 설정 오류: 모르는 키: paths.nope\n")

    def test_settings_keys_are_the_keys_the_reader_knows(self) -> None:
        keys = settings_keys()
        self.assertEqual(len(keys), len(set(keys)))
        self.assertTrue({"projinit.language", "workflow.stop_limit", "team.roles", "team.evaluator_model", "integrations.orca.enabled"} <= set(keys))
        for key in keys:
            *tables, name = key.split(".")
            with self.subTest(key=key):
                self.write("projinit.toml", f"[{'.'.join(tables)}]\n{name} = 0\n")
                try:
                    load_config(self.root)
                except ConfigError as error:
                    self.assertNotIn("모르는 키", str(error))
        self.write("projinit.toml", "[team]\nnope = 0\n")
        with self.assertRaisesRegex(ConfigError, "모르는 키: team.nope"):
            load_config(self.root)


class AgentsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#11-설정"""

    def test_agents_default_to_claude(self) -> None:
        project = load_project(self.root)
        self.assertEqual(project.config.agents, ("claude",))
        self.assertEqual(project.entry_docs, (self.root / "AGENTS.md",))

    def test_entry_is_agents_md_for_every_agent(self) -> None:
        self.write("projinit.toml", '[projinit]\nagents = ["claude", "codex"]\n')
        self.assertEqual(load_project(self.root).entry_docs, (self.root / "AGENTS.md",))
        self.write("projinit.toml", '[projinit]\nagents = ["codex"]\n[paths]\nentry = "AGENTS.md"\n')
        self.assertEqual(load_project(self.root).entry_docs, (self.root / "AGENTS.md",))

    def test_host_branches(self) -> None:
        self.assertEqual(load_config(self.root).host_branches, ("claude/*",))
        self.write("projinit.toml", '[workflow]\nhost_branches = ["claude/*", "agent/*"]\n')
        self.assertEqual(load_config(self.root).host_branches, ("claude/*", "agent/*"))
        self.write("projinit.toml", "[workflow]\nhost_branches = []\n")
        self.assertEqual(load_config(self.root).host_branches, ())

    def test_pr_unit(self) -> None:
        self.assertEqual(load_config(self.root).pr_unit, "task")
        self.write("projinit.toml", '[workflow]\npr_unit = "milestone"\n')
        self.assertEqual(load_config(self.root).pr_unit, "milestone")
        self.write("projinit.toml", '[workflow]\npr_unit = "sprint"\n')
        with self.assertRaises(ConfigError) as raised:
            load_config(self.root)
        self.assertIn("모르는 PR 단위: sprint", str(raised.exception))

    def test_question_mode(self) -> None:
        self.assertEqual(load_config(self.root).questions, "now")
        self.write("projinit.toml", '[workflow]\nquestions = "batch"\n')
        self.assertEqual(load_config(self.root).questions, "batch")
        self.write("projinit.toml", '[workflow]\nquestions = "later"\n')
        with self.assertRaises(ConfigError) as raised:
            load_config(self.root)
        self.assertIn("모르는 질문 시점: later", str(raised.exception))

    def test_unknown_agent_is_a_config_error(self) -> None:
        self.write("projinit.toml", '[projinit]\nagents = ["claude", "cursor"]\n')
        with self.assertRaises(ConfigError) as raised:
            load_config(self.root)
        self.assertIn("모르는 에이전트: cursor", str(raised.exception))


class ParallelSettingsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#11-설정"""

    def test_defaults_and_values(self) -> None:
        config = load_config(self.root)
        self.assertEqual((config.stop_limit, config.team.isolation, config.orca), (3, "none", False))
        self.write("projinit.toml", '[workflow]\nstop_limit = 5\n\n[team]\nisolation = "worktree"\n\n[integrations.orca]\nenabled = true\n')
        config = load_config(self.root)
        self.assertEqual((config.stop_limit, config.team.isolation, config.orca), (5, "worktree", True))

    def test_bad_values(self) -> None:
        for text, message in (
            ("[workflow]\nstop_limit = 0\n", "workflow.stop_limit는 1 이상의 정수여야 함"),
            ('[team]\nisolation = "vm"\n', "모르는 팀 격리 방식: vm"),
            ("[integrations.paradev]\nenabled = true\n", "모르는 키: integrations.paradev"),
            ("[integrations.orca]\nenabled = 1\n", "integrations.orca.enabled는 true나 false여야 함"),
        ):
            self.write("projinit.toml", text)
            with self.assertRaisesRegex(ConfigError, message):
                load_config(self.root)
