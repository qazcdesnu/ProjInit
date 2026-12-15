"""Tests for the role definitions and the team-guard hook.

@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
"""

import io
import json
import sys
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from tests.support import RepoTestCase
from projinit.check_template import check_team_agents
from projinit.config import load_project
from projinit.guard import guard, team_guard_main
from projinit.init import init_project, write_team_agents

TEAM = '\n[team]\nenabled = true\nevaluator_model = "haiku"\n\n[team.roles.api]\ndescription = "API"\npaths = ["src/api/**"]\nread = ["docs/**"]\n'


class GuardTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제"""

    def setUp(self) -> None:
        super().setUp()
        init_project(self.root, "git@github.com:me/demo.git")
        config = self.root / "projinit.toml"
        config.write_text(config.read_text().replace("\n[template]", TEAM + "\n[template]"))
        self.project = load_project(self.root)

    def check(self, tool: str, agent: str | None, **tool_input: str) -> str | None:
        event: dict = {"tool_name": tool, "tool_input": tool_input}
        if agent is not None:
            event.update(agent_id="x1", agent_type=agent)
        return guard(self.project, event)

    def test_writes_and_checks_role_definitions(self) -> None:
        self.write(".claude/agents/mine.md", "---\nname: mine\ndescription: 내 것\n---\n")
        self.write(".claude/agents/old.md", "---\nname: old\n---\n\n<!-- projinit이 projinit.toml의 [team]에서 만든다. 손으로 고치지 않고 projinit team으로 바꾼다. -->\n")
        self.assertEqual(len(check_team_agents(self.project)), 3)
        changed = write_team_agents(self.project)
        self.assertEqual(changed, [".claude/agents/evaluator.md", ".claude/agents/api.md", ".claude/agents/old.md"])
        self.assertEqual(check_team_agents(self.project), [])
        self.assertTrue((self.root / ".claude/agents/mine.md").is_file())
        api = (self.root / ".claude/agents/api.md").read_text()
        self.assertTrue(api.startswith('---\nname: api\ndescription: "API 리드가 blackboard로 맡긴 일을 이 역할의 범위 안에서 한다."\ntools: Read, Grep, Glob, Edit, Write, Bash, Skill\n---\n\n<!--'))
        self.assertIn("- 쓰는 곳: `src/api/**`\n", api)
        self.assertIn("`knowledge/procedural/**`", api)
        self.assertIn(", `docs/**`\n", api)
        evaluator = (self.root / ".claude/agents/evaluator.md").read_text()
        self.assertIn("tools: Read, Grep, Glob, Bash, Skill\nmodel: haiku\n", evaluator)
        (self.root / ".claude/agents/api.md").write_text(api + "고침\n")
        self.assertEqual([p.message for p in check_team_agents(self.project)], ["설정에서 만든 역할 정의와 다름 (init --refresh-common으로 다시 만든다)"])

    def test_lead_writes_only_lead_paths(self) -> None:
        self.assertIsNone(self.check("Write", None, file_path=str(self.root / "knowledge/episodic/Board.md")))
        self.assertIn("리드는 리드 쓰기 범위", self.check("Edit", None, file_path=str(self.root / "src/api/a.py")))
        self.assertIsNone(self.check("Read", None, file_path=str(self.root / "src/api/a.py")))
        self.assertIsNone(self.check("Write", None, file_path="/tmp/outside.txt"))
        self.assertIsNone(self.check("Bash", None, command="git commit -m x"))

    def test_worker_scope(self) -> None:
        self.assertIsNone(self.check("Edit", "api", file_path=str(self.root / "src/api/a.py")))
        self.assertIsNone(self.check("Write", "api", file_path="src/api/new/b.py"))
        self.assertIn("api는 자기 범위", self.check("Write", "api", file_path=str(self.root / "src/web/a.py")))
        self.assertIn("api는 자기 범위", self.check("Write", "api", file_path="/tmp/x.py"))
        for path in ("knowledge/procedural/TaskRule.md", "knowledge/episodic/Board.md", "docs/a.md", "src/api/a.py", "CLAUDE.md"):
            self.assertIsNone(self.check("Read", "api", file_path=str(self.root / path)), path)
        self.assertIn("공통 읽기와 자기 범위", self.check("Read", "api", file_path=str(self.root / "knowledge/episodic/Ongoing.md")))
        self.assertIsNone(self.check("Grep", "api", pattern="x", path=str(self.root / "src/api")))
        self.assertIn("path로 범위를 정한다", self.check("Grep", "api", pattern="x"))
        self.assertIsNotNone(self.check("Glob", "api", pattern="*.py", path=str(self.root / "src")))
        self.assertIn("git commit", self.check("Bash", "api", command="cd x && git -C . commit -m y"))
        self.assertIsNone(self.check("Bash", "api", command="git status && git diff"))
        self.assertIsNone(self.check("Bash", "api", command="python -m unittest"))

    def test_evaluator_and_other_agents(self) -> None:
        self.assertIsNone(self.check("Read", "evaluator", file_path=str(self.root / "src/web/a.py")))
        self.assertIsNone(self.check("Grep", "evaluator", pattern="x"))
        self.assertIn("평가자는 프로젝트 안에서 private/ 밖", self.check("Read", "evaluator", file_path=str(self.root / "private/a.md")))
        self.assertIn("평가자는 아무것도 쓰지 않는다", self.check("Edit", "evaluator", file_path=str(self.root / "src/a.py")))
        self.assertIn("git push", self.check("Bash", "evaluator", command="git push"))
        self.assertIn("역할이 아닌 서브에이전트(Explore)", self.check("Write", "Explore", file_path=str(self.root / "a.md")))
        self.assertIsNone(self.check("Read", "Explore", file_path=str(self.root / "src/web/a.py")))
        self.assertIsNone(self.check("Write", "", file_path=str(self.root / "src/web/a.py")))

    def test_off_team_and_command(self) -> None:
        event = {"tool_name": "Write", "tool_input": {"file_path": str(self.root / "src/web/a.py")}, "agent_id": "x", "agent_type": "api", "cwd": str(self.root)}
        error = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(event))), redirect_stderr(error):
            self.assertEqual(team_guard_main([]), 2)
        self.assertIn("team-guard: api는 자기 범위", error.getvalue())
        with mock.patch.object(sys, "stdin", io.StringIO("{")):
            self.assertEqual(team_guard_main([]), 0)
        config = self.root / "projinit.toml"
        config.write_text(config.read_text().replace("enabled = true", "enabled = false"))
        self.assertIsNone(guard(load_project(self.root), event))
        self.assertEqual(write_team_agents(load_project(Path(self.root))), [])
