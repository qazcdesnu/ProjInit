"""Tests for the agent adapter registry and adapter-driven helpers.

@doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4
"""

import json
import unittest
from unittest import mock

from projinit.agent_env import AGENT_ENV, AGENT_NAMES
from projinit.agents import ADAPTERS, AgentAdapter, adapter_files, get_adapter, hook_files, skill_dirs
from projinit.check_hooks import (
    ANTIGRAVITY_ENTRY,
    ANTIGRAVITY_HOOKS,
    CLAUDE_SETTINGS,
    CODEX_HOOKS,
    HOOK_ROOTS,
    HOOK_SPECS,
    agent_hook_command,
    agent_hooks,
    check_agent_hooks,
    hook_commands,
)
from projinit.check_rules import CHECK_CONFIG_GLOBS
from projinit.config import AGENTS, Config, load_project
from projinit.template import AGENT_FILES, HOOK_FILES, SKILL_DIRS, render_common
from tests.support import RepoTestCase


class AgentAdapterRegistryTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4"""

    def test_adapters_cover_every_configured_agent_in_order(self) -> None:
        self.assertEqual(tuple(ADAPTERS), AGENTS)
        for name, adapter in ADAPTERS.items():
            self.assertEqual(adapter.name, name)
            self.assertIs(get_adapter(name), adapter)
        with self.assertRaises(KeyError):
            get_adapter("unknown-agent")

    def test_derived_tables_match_existing_expectations_for_all_agents(self) -> None:
        self.assertEqual(hook_files(), {".claude/settings.json": "claude", ".codex/hooks.json": "codex", ".agents/hooks.json": "antigravity"})
        self.assertEqual(HOOK_FILES, hook_files())
        self.assertEqual(skill_dirs(), {".claude/skills": "/", ".agents/skills": "$"})
        self.assertEqual(SKILL_DIRS, skill_dirs())
        self.assertEqual((CLAUDE_SETTINGS, CODEX_HOOKS, ANTIGRAVITY_HOOKS, ANTIGRAVITY_ENTRY), (".claude/settings.json", ".codex/hooks.json", ".agents/hooks.json", "projinit"))
        self.assertEqual(
            HOOK_ROOTS,
            {
                "claude": 'cd "$CLAUDE_PROJECT_DIR"',
                "codex": 'cd "$(git rev-parse --show-toplevel)"',
                "antigravity": 'cd "$(git rev-parse --show-toplevel)"',
            },
        )
        self.assertEqual(AGENT_NAMES, {"claude": "Claude Code", "codex": "Codex", "antigravity": "Antigravity"})
        self.assertEqual(
            AGENT_ENV,
            (
                ("codex", ("CODEX_THREAD_ID",)),
                ("antigravity", ("ANTIGRAVITY_AGENT", "ANTIGRAVITY_CONVERSATION_ID")),
                ("claude", ("CLAUDECODE",)),
            ),
        )
        for path in hook_files():
            self.assertIn(path, CHECK_CONFIG_GLOBS)

    def test_adapter_files_match_all_three_agents_in_order(self) -> None:
        self.assertEqual(
            AGENT_FILES["claude"],
            (
                "CLAUDE.md",
                ".claude/settings.json",
                ".claude/skills/start/SKILL.md",
                ".claude/skills/workflow/SKILL.md",
                ".claude/skills/review/SKILL.md",
                ".claude/skills/facts/SKILL.md",
                ".claude/skills/events/SKILL.md",
                ".claude/skills/recall/SKILL.md",
                ".claude/skills/team-setup/SKILL.md",
                ".claude/skills/feedback/SKILL.md",
                ".claude/skills/guide/SKILL.md",
            ),
        )
        self.assertEqual(
            AGENT_FILES["codex"],
            (
                ".codex/hooks.json",
                ".agents/skills/start/SKILL.md",
                ".agents/skills/start/agents/openai.yaml",
                ".agents/skills/workflow/SKILL.md",
                ".agents/skills/review/SKILL.md",
                ".agents/skills/facts/SKILL.md",
                ".agents/skills/events/SKILL.md",
                ".agents/skills/recall/SKILL.md",
                ".agents/skills/team-setup/SKILL.md",
                ".agents/skills/feedback/SKILL.md",
                ".agents/skills/guide/SKILL.md",
            ),
        )
        self.assertEqual(
            AGENT_FILES["antigravity"],
            (
                ".agents/hooks.json",
                ".agents/skills/start/SKILL.md",
                ".agents/skills/start/agents/openai.yaml",
                ".agents/skills/workflow/SKILL.md",
                ".agents/skills/review/SKILL.md",
                ".agents/skills/facts/SKILL.md",
                ".agents/skills/events/SKILL.md",
                ".agents/skills/recall/SKILL.md",
                ".agents/skills/team-setup/SKILL.md",
                ".agents/skills/feedback/SKILL.md",
                ".agents/skills/guide/SKILL.md",
            ),
        )
        for name, adapter in ADAPTERS.items():
            self.assertEqual(adapter.common_files(), AGENT_FILES[name])

    def test_hook_commands_tables_and_wrapping_for_all_agents(self) -> None:
        commands = hook_commands(Config(command="uv run projinit"))
        self.assertIsNotNone(commands)
        assert commands is not None
        self.assertEqual(
            commands.for_agent("claude"),
            {
                "stop": 'cd "$CLAUDE_PROJECT_DIR" && uv run projinit check --hook stop',
                "session_start": 'cd "$CLAUDE_PROJECT_DIR" && uv run projinit context',
                "post_edit": 'cd "$CLAUDE_PROJECT_DIR" && uv run projinit check --hook post-edit',
            },
        )
        self.assertEqual(
            commands.for_agent("codex"),
            {
                "stop": 'cd "$(git rev-parse --show-toplevel)" && uv run projinit check --hook stop --agent codex',
                "session_start": 'cd "$(git rev-parse --show-toplevel)" && uv run projinit context',
                "post_edit": 'cd "$(git rev-parse --show-toplevel)" && uv run projinit check --hook post-edit --agent codex',
            },
        )
        self.assertEqual(
            commands.for_agent("antigravity"),
            {
                "stop": 'cd "$(git rev-parse --show-toplevel)" && uv run projinit check --hook stop --agent antigravity',
                "session_start": 'cd "$(git rev-parse --show-toplevel)" && uv run projinit context --agent antigravity',
                "post_edit": 'cd "$(git rev-parse --show-toplevel)" && uv run projinit check --hook post-edit --agent antigravity',
            },
        )
        for name, adapter in ADAPTERS.items():
            wrapped = adapter.wrap_hooks(agent_hooks(name, "uv run projinit"))
            self.assertEqual(list(wrapped), [adapter.hook_top_key])
            expected = commands.for_agent(name)
            self.assertEqual(adapter.extract_hook_commands(wrapped, "Stop"), [expected["stop"]])
            self.assertEqual(adapter.extract_hook_commands(wrapped, "SessionStart"), [expected["session_start"]])
            self.assertEqual(adapter.extract_hook_commands(wrapped, "PostToolUse"), [expected["post_edit"]])
        disabled = {"projinit": {"enabled": False, "Stop": [{"type": "command", "command": commands.antigravity_stop}]}}
        self.assertEqual(get_adapter("antigravity").extract_hook_commands(disabled, "Stop"), [])


class MockAdapterTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4"""

    def test_adding_a_mock_adapter_works_across_helpers_and_hook_checks(self) -> None:
        demo = AgentAdapter(
            name="demo",
            display_name="Demo Agent",
            hook_file=".demo/hooks.json",
            hook_root='cd "$DEMO_ROOT"',
            post_edit_matcher="patch_file",
            skill_dir=".demo/skills",
            skill_call="!",
            uses_shared_skills=False,
            extra_files=("DEMO.md", ".demo/skills/start/meta.yaml"),
            hook_top_key="hooks",
            hook_flat_unmatched=False,
            hook_supports_status=True,
            hook_agent_arg_events=("stop",),
            json_on_ok=True,
            json_only_protocol=False,
            env_vars=("DEMO_AGENT",),
            supports_team=False,
        )
        with mock.patch.dict(ADAPTERS, {"demo": demo}):
            self.assertIs(get_adapter("demo"), demo)
            self.assertEqual(hook_files()[".demo/hooks.json"], "demo")
            self.assertEqual(skill_dirs()[".demo/skills"], "!")
            files = adapter_files(demo)
            self.assertEqual(files[:4], ("DEMO.md", ".demo/hooks.json", ".demo/skills/start/SKILL.md", ".demo/skills/start/meta.yaml"))
            self.assertNotIn(".demo/skills/team-setup/SKILL.md", files)
            specs = {spec.event: spec for spec in HOOK_SPECS}
            self.assertEqual(agent_hook_command("demo", specs["session_start"], "projinit"), 'cd "$DEMO_ROOT" && projinit context')
            self.assertEqual(agent_hook_command("demo", specs["stop"], "projinit"), 'cd "$DEMO_ROOT" && projinit check --hook stop --agent demo')
            hooks = agent_hooks("demo", "projinit")
            self.assertEqual(hooks["PostToolUse"][0]["matcher"], "patch_file")
            self.assertIn("statusMessage", hooks["Stop"][0]["hooks"][0])
            rendered = render_common(".demo/hooks.json", Config(command="projinit"), {"projinit": "projinit"})
            self.assertEqual(json.loads(rendered), demo.wrap_hooks(hooks))
            commands = hook_commands(Config(command="projinit"))
            assert commands is not None
            project = load_project(self.root)
            self.assertEqual([p.message for p in check_agent_hooks(project, "demo", commands)], ["Demo Agent hook 설정 없음: .demo/hooks.json"])
            self.write(".demo/hooks.json", "{broken")
            self.assertTrue(check_agent_hooks(project, "demo", commands)[0].message.startswith("JSON 형식 오류"))
            self.write(".demo/hooks.json", rendered)
            self.assertEqual(check_agent_hooks(project, "demo", commands), [])
            self.write(".demo/hooks.json", rendered.replace("check --hook stop --agent demo", "true"))
            self.assertEqual(
                [p.message for p in check_agent_hooks(project, "demo", commands)],
                [f"Demo Agent Stop hook에 명령 없음: {commands.for_agent('demo')['stop']}"],
            )

    def test_flat_unmatched_mock_adapter_omits_status_and_wraps_custom_key(self) -> None:
        flat = AgentAdapter(
            name="flat",
            display_name="Flat Agent",
            hook_file=".flat/hooks.json",
            hook_root='cd "$(git rev-parse --show-toplevel)"',
            post_edit_matcher="write_doc",
            skill_dir=".flat/skills",
            skill_call="/",
            uses_shared_skills=False,
            extra_files=(),
            hook_top_key="custom",
            hook_flat_unmatched=True,
            hook_supports_status=False,
            hook_agent_arg_events=("session_start", "post_edit", "stop"),
            json_on_ok=True,
            json_only_protocol=True,
            env_vars=("FLAT_AGENT",),
            supports_team=False,
        )
        with mock.patch.dict(ADAPTERS, {"flat": flat}):
            hooks = agent_hooks("flat", "projinit")
            self.assertEqual(hooks["Stop"][0]["type"], "command")
            self.assertNotIn("statusMessage", hooks["Stop"][0])
            self.assertEqual(hooks["PostToolUse"][0]["matcher"], "write_doc")
            wrapped = flat.wrap_hooks(hooks)
            self.assertEqual(list(wrapped), ["custom"])
            commands = hook_commands(Config(command="projinit"))
            assert commands is not None
            self.write(".flat/hooks.json", json.dumps(wrapped))
            self.assertEqual(check_agent_hooks(load_project(self.root), "flat", commands), [])


if __name__ == "__main__":
    unittest.main()
