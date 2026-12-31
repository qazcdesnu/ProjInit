"""Tests for the team in Codex and Antigravity: the files it makes and its hooks on the inputs those agents send.

@doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
"""

import io
import json
import shutil
import sys
import threading
import time
import tomllib
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from projinit import check_hooks, check_template, run_checks, team_events
from projinit.board import team_board_main
from projinit.config import load_project
from projinit.guard import team_guard_main
from projinit.init import init_project, refresh_common
from projinit.init import main as init_main
from projinit.report import team_report_main
from projinit.team import main as team_main
from projinit.team import set_team_enabled
from projinit.team_state import find_conversation, mark_working, outside_changes, remember_conversation, running_agents
from tests.support import RepoTestCase
from tests.unit.test_guard import make_worktree
from tests.unit.test_report import BOARD, EVALUATION, REPORT, ROADMAP

_SETTINGS = '[projinit]\nagents = ["{agent}"]\n\n[team]\nenabled = true\n\n[team.roles.api]\npaths = ["src/api/**"]\n'
_LEAD = "11111111-0000-4000-8000-000000000001"
_WORKER = "22222222-0000-4000-8000-000000000002"
_HOOKS = {"guard": team_guard_main, "board": team_board_main, "report": team_report_main}


class _TeamHookTest(RepoTestCase):
    agent = ""

    def setUp(self) -> None:
        super().setUp()
        self.write("projinit.toml", _SETTINGS.format(agent=self.agent))
        self.write("knowledge/episodic/Board.md", BOARD)
        self.write("knowledge/prospective/Roadmap.md", ROADMAP.replace("  - 완료 조건: `test -f src/api/ok`\n", ""))
        self.write("knowledge/prospective/Issue.md", "# 이슈\n")
        self.write("src/api/a.py", "x = 1\n")
        make_worktree(self.root)
        self.write("src/api/a.py", "x = 2\n")
        self.project = load_project(self.root)

    def run_hook(self, name: str, payload: object) -> tuple[int, dict, str]:
        out, error = io.StringIO(), io.StringIO()
        text = payload if isinstance(payload, str) else json.dumps(payload)
        with mock.patch.object(sys, "stdin", io.StringIO(text)), redirect_stdout(out), redirect_stderr(error):
            code = _HOOKS[name](["--agent", self.agent, str(self.root)])
        return code, json.loads(out.getvalue()) if out.getvalue() else {}, error.getvalue()

    def lead_stop(self, payload: dict) -> tuple[int, str, bool]:
        """Run the Stop check and return its exit code, its output, and whether it ran the checks."""
        out = io.StringIO()
        with (
            mock.patch.object(sys, "stdin", io.StringIO(json.dumps(payload))),
            mock.patch.object(run_checks, "run_all", return_value=[]) as ran,
            redirect_stdout(out),
        ):
            code = run_checks.main(["--root", str(self.root), "--hook", "stop", "--agent", self.agent])
        return code, out.getvalue().strip(), ran.called


class CodexTeamHookTest(_TeamHookTest):
    """@doc: knowledge/semantic/design/Team.md#183-구현-m28-t7"""

    agent = "codex"

    def event(self, name: str, agent: str = "worker-1", **fields: object) -> dict:
        who = {"agent_id": f"id-{agent}", "agent_type": agent} if agent else {}
        return {"session_id": "s1", "turn_id": "t1", "cwd": str(self.root), "hook_event_name": name, "permission_mode": "default", **who, **fields}

    def tool(self, tool: str, command: object, agent: str = "worker-1", **fields: object) -> tuple[int, dict, str]:
        return self.run_hook("guard", self.event("PreToolUse", agent, tool_name=tool, tool_input={"command": command}, **fields))

    def test_a_patch_is_judged_by_every_path_in_it(self) -> None:
        inside = "*** Begin Patch\n*** Update File: src/api/a.py\n@@\n-x\n+y\n*** End Patch\n"
        self.assertEqual(self.tool("apply_patch", inside), (0, {}, ""))
        for extra in ("*** Add File: src/web/b.py\n+1\n", "*** Move to: src/web/a.py\n", "  *** Delete File: README.md\n", "*** Add File: ../out.py\n"):
            with self.subTest(extra=extra):
                code, _, error = self.tool("apply_patch", inside.replace("*** End", extra + "*** End"))
                self.assertEqual(code, 2)
                self.assertIn("team-guard: api(worker-1)는 자기 범위(src/api/**)만 쓴다", error)
        # Its paths start at the folder Codex works in.
        self.assertEqual(self.tool("apply_patch", inside.replace("src/api/", ""), cwd=str(self.root / "src/api")), (0, {}, ""))
        self.assertEqual(self.tool("apply_patch", "no path")[0], 2)
        self.assertEqual(self.tool("apply_patch", "no path", agent="")[0], 0)
        self.assertEqual(self.tool("apply_patch", inside, agent="")[0], 2)
        self.assertEqual(self.tool("apply_patch", inside, agent="evaluator")[0], 2)

    def test_a_subagent_without_a_name_does_not_edit(self) -> None:
        patch = "*** Begin Patch\n*** Update File: src/api/a.py\n*** End Patch"
        for fields in ({"agent_id": "x"}, {"agent_id": "x", "agent_type": ""}, {"agent_id": "x", "agent_type": None}):
            with self.subTest(fields=fields):
                code, _, error = self.tool("apply_patch", patch, agent="", **fields)
                self.assertEqual(code, 2)
                self.assertIn("어느 작업자인지 알 수 없는", error)
                self.assertEqual(self.tool("Bash", "ls", agent="", **fields)[0], 0)

    def test_git_writes_are_blocked_and_reading_is_not_judged(self) -> None:
        code, _, error = self.tool("Bash", "git commit -m x")
        self.assertEqual(code, 2)
        self.assertIn("worker-1는 git commit을 하지 않는다", error)
        self.assertEqual(self.tool("Bash", "cat src/web/b.py; git status")[0], 0)
        self.assertEqual(self.tool("Bash", "git commit -m x", agent="")[0], 0)

    def test_start_marks_the_worker_and_hands_it_its_role(self) -> None:
        self.assertEqual(self.run_hook("report", self.event("SubagentStart")), (0, {}, ""))
        self.assertEqual(running_agents(self.project), ["id-worker-1"])
        _, output, _ = self.run_hook("board", self.event("SubagentStart"))
        self.assertEqual(output["hookSpecificOutput"]["hookEventName"], "SubagentStart")
        self.assertIn("M1-T3 → api", output["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.run_hook("board", self.event("PostToolUse", tool_name="Bash", tool_input={"command": "ls"}))[1], {})

    def test_a_bad_report_goes_back_once_and_failing_criteria_three_times(self) -> None:
        self.run_hook("report", self.event("SubagentStart"))
        stop = self.event("SubagentStop", stop_hook_active=False, last_assistant_message="끝")
        code, output, _ = self.run_hook("report", stop)
        self.assertEqual((code, output["decision"]), (0, "block"))
        self.assertIn("마지막 응답을 고쳐", output["reason"])
        self.assertEqual(running_agents(self.project), ["id-worker-1"])
        self.assertEqual(self.run_hook("report", {**stop, "stop_hook_active": True}), (0, {}, ""))
        self.assertEqual(running_agents(self.project), [])
        self.write("knowledge/prospective/Roadmap.md", ROADMAP)
        good = {**stop, "last_assistant_message": REPORT, "stop_hook_active": True}
        for count in (1, 2, 3):
            self.assertIn(f"자동 반려 {count}/3", self.run_hook("report", good)[1]["reason"])
        self.assertIn("자동 반려가 3번을 넘었다", self.run_hook("report", good)[1]["reason"])
        self.assertEqual(self.run_hook("report", good), (0, {}, ""))

    def test_a_follow_up_marks_the_worker_again_and_the_lead_stop_waits(self) -> None:
        lead = self.event("Stop", "", stop_hook_active=False)
        self.assertTrue(self.lead_stop(lead)[2])
        # followup_task sends no SubagentStart, so the first tool call marks the worker.
        self.tool("Bash", "ls")
        self.assertEqual(running_agents(self.project), ["id-worker-1"])
        self.assertEqual(self.lead_stop(lead), (0, "{}", False))
        self.run_hook("report", self.event("SubagentStop", stop_hook_active=False, last_assistant_message=REPORT))
        self.assertTrue(self.lead_stop(lead)[2])

    def test_a_file_the_shell_wrote_outside_the_scope_is_seen_at_the_end(self) -> None:
        self.write("src/web/user.py", "the user wrote this before\n")
        self.tool("Bash", "printf x > src/web/b.py")
        self.write("src/web/b.py", "x")
        stop = self.event("SubagentStop", stop_hook_active=False, last_assistant_message=REPORT)
        reason = self.run_hook("report", stop)[1]["reason"]
        self.assertIn("맡은 범위 밖에서 바뀐 파일: src/web/b.py. 직접 바꾼 것이면", reason)
        self.assertEqual(self.run_hook("report", {**stop, "stop_hook_active": True})[1], {})

    def test_editing_the_team_spec_makes_the_files_again(self) -> None:
        shutil.rmtree(self.root / "src")
        with redirect_stdout(io.StringIO()):
            init_project(self.root / "new", "git@github.com:me/demo.git", ("codex",), "ko")
            set_team_enabled(load_project(self.root / "new"), True)
        self.root = self.root / "new"
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace("slots = 4", "slots = 2"), encoding="utf-8")
        patch = "*** Begin Patch\n*** Update File: projinit.toml\n*** End Patch"
        _, output, _ = self.run_hook("board", self.event("PostToolUse", "", tool_name="apply_patch", tool_input={"command": patch}))
        self.assertIn(".codex/agents/worker-3.toml", output["hookSpecificOutput"]["additionalContext"])
        self.assertFalse((self.root / ".codex/agents/worker-3.toml").exists())


class AntigravityTeamHookTest(_TeamHookTest):
    """@doc: knowledge/semantic/design/Team.md#183-구현-m28-t7"""

    agent = "antigravity"

    def event(self, name: str, conversation: str = _WORKER, tool: str = "", args: dict | None = None, **fields: object) -> dict:
        call = {"toolCall": {"id": "c1", "name": tool, "args": args or {}}} if tool else {}
        return {"conversationId": conversation, "rootConversationId": _LEAD, "cwd": str(self.root), "workspacePaths": [str(self.root)], "hookEventName": name, **call, **fields}

    def start(self, agent_type: str = "worker-1", conversation: str = _WORKER) -> None:
        args = {"Prompt": "blackboard", "Role": "Worker", "TypeName": agent_type, "Workspace": "inherit"}
        result = f'Created the following subagent:\n{{\n  "conversationId": "{conversation}",\n  "workspaceUris": []\n}}\nThe subagent will send you a message.'
        self.assertEqual(self.run_hook("board", self.event("PostToolUse", _LEAD, "invoke_subagent", args, result=result, error="")), (0, {}, ""))

    def edit(self, path: str, conversation: str = _WORKER, tool: str = "write_file") -> dict:
        code, output, _ = self.run_hook("guard", self.event("PreToolUse", conversation, tool, {"Path": str(self.root / path), "Content": ""}))
        self.assertEqual(code, 0)
        return output

    def send(self, message: str, recipient: str = _LEAD) -> dict:
        code, output, _ = self.run_hook("report", self.event("PreToolUse", tool="send_message", args={"Message": message, "Recipient": recipient}))
        self.assertEqual(code, 0)
        return output

    def stop(self, **fields: object) -> dict:
        return self.run_hook("report", self.event("Stop", **{"continuationActive": False, "fullyIdle": True, **fields}))[1]

    def test_scope_and_git_writes(self) -> None:
        self.start()
        self.assertEqual(self.edit("src/api/a.py"), {})
        for tool in ("write_file", "edit_file"):
            output = self.edit("src/web/b.py", tool=tool)
            self.assertEqual(output["decision"], "deny")
            self.assertIn("api(worker-1)는 자기 범위(src/api/**)만 쓴다: src/web/b.py", output["reason"])
        command = self.event("PreToolUse", tool="run_command", args={"CommandLine": "git push", "WaitMsBeforeAsync": 500})
        self.assertIn("git push을 하지 않는다", self.run_hook("guard", command)[1]["reason"])
        self.assertEqual(self.edit("src/api/a.py", _LEAD)["decision"], "deny")
        self.assertEqual(self.edit("knowledge/episodic/Board.md", _LEAD), {})
        self.start("evaluator", "e1")
        self.assertIn("평가자는 아무것도 쓰지 않는다", self.edit("src/api/a.py", "e1")["reason"])

    def test_the_name_may_come_late_and_an_unnamed_agent_does_not_write(self) -> None:
        with mock.patch.object(team_events, "_WAIT_SECONDS", 0.1):
            self.assertIn("어느 작업자인지 알 수 없는", self.edit("src/api/a.py")["reason"])
            self.assertEqual(self.run_hook("guard", self.event("PreToolUse", tool="run_command", args={"CommandLine": "ls"}))[1], {})
        late = threading.Timer(0.3, remember_conversation, (self.root, _WORKER, "worker-1", _LEAD))
        late.start()
        self.addCleanup(late.join)
        self.assertEqual(self.edit("src/api/a.py"), {})
        self.write("projinit.toml", _SETTINGS.format(agent="antigravity").replace("enabled = true", "enabled = false"))
        begin = time.monotonic()
        self.assertEqual(self.edit("src/web/b.py", "someone else"), {})
        self.assertLess(time.monotonic() - begin, 1.5)

    def test_several_agents_started_at_once_are_matched_in_order(self) -> None:
        def start(names: list[str], ids: list[str]) -> None:
            result = "\n".join(f'{{"conversationId": "{found}"}}' for found in ids)
            args = {"Subagents": [{"TypeName": name, "Prompt": "p"} for name in names]}
            self.run_hook("board", self.event("PostToolUse", _LEAD, "invoke_subagent", args, result=result, error=""))

        start(["worker-1", "evaluator"], ["c1", "c2"])
        self.assertEqual([find_conversation(self.root, found)["agent_type"] for found in ("c1", "c2")], ["worker-1", "evaluator"])
        # Without one ID for each name nobody can tell who is who.
        start(["worker-1", "worker-2"], ["c3"])
        self.assertIsNone(find_conversation(self.root, "c3"))

    def test_a_worker_in_another_worktree_is_found(self) -> None:
        self.write("projinit.toml", _SETTINGS.format(agent="antigravity").replace("enabled = true", 'enabled = true\nisolation = "worktree"'))
        main, worktree = self.root, next(self.root.rglob(".git/worktrees/*/gitdir"))
        worktree = Path(worktree.read_text(encoding="utf-8").strip()).parent
        self.start()
        self.root = worktree
        self.assertEqual(self.edit("src/api/a.py"), {})
        self.assertEqual(self.edit("src/web/b.py")["decision"], "deny")
        self.assertEqual(running_agents(load_project(main)), [_WORKER])

    def test_the_first_tool_result_brings_the_role_and_the_board(self) -> None:
        self.start()
        edited = self.event("PostToolUse", tool="write_file", args={"Path": str(self.root / "src/api/a.py")}, result="Created file.", error="")
        self.assertEqual(self.run_hook("board", edited)[1], {})
        read = self.event("PostToolUse", tool="read_file", args={}, result="본문", error="")
        self.assertEqual(self.run_hook("board", {**read, "error": "no such file"})[1], {})
        text = self.run_hook("board", read)[1]["overwriteResult"]
        self.assertTrue(text.startswith("본문\n\n"))
        self.assertIn("src/api/**", text)
        self.assertIn("M1-T3 → api", text)
        self.assertEqual(self.run_hook("board", read)[1], {})
        self.write("knowledge/episodic/Board.md", BOARD.replace("목표: a", "목표: 새 목표"))
        self.assertIn("새 목표", self.run_hook("board", read)[1]["overwriteResult"])

    def test_the_report_is_checked_on_its_way_to_the_lead(self) -> None:
        self.start()
        self.assertEqual(self.send("ls 결과", "another"), {})
        output = self.send("끝")
        self.assertEqual(output["decision"], "deny")
        self.assertIn("'## 보고' 절로 끝내야 함", output["reason"])
        self.assertEqual(self.send(REPORT), {})
        self.assertEqual(running_agents(self.project), [_WORKER])
        self.assertEqual(self.stop(), {})
        self.assertEqual(running_agents(self.project), [])
        # One that wakes up after its report has nothing left to send.
        self.assertEqual(self.stop(), {})
        # New work gets its own turn to be sent back.
        self.edit("src/api/a.py")
        self.assertEqual(running_agents(self.project), [_WORKER])
        self.assertEqual(self.send("끝")["decision"], "deny")
        self.assertEqual(self.send("끝"), {})

    def test_failing_criteria_hold_the_report_three_times(self) -> None:
        self.start()
        self.write("knowledge/prospective/Roadmap.md", ROADMAP)
        for count in (1, 2, 3):
            self.assertIn(f"자동 반려 {count}/3", self.send(REPORT)["reason"])
        self.assertIn("자동 반려가 3번을 넘었다", self.send(REPORT)["reason"])
        self.assertEqual(self.send(REPORT), {})

    def test_stopping_without_a_report_goes_on_once(self) -> None:
        self.start()
        self.edit("src/api/a.py")
        self.assertEqual(self.stop(fullyIdle=False), {})
        self.assertEqual(running_agents(self.project), [_WORKER])
        output = self.stop()
        self.assertEqual(output["decision"], "continue")
        self.assertIn("`send_message`", output["reason"])
        self.assertEqual(self.stop(continuationActive=True), {})
        self.assertEqual(running_agents(self.project), [])

    def test_the_evaluation_is_checked_too(self) -> None:
        self.start("evaluator")
        self.assertEqual(self.send("좋다")["decision"], "deny")
        self.assertEqual(self.send(EVALUATION), {})

    def test_a_file_the_shell_wrote_outside_the_scope_holds_the_report_once(self) -> None:
        self.start()
        self.run_hook("guard", self.event("PreToolUse", tool="run_command", args={"CommandLine": "printf x > src/web/b.py"}))
        self.write("src/web/b.py", "x")
        self.assertIn("맡은 범위 밖에서 바뀐 파일: src/web/b.py", self.send(REPORT)["reason"])
        self.assertEqual(self.send(REPORT), {})

    def test_the_lead_stop_waits_and_a_worker_stop_runs_no_checks(self) -> None:
        lead = self.event("Stop", _LEAD, continuationActive=False, fullyIdle=True)
        self.assertTrue(self.lead_stop(lead)[2])
        self.assertEqual(self.lead_stop({**lead, "fullyIdle": False}), (0, "{}", False))
        self.start()
        self.assertEqual(self.lead_stop(self.event("Stop", continuationActive=False, fullyIdle=True)), (0, "{}", False))
        self.edit("src/api/a.py")
        self.assertEqual(self.lead_stop(lead), (0, "{}", False))

    def test_any_failure_still_answers_in_json(self) -> None:
        for name in _HOOKS:
            for payload in ("", "[]", "not json", "{}", {"toolCall": 3}, {"toolCall": {"name": "write_file", "args": None}}):
                with self.subTest(name=name, payload=payload):
                    self.assertEqual(self.run_hook(name, payload)[:2], (0, {}))
        self.start()
        with mock.patch("projinit.guard.guard", side_effect=RuntimeError("부서짐")):
            self.assertIn("부서짐", self.edit("src/api/a.py")["reason"])
            self.assertEqual(self.edit("knowledge/episodic/Board.md", _LEAD), {})
        for name, target in (("board", "projinit.board.board_context"), ("report", "projinit.report.check_worker_report")):
            tool = ("read_file", {}) if name == "board" else ("send_message", {"Message": "a", "Recipient": _LEAD})
            with self.subTest(name=name), mock.patch(target, side_effect=RuntimeError("부서짐")):
                self.assertEqual(self.run_hook(name, self.event("PostToolUse" if name == "board" else "PreToolUse", tool=tool[0], args=tool[1]))[:2], (0, {}))


class TeamFilesTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제"""

    def make(self, *agents: str, language: str = "ko") -> Path:
        root = self.root / f"{language}-{'-'.join(agents)}"
        with redirect_stdout(io.StringIO()):
            init_project(root, "git@github.com:me/demo.git", agents, language)
        return root

    def snapshot(self, root: Path) -> dict[str, bytes]:
        return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file() and ".git" not in path.relative_to(root).parts}

    def test_on_and_off_makes_and_removes_the_files_of_each_agent(self) -> None:
        for agents, suffix in ((("codex",), "toml"), (("antigravity",), "md"), (("claude", "codex", "antigravity"), "md")):
            with self.subTest(agents=agents):
                root = self.make(*agents)
                before = self.snapshot(root)
                set_team_enabled(load_project(root), True)
                made = self.snapshot(root).keys() - before.keys()
                if agents == ("codex",):
                    self.assertIn(".codex/agents/worker-4.toml", made)
                if "antigravity" in agents:
                    self.assertIn(".agents/agents/evaluator.md", made)
                self.assertIn(".agents/skills/team-review/SKILL.md", made)
                self.assertEqual([path for path in made if ".claude" in path] != [], "claude" in agents)
                project = load_project(root)
                self.assertEqual(check_template.check_team_agents(project) + check_template.check_common_files(project), [])
                for agent in agents:
                    self.assertEqual(check_hooks.check_team_hooks(project, agent), [])
                set_team_enabled(project, False)
                after = self.snapshot(root)
                changed = {path for path in before.keys() | after.keys() if before.get(path) != after.get(path)}
                self.assertLessEqual(changed, {"projinit.toml"})

    def test_files_made_again_for_a_new_team_spec_are_not_a_workers_changes(self) -> None:
        root = self.make("codex", "antigravity")
        config = root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8") + '\n[team.roles.api]\npaths = ["src/api/**"]\n', encoding="utf-8")
        set_team_enabled(load_project(root), True)
        make_worktree(root)
        project = load_project(root)
        mark_working(project, {"agent_id": "w1", "agent_type": "worker-1"})
        config.write_text(config.read_text(encoding="utf-8").replace("slots = 4", "slots = 2").replace("shared_read = []", 'shared_read = ["docs/**"]'), encoding="utf-8")
        project = load_project(root)
        refresh_common(project)
        role = project.config.team.roles[0]
        self.assertEqual(outside_changes(project, "w1", role), [])
        for path in (".codex/hooks.json", ".codex/agents/worker-1.toml", ".agents/agents/mine.md"):
            (root / path).write_text("손으로 고침\n", encoding="utf-8")
        self.assertEqual(outside_changes(project, "w1", role), [".agents/agents/mine.md", ".codex/agents/worker-1.toml", ".codex/hooks.json"])

    def test_the_checkers_see_missing_files_and_hooks(self) -> None:
        for agent, role, hooks in (("codex", ".codex/agents/worker-1.toml", ".codex/hooks.json"), ("antigravity", ".agents/agents/worker-1.md", ".agents/hooks.json")):
            with self.subTest(agent=agent):
                root = self.make(agent)
                set_team_enabled(load_project(root), True)
                project = load_project(root)
                (root / role).unlink()
                self.assertEqual(len(check_template.check_team_agents(project)), 1)
                text = (root / hooks).read_text(encoding="utf-8")
                (root / hooks).write_text(text.replace("team-guard", "team-gone"), encoding="utf-8")
                problems = check_hooks.check_team_hooks(project, agent)
                self.assertEqual(len(problems), 1)
                self.assertIn("PreToolUse", problems[0].message)

    def test_role_definitions_name_the_tools_of_their_agent(self) -> None:
        for language in ("ko", "en"):
            root = self.make("claude", "codex", "antigravity", language=language)
            set_team_enabled(load_project(root), True)
            for name in ("worker-1", "evaluator"):
                codex = tomllib.loads((root / f".codex/agents/{name}.toml").read_text(encoding="utf-8"))
                self.assertEqual((set(codex), codex["name"]), ({"name", "description", "developer_instructions"}, name))
                gravity = (root / f".agents/agents/{name}.md").read_text(encoding="utf-8")
                self.assertIn("  - send_message\n", gravity)
                self.assertEqual("  - write_file\n" in gravity, name != "evaluator")
                self.assertIn("`send_message`", gravity.split("---", 2)[2])
                claude = (root / f".claude/agents/{name}.md").read_text(encoding="utf-8")
                for text in (codex["developer_instructions"], gravity, claude):
                    self.assertNotIn("{{", text)
                for text in (codex["developer_instructions"], gravity):
                    self.assertNotIn("WebFetch", text)
                    self.assertNotIn("Bash", text)
                self.assertNotIn("send_message", codex["developer_instructions"] + claude)

    def test_updating_a_team_project_adds_the_codex_team_and_asks_for_approval(self) -> None:
        root = self.make("claude", "codex")
        plain = (root / ".codex/hooks.json").read_bytes()
        set_team_enabled(load_project(root), True)
        # A project of 1.2.1 had the team only in Claude Code.
        for folder in (root, root / ".projinit/base"):
            shutil.rmtree(folder / ".codex/agents", ignore_errors=True)
            for name in ("team-assign", "team-review", "team-setup"):
                shutil.rmtree(folder / ".agents/skills" / name, ignore_errors=True)
            (folder / ".codex/hooks.json").write_bytes(plain)
        with redirect_stdout(io.StringIO()) as printed:
            self.assertEqual(init_main(["--root", str(root), "--refresh-common"]), 0)
        self.assertTrue((root / ".codex/agents/worker-1.toml").is_file())
        self.assertTrue((root / ".agents/skills/team-assign/SKILL.md").is_file())
        self.assertIn("승인해야 합니다", printed.getvalue())
        self.assertIn("8", next(line for line in printed.getvalue().splitlines() if "승인해야" in line))

    def test_turning_the_team_on_tells_codex_users_to_approve(self) -> None:
        root = self.make("codex")
        with redirect_stdout(io.StringIO()) as printed:
            self.assertEqual(team_main(["--root", str(root), "on"]), 0)
        self.assertIn("승인해야 합니다", printed.getvalue())
