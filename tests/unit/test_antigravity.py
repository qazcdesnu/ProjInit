"""Tests for Antigravity support: its files, its hooks file check, and the output of its three hooks.

@doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
"""

import io
import json
import unittest
import unittest.mock
from contextlib import ExitStack, redirect_stderr, redirect_stdout

from projinit import check_hooks, run_checks, session_context
from projinit.config import load_project
from projinit.init import init_project
from projinit.init import main as init_main
from projinit.run_checks import CheckResult
from projinit.team import set_team_enabled
from tests.support import RepoTestCase

_HOOKS = ".agents/hooks.json"
_PASS = CheckResult("check_docs", 0, "")
_FAIL = CheckResult("check_docs", 1, "a.md:1: 깨진 링크")


def _quiet(call, *args):
    out = io.StringIO()
    with redirect_stdout(out), redirect_stderr(io.StringIO()):
        code = call(*args)
    return code, out.getvalue()


class AntigravityFilesTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Agents.md#86-antigravity-m23"""

    def test_init_makes_the_hooks_file_and_skills_and_the_hook_check_passes(self) -> None:
        _quiet(init_project, self.root, None, ("antigravity",), "ko")
        self.assertTrue((self.root / _HOOKS).is_file())
        self.assertTrue((self.root / ".agents/skills/start/SKILL.md").is_file())
        self.assertFalse((self.root / ".codex/hooks.json").exists())
        self.assertFalse((self.root / ".claude/settings.json").exists())
        hooks = json.loads((self.root / _HOOKS).read_text(encoding="utf-8"))
        self.assertEqual(list(hooks), ["projinit"])
        entry = hooks["projinit"]
        self.assertEqual(entry["SessionStart"][0]["type"], "command")
        self.assertTrue(entry["SessionStart"][0]["command"].endswith("context --agent antigravity"))
        self.assertTrue(entry["Stop"][0]["command"].endswith("check --hook stop --agent antigravity"))
        self.assertEqual(entry["PostToolUse"][0]["matcher"], "edit_file|write_file")
        self.assertTrue(entry["PostToolUse"][0]["hooks"][0]["command"].endswith("check --hook post-edit --agent antigravity"))
        self.assertTrue(all(command.startswith('cd "$(git rev-parse --show-toplevel)" && ') for command in (entry["Stop"][0]["command"], entry["SessionStart"][0]["command"])))
        # The shared skill names both calls and has no Claude Code field.
        skill = (self.root / ".agents/skills/start/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("$start(Codex) 또는 /start(Antigravity)로 부를 때만", skill)
        self.assertNotIn("disable-model-invocation", skill)
        self.assertEqual(_quiet(check_hooks.main, ["--root", str(self.root)])[0], 0)

    def test_a_removed_or_changed_hook_is_reported(self) -> None:
        _quiet(init_project, self.root, None, ("antigravity",), "ko")
        path = self.root / _HOOKS
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("check --hook stop --agent antigravity", "check --hook stop"), encoding="utf-8")
        code, out = _quiet(check_hooks.main, ["--root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("Antigravity Stop hook에 명령 없음", out)
        path.write_text(text.replace('"projinit": {', '"projinit": {"enabled": false,', 1), encoding="utf-8")
        self.assertIn("Antigravity SessionStart hook에 명령 없음", _quiet(check_hooks.main, ["--root", str(self.root)])[1])
        path.unlink()
        code, out = _quiet(check_hooks.main, ["--root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("Antigravity hook 설정 없음: .agents/hooks.json", out)

    def test_all_three_agents_together_keep_the_others_as_they_were(self) -> None:
        both = self.root / "both"
        three = self.root / "three"
        _quiet(init_project, both, None, ("claude", "codex"), "ko")
        _quiet(init_project, three, None, ("claude", "codex", "antigravity"), "ko")
        for relative in (".claude/settings.json", ".codex/hooks.json", ".agents/skills/start/SKILL.md", ".claude/skills/start/SKILL.md", "AGENTS.md"):
            self.assertEqual((three / relative).read_text(encoding="utf-8"), (both / relative).read_text(encoding="utf-8"), relative)
        self.assertTrue((three / _HOOKS).is_file())
        self.assertFalse((both / _HOOKS).exists())
        for root in (both, three):
            self.assertEqual(_quiet(check_hooks.main, ["--root", str(root)])[0], 0)


class SharedSkillsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Agents.md#86-antigravity-m23"""

    @staticmethod
    def skills(root) -> dict[str, bytes]:
        folder = root / ".agents/skills"
        return {path.relative_to(folder).as_posix(): path.read_bytes() for path in sorted(folder.rglob("*")) if path.is_file()}

    def test_the_shared_skills_are_the_same_whichever_agent_is_on(self) -> None:
        for language in ("ko", "en"):
            made = {}
            for agents in (("codex",), ("antigravity",), ("codex", "antigravity"), ("claude", "codex", "antigravity")):
                root = self.root / language / "-".join(agents)
                _quiet(init_project, root, None, agents, language)
                made[agents] = self.skills(root)
            first = made[("codex",)]
            self.assertTrue(first)
            for agents, skills in made.items():
                self.assertEqual(skills, first, (language, agents))
        en = self.skills(self.root / "en" / "codex")["start/SKILL.md"].decode()
        self.assertIn("$start (Codex) or /start (Antigravity)", en)
        ko = self.skills(self.root / "ko" / "codex")["feedback/SKILL.md"].decode()
        self.assertIn("$feedback(Codex) 또는 /feedback(Antigravity)로 부를 때", ko)
        # Claude Code keeps its own call.
        claude = (self.root / "ko" / "claude-codex-antigravity" / ".claude/skills/start/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("사용자가 /start로 부를 때만", claude)

    def test_the_shared_team_skills_are_the_same_whichever_agent_is_on(self) -> None:
        made = []
        for agents in (("codex",), ("antigravity",), ("claude", "codex", "antigravity")):
            root = self.root / "-".join(agents)
            _quiet(init_project, root, None, agents, "ko")
            _quiet(set_team_enabled, load_project(root), True)
            made.append(self.skills(root))
        self.assertIn("team-assign/SKILL.md", made[0])
        self.assertEqual(made[1], made[0])
        self.assertEqual(made[2], made[0])

    def test_adding_the_other_agent_later_leaves_the_shared_skills_alone(self) -> None:
        for first, then in (("codex", "antigravity"), ("antigravity", "codex")):
            root = self.root / first
            _quiet(init_project, root, None, (first,), "ko")
            before = self.skills(root)
            code, out = _quiet(init_main, ["--refresh-common", "--root", str(root), "--agent", first, "--agent", then])
            self.assertEqual(code, 0, out)
            self.assertIn(then, load_project(root).config.agents)
            self.assertEqual(self.skills(root), before, first)
            self.assertTrue((root / (".codex/hooks.json" if then == "codex" else _HOOKS)).is_file())


class AntigravityHookOutputTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Agents.md#86-antigravity-m23"""

    def setUp(self) -> None:
        super().setUp()
        _quiet(init_project, self.root, None, ("antigravity",), "ko")

    def run_check(self, payload: dict, *args: str, results: list[CheckResult] | None = None) -> tuple[int, object]:
        with ExitStack() as stack:
            stack.enter_context(unittest.mock.patch("sys.stdin", io.StringIO(json.dumps(payload))))
            if results is not None:
                # The stop hook runs every check; a given result keeps the test from running them.
                stack.enter_context(unittest.mock.patch.object(run_checks, "run_all", return_value=results))
            code, out = _quiet(run_checks.main, ["--root", str(self.root), "--agent", "antigravity", *args])
        return code, json.loads(out)

    def test_stop_continues_on_a_failure_and_lets_a_repeated_stop_through(self) -> None:
        stop = {"hookEventName": "Stop", "executionNum": 1, "terminationReason": "NO_TOOL_CALL", "fullyIdle": True, "continuationActive": False, "cwd": str(self.root)}
        code, out = self.run_check(stop, "--hook", "stop", results=[_PASS, _FAIL])
        self.assertEqual(code, 0)
        self.assertEqual(out["decision"], "continue")
        self.assertIn("[check_docs] 실패", out["reason"])
        code, out = self.run_check({**stop, "continuationActive": True}, "--hook", "stop", results=[_PASS, _FAIL])
        self.assertEqual((code, out), (0, {}))
        self.assertEqual(self.run_check(stop, "--hook", "stop", results=[_PASS]), (0, {}))

    def test_post_edit_appends_the_problem_to_the_tool_result(self) -> None:
        path = self.root / "knowledge/a.md"
        path.write_text("# 가\n\n[없음](missing.md)\n", encoding="utf-8")
        edit = {
            "toolCall": {"name": "edit_file", "args": {"Path": str(path), "Target": "x", "Replacement": "y"}},
            "result": "Made 1 replacement",
            "cwd": str(self.root),
            "workspacePaths": [str(self.root)],
        }
        code, out = self.run_check(edit, "--hook", "post-edit")
        self.assertEqual(code, 0)
        self.assertTrue(out["overwriteResult"].startswith("Made 1 replacement\n\n"))
        self.assertIn("missing.md", out["overwriteResult"])
        # With the broken document gone, the edit of the index passes.
        path.unlink()
        index = {**edit, "toolCall": {"name": "edit_file", "args": {"Path": str(self.root / "knowledge/index.md")}}}
        self.assertEqual(self.run_check(index, "--hook", "post-edit"), (0, {}))
        code_file = {**edit, "toolCall": {"name": "write_file", "args": {"Path": str(self.root / "src/b.py"), "Content": "x"}}}
        self.assertEqual(self.run_check(code_file, "--hook", "post-edit"), (0, {}))

    def test_a_settings_error_still_answers_with_json(self) -> None:
        (self.root / "projinit.toml").write_text("[projinit\n", encoding="utf-8")
        self.assertEqual(self.run_check({}, "--hook", "stop"), (0, {}))

    def test_session_start_injects_the_context_as_a_system_message(self) -> None:
        with unittest.mock.patch.object(session_context, "handoff_context", return_value="진행 중: M1-T1"):
            code, out = _quiet(session_context.main, ["--root", str(self.root), "--agent", "antigravity"])
        self.assertEqual(code, 0)
        steps = json.loads(out)["injectSteps"]
        self.assertIn("진행 중: M1-T1", steps[0]["systemMessage"]["systemMessage"])
        self.assertEqual(session_context.antigravity_context(""), "{}")
        # Claude Code keeps reading plain text.
        with unittest.mock.patch.object(session_context, "handoff_context", return_value="진행 중: M1-T1"):
            self.assertIn("진행 중: M1-T1", _quiet(session_context.main, ["--root", str(self.root)])[1])
        self.assertFalse(_quiet(session_context.main, ["--root", str(self.root)])[1].lstrip().startswith("{"))


if __name__ == "__main__":
    unittest.main()
