"""Tests for the team settings.

@doc: knowledge/semantic/design/Checkers.md#19-팀-설정
"""

import io
import os
import stat
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout

from tests.support import RepoTestCase
from projinit.config import ConfigError, Role, TeamConfig, load_config, load_project
from projinit import team as team_module
from projinit.team import EXPERIMENTAL_NOTICE, lead_paths, main, matches, replace_team_section, shared_read, unowned_files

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
            TeamConfig(True, (), (), "haiku", slots=4, roles=(Role("api", "API", ("src/api/**",), ("docs/**",), "", "worker-1"),)),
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
            '[team.roles.worker-3]\npaths = ["a"]\n': "worker-3은 작업자 칸의 이름이라 역할 이름으로 쓸 수 없음",
            "[team]\nslots = 0\n": "team.slots는 1 이상의 정수여야 함",
            '[team]\nslots = "2"\n': "team.slots는 1 이상의 정수여야 함",
            '[team]\nslots = 2\n\n[team.roles.api]\npaths = ["a"]\nslot = "worker-3"\n': "역할 api의 slot worker-3은 작업자 칸(worker-1 ~ worker-2)이 아님",
            '[team.roles.api]\npaths = ["a"]\nslot = "worker-1"\n\n[team.roles.web]\npaths = ["b"]\nslot = "worker-1"\n': "작업자 칸 worker-1을 두 역할이 씀",
            '[team]\nslots = 1\n\n[team.roles.api]\npaths = ["a"]\n\n[team.roles.web]\npaths = ["b"]\n': "역할 2개가 작업자 칸 1개보다 많음. team.slots를 늘린다",
            '[team]\nsecond_agent = "gemini"\n': "모르는 second_agent: gemini (빈 값이나 codex 중에서 고른다)",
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
        self.assertIn("projinit.toml", lead_paths(project))
        self.config_with('[team.roles.api]\npaths = ["a"]\n\n[team.roles.web]\npaths = ["b"]\nslot = "worker-1"\n')
        roles = load_project(self.root).config.team.roles
        self.assertEqual([(role.name, role.slot) for role in roles], [("api", "worker-2"), ("web", "worker-1")])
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
        team = TeamConfig(True, roles=(Role("api", "API \"v1\"", ("src/**",), slot="worker-1"),))
        result = replace_team_section(text, team)
        self.assertNotIn("old", result)
        self.assertTrue(result.startswith('[projinit]\nagents = ["claude"]\n\n# 팀\n\n[team]\nenabled = true\n'))
        self.assertIn('[team.roles.api]\ndescription = "API \\"v1\\""\npaths = ["src/**"]\nread = []\nmodel = ""\nslot = "worker-1"\n\n[template]\n', result)
        self.assertIn("\nslots = 4\n", result)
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
        self.assertIn("role api (worker-1): paths src/api/**, tests/api/** (API)", output)
        code, output = self.run_team("role", "add", "api", "--read", "docs/**", "--model", "haiku")
        self.assertIn("role api (worker-1): paths src/api/**, tests/api/**; read docs/**; model haiku (API)", output)
        self.assertIn("작업자 칸: worker-1, worker-2, worker-3, worker-4", output)
        code, output = self.run_team("role", "add", "web", "--paths", "web/**", "--slot", "worker-3")
        self.assertIn("role web (worker-3): paths web/**", output)
        self.assertIn("role ops (worker-2)", self.run_team("role", "add", "ops", "--paths", "ops/**")[1])
        self.assertEqual(self.run_team("set", "--slots", "3")[0], 0)
        code, output = self.run_team("role", "add", "more", "--paths", "x/**")
        self.assertEqual(code, 1)
        self.assertIn("빈 작업자 칸 없음", output)
        code, output = self.run_team("set", "--slots", "2")
        self.assertEqual(code, 1)
        self.assertIn("설정 오류: 역할 web의 slot worker-3은 작업자 칸", output)
        for name in ("web", "ops"):
            self.run_team("role", "remove", name)
        self.assertEqual(self.run_team("role", "add", "web")[0], 1)
        before = (self.root / "projinit.toml").read_text(encoding="utf-8")
        code, output = self.run_team("role", "add", "evaluator", "--paths", "x")
        self.assertEqual(code, 1)
        self.assertIn("설정 오류: evaluator는 평가자의 고정 이름", output)
        self.assertEqual((self.root / "projinit.toml").read_text(encoding="utf-8"), before)
        self.assertEqual(self.run_team("role", "remove", "api")[0], 0)
        self.assertEqual(load_config(self.root).team.roles, ())
        self.assertEqual(self.run_team("role", "remove", "api")[0], 1)
        code, output = self.run_team("set", "--lead-paths", "knowledge/**", "--evaluator-model", "haiku")
        self.assertEqual(code, 0)
        self.assertIn("lead_paths = knowledge/**", output)
        self.assertEqual(load_config(self.root).team.evaluator_model, "haiku")
        self.run_team("set", "--lead-paths")
        self.assertEqual(load_config(self.root).team.lead_paths, ())
        self.assertIn('repository = "git@github.com:me/demo.git"', (self.root / "projinit.toml").read_text(encoding="utf-8"))

    def test_isolation_is_set_kept_and_shown(self) -> None:
        """@doc: knowledge/semantic/design/Team.md#165-테스트"""
        self.write("projinit.toml", BASE)
        code, output = self.run_team()
        self.assertEqual(code, 0)
        self.assertTrue(output.startswith(f"team: {EXPERIMENTAL_NOTICE}\n"))
        self.assertIn("isolation = none\n", output)
        code, output = self.run_team("set", "--isolation", "worktree")
        self.assertEqual(code, 0)
        self.assertIn('isolation = worktree (Agent 도구에 isolation: "worktree"를 넘겨 띄운다)', output)
        self.run_team("role", "add", "api", "--paths", "src/api/**")
        self.assertEqual(load_config(self.root).team.isolation, "worktree")
        self.assertIn('\nisolation = "worktree"\n', (self.root / "projinit.toml").read_text(encoding="utf-8"))
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["--root", str(self.root), "set", "--isolation", "docker"])
        self.assertEqual(self.run_team("set", "--isolation", "none")[0], 0)
        self.assertEqual(load_config(self.root).team.isolation, "none")


class TeamSwitchTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기"""

    def test_team_on_and_off_rewrite_hooks_skills_and_agents(self) -> None:
        import json as json_module

        from projinit.check_template import check_common_files, check_skills, check_team_agents
        from projinit.init import init_project

        init_project(self.root, "git@github.com:me/demo.git")
        settings = self.root / ".claude/settings.json"
        before = settings.read_text(encoding="utf-8")
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["--root", str(self.root), "role", "add", "api", "--paths", "src/api/**"]), 0)
            self.assertEqual(main(["--root", str(self.root), "on"]), 0)
        self.assertIn("다시 씀: .claude/settings.json", output.getvalue())
        self.assertIn("team: 여러 작업을 함께 맡기도록 PR 단위를 milestone으로 바꿨다", output.getvalue())
        self.assertIn(f"team: {EXPERIMENTAL_NOTICE}", output.getvalue())
        self.assertEqual(load_project(self.root).config.pr_unit, "milestone")
        hooks = json_module.loads(settings.read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(sorted(hooks), ["PostToolUse", "PreToolUse", "SessionStart", "Stop", "SubagentStart", "SubagentStop"])
        guard_command = hooks["PreToolUse"][0]["hooks"][0]["command"]
        self.assertTrue(guard_command.startswith('cd "$CLAUDE_PROJECT_DIR" && '))
        self.assertTrue(guard_command.endswith(' team-guard "$CLAUDE_PROJECT_DIR"'))
        self.assertEqual([group["hooks"][0]["command"].split()[-2] for group in hooks["SubagentStart"]], ["team-board", "team-report"])
        for relative in (".claude/skills/team-assign/SKILL.md", ".claude/skills/team-review/SKILL.md", ".claude/agents/worker-1.md", ".claude/agents/evaluator.md"):
            self.assertTrue((self.root / relative).is_file(), relative)
        for relative in (".claude/skills/team-assign/SKILL.md", ".claude/skills/team-review/SKILL.md", ".claude/skills/team-setup/SKILL.md"):
            self.assertIn(EXPERIMENTAL_NOTICE, (self.root / relative).read_text(encoding="utf-8"), relative)
        project = load_project(self.root)
        self.assertEqual(check_common_files(project) + check_skills(project) + check_team_agents(project), [])
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--root", str(self.root), "off"]), 0)
        self.assertEqual(settings.read_text(encoding="utf-8"), before)
        for relative in (".claude/skills/team-assign/SKILL.md", ".claude/agents/worker-1.md", ".claude/agents/evaluator.md"):
            self.assertFalse((self.root / relative).exists(), relative)
        self.assertTrue((self.root / ".claude/skills/team-setup/SKILL.md").is_file())
        self.assertEqual(load_config(self.root).team.roles[0].name, "api")

    def test_turning_on_keeps_the_pr_unit_on_a_task_branch(self) -> None:
        from projinit.init import init_project

        subprocess.run(["git", "init", "-q", "-b", "m0-t1-start", str(self.root)], check=True)
        init_project(self.root, "git@github.com:me/demo.git")
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["--root", str(self.root), "on"]), 0)
        self.assertIn("team: PR 단위를 milestone으로 바꾸지 못했다: PR 단위가 milestone이면 태스크 브랜치 대신", output.getvalue())
        self.assertEqual(load_project(self.root).config.pr_unit, "task")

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


class TeamSpecSyncTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화"""

    def run_board_hook(self, event: dict) -> str:
        import json as json_module
        import sys
        from unittest import mock

        from projinit.board import team_board_main

        output = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO(json_module.dumps({"cwd": str(self.root), **event}))), redirect_stdout(output):
            self.assertEqual(team_board_main([]), 0)
        return json_module.loads(output.getvalue())["hookSpecificOutput"]["additionalContext"] if output.getvalue() else ""

    def test_lead_edit_of_team_spec_rewrites_claude_files(self) -> None:
        from projinit.check_template import check_team_agents
        from projinit.init import init_project

        init_project(self.root, "git@github.com:me/demo.git")
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        with redirect_stdout(io.StringIO()):
            main(["--root", str(self.root), "on"])
        config = self.root / "projinit.toml"
        edit = {"hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_input": {"file_path": str(config)}}
        config.write_text(config.read_text(encoding="utf-8").replace("slots = 4", "slots = 2"), encoding="utf-8")
        context = self.run_board_hook(edit)
        self.assertIn("팀 스펙에 맞춰 다시 만들었다: .claude/agents/worker-3.md, .claude/agents/worker-4.md", context)
        self.assertFalse((self.root / ".claude/agents/worker-3.md").exists())
        self.assertEqual(check_team_agents(load_project(self.root)), [])
        self.assertEqual(self.run_board_hook({**edit, "tool_input": {"file_path": str(self.root / "README.md")}}), "")
        self.assertEqual(self.run_board_hook(edit), "")
        config.write_text(config.read_text(encoding="utf-8").replace("[template]", '[team.roles.notes]\npaths = ["notes/**"]\n\n[template]'), encoding="utf-8")
        self.assertIn("projinit.toml", self.run_board_hook(edit))
        self.assertIn('slot = "worker-1"', config.read_text(encoding="utf-8"))
        self.assertEqual(self.run_board_hook(edit), "")
        config.write_text(config.read_text(encoding="utf-8").replace("slots = 2", "slots = 0"), encoding="utf-8")
        self.assertIn("설정 오류: team.slots는 1 이상의 정수여야 함. 팀 스펙을 고친다", self.run_board_hook(edit))
        self.assertTrue((self.root / ".claude/agents/worker-2.md").is_file())
        config.write_text(config.read_text(encoding="utf-8").replace("slots = 0", "slots = 2").replace("enabled = true", "enabled = false"), encoding="utf-8")
        self.assertIn(".claude/settings.json", self.run_board_hook(edit))
        self.assertFalse((self.root / ".claude/agents/worker-1.md").exists())


BOARD = """# blackboard

## 맡긴 일

### M1-T1 → api
- 목표: 판정을 만든다.
- 범위: `src/api.py`
- 완료 조건: 아래를 모두 채운다.
  - 설계대로 판정한다. `knowledge/semantic/design/Judge.md`
  - 코드 `src/api.py`는 문서가 아니다.
- 참고: [판정 설계 2절](../semantic/design/Judge.md#2-규칙), [없는 문서](../semantic/Missing.md), https://example.com/x

```text
### 코드 블록 안의 제목은 절을 끝내지 않는다
```

### M1-T2 → web
- 목표: 다른 일.
- 범위: `web/`
- 완료 조건: 없음
- 참고: [다른 설계](../semantic/design/Other.md)

## 공유 요약

없음
"""

FAKE_CLI = """#!{python}
import pathlib, sys, time
prompt = sys.stdin.read()
pathlib.Path({log!r}).write_text(repr(sys.argv[1:]) + "\\n" + prompt, encoding="utf-8")
mode = {mode!r}
if mode == "fail":
    print("boom", file=sys.stderr)
    sys.exit(3)
if mode == "slow":
    time.sleep(5)
if mode != "empty":
    print("생각 중...", file=sys.stderr)
    print('```json\\n{{"cases": []}}\\n```')
"""


class CounterexamplesTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Team.md#174-구현"""

    def setUp(self) -> None:
        super().setUp()
        self.write("projinit.toml", BASE + '\n[team]\nenabled = true\nsecond_agent = "codex"\n\n[team.roles.api]\npaths = ["src/**"]\n\n[team.roles.web]\npaths = ["web/**"]\n')
        self.write("knowledge/episodic/Board.md", BOARD)
        self.write("knowledge/semantic/design/Judge.md", "# 판정\n")
        self.write("knowledge/semantic/design/Other.md", "# 다른\n")
        self.write("src/api.py", "")
        self.log = self.root / "fake.log"
        self.original = dict(team_module.SECOND_AGENT_COMMANDS)
        self.addCleanup(self.restore)

    def restore(self) -> None:
        team_module.SECOND_AGENT_COMMANDS.clear()
        team_module.SECOND_AGENT_COMMANDS.update(self.original)

    def fake(self, mode: str = "ok") -> None:
        script = self.root.parent / f"fake-codex-{mode}"
        script.write_text(FAKE_CLI.format(python=sys.executable, log=str(self.log), mode=mode), encoding="utf-8")
        script.chmod(script.stat().st_mode | stat.S_IXUSR)
        team_module.SECOND_AGENT_COMMANDS["codex"] = (str(script), "exec", "--sandbox", "read-only", "--ephemeral", "-C", "{root}", "-")

    def run_counter(self, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["--root", str(self.root), "counterexamples", *args])
        return code, out.getvalue(), err.getvalue()

    def test_default_command_is_codex_read_only(self) -> None:
        self.assertEqual(
            self.original["codex"], ("codex", "exec", "--sandbox", "read-only", "--ephemeral", "-C", "{root}", "-")
        )
        self.assertEqual(team_module.COUNTEREXAMPLES_TIMEOUT, 900)

    def test_prints_the_last_answer_and_passes_the_section_and_documents(self) -> None:
        self.fake()
        code, out, err = self.run_counter("M1-T1")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out, '```json\n{"cases": []}\n```\n')
        argv, prompt = self.log.read_text(encoding="utf-8").split("\n", 1)
        self.assertEqual(argv, repr(["exec", "--sandbox", "read-only", "--ephemeral", "-C", str(self.root), "-"]))
        self.assertIn("### M1-T1 → api\n- 목표: 판정을 만든다.", prompt)
        self.assertIn("  - 설계대로 판정한다.", prompt)
        self.assertIn("### 코드 블록 안의 제목은 절을 끝내지 않는다", prompt)
        self.assertNotIn("M1-T2", prompt)
        self.assertNotIn("공유 요약", prompt)
        self.assertIn("## 읽을 문서\n\n- `knowledge/semantic/design/Judge.md`\n- `knowledge/semantic/design/Judge.md#2-규칙`\n\n", prompt)
        self.assertNotIn("src/api.py`\n", prompt.split("## 읽을 문서")[1])
        self.assertNotIn("Missing.md`\n", prompt.split("## 읽을 문서")[1])
        self.assertIn("코드, 테스트", prompt)
        self.assertIn('{"cases": [{"input"', prompt)
        self.assertNotIn("{{", prompt)

    def test_failures_exit_one_with_a_reason(self) -> None:
        self.assertEqual(self.run_counter("M9-T9")[0], 1)
        self.fake()
        code, out, err = self.run_counter("M9-T9")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("blackboard에 맡긴 일이 없다: M9-T9", err)
        team_module.SECOND_AGENT_COMMANDS["codex"] = ("projinit-no-such-cli", "exec", "-")
        code, _, err = self.run_counter("M1-T1")
        self.assertEqual(code, 1)
        self.assertIn("codex CLI가 없다: projinit-no-such-cli", err)
        self.fake("fail")
        code, out, err = self.run_counter("M1-T1")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("codex가 3로 끝났다\nboom", err)
        self.fake("empty")
        code, _, err = self.run_counter("M1-T1")
        self.assertEqual(code, 1)
        self.assertIn("답이 비었다", err)
        self.fake("slow")
        code, out, err = self.run_counter("M1-T1", "--timeout", "0.5")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("codex가 0.5초 안에 끝나지 않았다", err)

    def test_off_exits_one(self) -> None:
        self.fake()
        self.write("projinit.toml", BASE + '\n[team]\nenabled = true\n\n[team.roles.api]\npaths = ["src/**"]\n\n[team.roles.web]\npaths = ["web/**"]\n')
        code, out, err = self.run_counter("M1-T1")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("second_agent가 꺼져 있다", err)
        self.assertFalse(self.log.exists())


class SecondAgentSettingTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Team.md#174-구현"""

    def run_team(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), *args])
        return code, output.getvalue()

    def test_set_show_and_write_second_agent(self) -> None:
        self.write("projinit.toml", BASE + '\n[team]\nenabled = true\n')
        code, output = self.run_team()
        self.assertIn("second_agent = 없음 (꺼짐)\n", output)
        self.assertEqual(load_config(self.root).team.second_agent, "")
        code, output = self.run_team("set", "--second-agent", "codex")
        self.assertEqual(code, 0)
        self.assertIn("second_agent = codex\n", output)
        self.assertIn("다시 씀: .claude/agents/evaluator.md", output)
        text = (self.root / "projinit.toml").read_text(encoding="utf-8")
        self.assertIn('\nevaluator_model = ""\nsecond_agent = "codex"\n', text)
        self.assertEqual(load_config(self.root).team.second_agent, "codex")
        self.run_team("set", "--slots", "2")
        self.assertEqual(load_config(self.root).team.second_agent, "codex")
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["--root", str(self.root), "set", "--second-agent", "gemini"])
        self.assertEqual(self.run_team("set", "--second-agent", "none")[0], 0)
        self.assertEqual(load_config(self.root).team.second_agent, "")
        self.assertIn('\nsecond_agent = ""\n', (self.root / "projinit.toml").read_text(encoding="utf-8"))

    def test_evaluator_definition_with_and_without_second_agent(self) -> None:
        from projinit.template import team_agent_files

        self.write("projinit.toml", BASE.replace('agents = ["claude"]', 'agents = ["claude"]\ncommand = "uv run projinit"') + '\n[team]\nenabled = true\n')
        off = team_agent_files(load_project(self.root))[".claude/agents/evaluator.md"]
        self.write("projinit.toml", BASE.replace('agents = ["claude"]', 'agents = ["claude"]\ncommand = "uv run projinit"') + '\n[team]\nenabled = true\nsecond_agent = "codex"\n')
        on = team_agent_files(load_project(self.root))[".claude/agents/evaluator.md"]
        self.assertNotIn("counterexamples", off)
        self.assertNotIn("{{", off + on)
        self.assertIn("바꾼 코드와 작업자의 테스트를 열기 전에", off)
        self.assertIn("꼴마다 예를 하나만", off)
        self.assertIn("앞서 지은 반례를 먼저 모두 다시 돌려", off)
        self.assertIn("반례 수(자기 것, 다른 에이전트의 것)", off)
        step = "그런 규칙이 없는 일은 건너뛴다."
        self.assertIn(step + "\n  3. ", off)
        self.assertIn(step + " 반례를 짓기 전에 `uv run projinit team counterexamples <작업 ID>`를 Bash의 백그라운드", on)
        self.assertIn("그 명령이 1로 끝나면 자기 반례로만 평가하고 `확인한 것`에 그렇게 적는다.\n  3. ", on)
        self.assertEqual(on.count("\n"), off.count("\n"))
