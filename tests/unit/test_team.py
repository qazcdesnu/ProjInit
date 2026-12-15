"""Tests for the team settings.

@doc: knowledge/semantic/design/Checkers.md#19-팀-설정
"""

import io
import subprocess
from contextlib import redirect_stdout

from tests.support import RepoTestCase
from projinit.config import ConfigError, Role, TeamConfig, load_config, load_project
from projinit.team import lead_paths, main, matches, replace_team_section, shared_read, unowned_files

BASE = """[projinit]
agents = ["claude"]

[template]
repository = "git@github.com:me/demo.git"
"""


class TeamSettingsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#19-팀-설정"""

    def config_with(self, team: str):
        self.write("projinit.toml", BASE + "\n" + team)
        return load_config(self.root)

    def test_reads_team_and_roles(self) -> None:
        config = self.config_with(
            '[team]\nenabled = true\nevaluator_model = "haiku"\n\n'
            '[team.roles.api]\ndescription = "API"\npaths = ["src/api/**"]\nread = ["docs/**"]\n'
        )
        self.assertEqual(
            config.team,
            TeamConfig(True, (), (), "haiku", (Role("api", "API", ("src/api/**",), ("docs/**",), ""),)),
        )
        self.assertEqual(load_config(self.root.parent / "missing").team, TeamConfig())

    def test_reports_team_setting_errors(self) -> None:
        cases = {
            '[team]\nenabled = "yes"\n': "team.enabled는 true나 false여야 함",
            "[team]\ncolor = 1\n": "모르는 키: team.color",
            '[team.roles.Api]\npaths = ["a"]\n': "역할 이름 형식 오류: Api (영문 소문자·숫자·-)",
            '[team.roles.evaluator]\npaths = ["a"]\n': "evaluator는 평가자의 고정 이름이라 역할 이름으로 쓸 수 없음",
            "[team.roles.api]\npaths = []\n": "역할 api의 paths가 비었음",
            '[team.roles.api]\npaths = ["a"]\nsize = "1"\n': "모르는 키: team.roles.api.size",
        }
        for text, message in cases.items():
            with self.subTest(text=text), self.assertRaises(ConfigError) as caught:
                self.config_with(text)
            self.assertEqual(str(caught.exception), message)
        self.write("projinit.toml", '[projinit]\nagents = ["codex"]\n\n[team]\nenabled = true\n')
        with self.assertRaises(ConfigError) as caught:
            load_config(self.root)
        self.assertEqual(str(caught.exception), "팀은 Claude Code에서만 쓴다: projinit.agents에 claude가 있어야 함")

    def test_globs_and_default_scopes(self) -> None:
        self.assertTrue(matches("src/api/a.py", ("src/api/**",)))
        self.assertTrue(matches("src/api/deep/a.py", ("src/**/a.py",)))
        self.assertTrue(matches("src/a.py", ("src/**/a.py",)))
        self.assertFalse(matches("src/api/a.py", ("src/*.py",)))
        self.assertTrue(matches("README.md", ("README.md",)))
        self.assertFalse(matches("README.md.bak", ("README.md",)))
        self.config_with("")
        project = load_project(self.root)
        self.assertIn("knowledge/episodic/**", lead_paths(project))
        self.assertIn("knowledge/episodic/Board.md", shared_read(project))
        self.config_with('[team]\nlead_paths = ["docs/**"]\n')
        self.assertEqual(lead_paths(load_project(self.root)), ("docs/**",))

    def test_unowned_files(self) -> None:
        self.config_with('[team.roles.api]\npaths = ["src/**"]\n')
        for relative in ("src/a.py", "knowledge/index.md", "README.md"):
            self.write(relative, "x\n")
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(["git", "-C", str(self.root), "add", "-A"], check=True)
        self.assertEqual(unowned_files(load_project(self.root)), ["README.md"])

    def test_replace_team_section_keeps_other_tables(self) -> None:
        text = BASE.replace("[template]", "# 팀\n[team]\nenabled = true\n\n[team.roles.old]\npaths = [\"x\"]\n\n[template]")
        team = TeamConfig(True, roles=(Role("api", "API \"v1\"", ("src/**",)),))
        result = replace_team_section(text, team)
        self.assertNotIn("old", result)
        self.assertTrue(result.startswith('[projinit]\nagents = ["claude"]\n\n# 팀\n\n[team]\nenabled = true\n'))
        self.assertIn('[team.roles.api]\ndescription = "API \\"v1\\""\npaths = ["src/**"]\nread = []\nmodel = ""\n\n[template]\n', result)
        self.write("projinit.toml", result)
        self.assertEqual(load_config(self.root).team, team)
        self.assertTrue(replace_team_section("", TeamConfig()).startswith("[team]\nenabled = false\n"))

    def run_team(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), *args])
        return code, output.getvalue()

    def test_role_commands(self) -> None:
        self.write("projinit.toml", BASE)
        code, output = self.run_team("role", "add", "api", "--paths", "src/api/**", "tests/api/**", "--description", "API")
        self.assertEqual(code, 0)
        self.assertIn("role api: paths src/api/**, tests/api/** (API)", output)
        code, output = self.run_team("role", "add", "api", "--read", "docs/**")
        self.assertIn("role api: paths src/api/**, tests/api/**; read docs/** (API)", output)
        self.assertEqual(self.run_team("role", "add", "web")[0], 1)
        before = (self.root / "projinit.toml").read_text()
        code, output = self.run_team("role", "add", "evaluator", "--paths", "x")
        self.assertEqual(code, 1)
        self.assertIn("설정 오류: evaluator는 평가자의 고정 이름", output)
        self.assertEqual((self.root / "projinit.toml").read_text(), before)
        self.assertEqual(self.run_team("role", "remove", "api")[0], 0)
        self.assertEqual(load_config(self.root).team.roles, ())
        self.assertEqual(self.run_team("role", "remove", "api")[0], 1)
        code, output = self.run_team("set", "--lead-paths", "knowledge/**", "--evaluator-model", "haiku")
        self.assertEqual(code, 0)
        self.assertIn("lead_paths = knowledge/**", output)
        self.assertEqual(load_config(self.root).team.evaluator_model, "haiku")
        self.run_team("set", "--lead-paths")
        self.assertEqual(load_config(self.root).team.lead_paths, ())
        self.assertIn('repository = "git@github.com:me/demo.git"', (self.root / "projinit.toml").read_text())


class TeamSwitchTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기"""

    def test_team_on_and_off_rewrite_hooks_skills_and_agents(self) -> None:
        import json as json_module

        from projinit.check_template import check_common_files, check_skills, check_team_agents
        from projinit.init import init_project

        init_project(self.root, "git@github.com:me/demo.git")
        settings = self.root / ".claude/settings.json"
        before = settings.read_text()
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["--root", str(self.root), "role", "add", "api", "--paths", "src/api/**"]), 0)
            self.assertEqual(main(["--root", str(self.root), "on"]), 0)
        self.assertIn("다시 씀: .claude/settings.json", output.getvalue())
        hooks = json_module.loads(settings.read_text())["hooks"]
        self.assertEqual(sorted(hooks), ["PostToolUse", "PreToolUse", "SessionStart", "Stop", "SubagentStart", "SubagentStop"])
        guard_command = hooks["PreToolUse"][0]["hooks"][0]["command"]
        self.assertTrue(guard_command.startswith('cd "$CLAUDE_PROJECT_DIR" && '))
        self.assertTrue(guard_command.endswith(' team-guard "$CLAUDE_PROJECT_DIR"'))
        self.assertEqual([group["hooks"][0]["command"].split()[-2] for group in hooks["SubagentStart"]], ["team-board", "team-report"])
        for relative in (".claude/skills/team-assign/SKILL.md", ".claude/skills/team-review/SKILL.md", ".claude/agents/api.md", ".claude/agents/evaluator.md"):
            self.assertTrue((self.root / relative).is_file(), relative)
        project = load_project(self.root)
        self.assertEqual(check_common_files(project) + check_skills(project) + check_team_agents(project), [])
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--root", str(self.root), "off"]), 0)
        self.assertEqual(settings.read_text(), before)
        for relative in (".claude/skills/team-assign/SKILL.md", ".claude/agents/api.md", ".claude/agents/evaluator.md"):
            self.assertFalse((self.root / relative).exists(), relative)
        self.assertTrue((self.root / ".claude/skills/team-setup/SKILL.md").is_file())
        self.assertEqual(load_config(self.root).team.roles[0].name, "api")

    def test_init_with_team(self) -> None:
        from projinit.init import main as init_main

        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(init_main(["--root", str(self.root), "--repository", "git@github.com:me/demo.git", "--team"]), 0)
        self.assertTrue(load_config(self.root).team.enabled)
        self.assertIn("만듦: .claude/agents/evaluator.md", output.getvalue())
        other = self.root / "codex-only"
        other.mkdir()
        with redirect_stdout(io.StringIO()) as printed:
            self.assertEqual(init_main(["--root", str(other), "--agent", "codex", "--team"]), 1)
        self.assertIn("팀은 Claude Code에서만 쓴다", printed.getvalue())
