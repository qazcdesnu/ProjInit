"""Tests for the initialization templates.

@doc: knowledge/semantic/design/Templates.md#8-구현
"""

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tests.support import RepoTestCase
from projinit import check_docs, check_tasks, lang, template
from projinit.doclib import extract_links, is_external, resolve_link
from projinit.config import Config
from projinit.template import AGENT_FILES, COMMON_FILES, INITIAL_FILES, TemplateError, common_files, render, render_common, template_dir, UPGRADE_FILES

_VALUES = {
    "repository": "git@github.com:me/demo.git",
    "version": "0.1.0",
    "source": "git+https://example.com/ProjInit",
    "projinit": "uvx --from git+https://example.com/ProjInit@v0.1.0 projinit",
    "agents": '["claude", "codex"]',
    "language": "ko",
}
_BOTH = Config(agents=("claude", "codex"))
_ALL_COMMON = common_files(_BOTH)


def _render(relative: str) -> str:
    """Render a common or initial file as init does (skills come from their one template)."""
    return render(relative, _VALUES) if relative in INITIAL_FILES else render_common(relative, _BOTH, _VALUES)
_DEVICE_FILES: tuple[str, ...] = ()


class RenderTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Templates.md#8-구현"""

    def test_every_template_renders_and_needs_its_values(self) -> None:
        for relative in _ALL_COMMON + INITIAL_FILES:
            text = _render(relative)
            self.assertNotIn("{{repository}}", text, relative)
            self.assertNotIn("{{call}}", text, relative)
        self.assertIn("git@github.com:me/demo.git", render("knowledge/procedural/PullRequestRule.md", _VALUES))
        with self.assertRaises(TemplateError) as raised:
            render("knowledge/procedural/PullRequestRule.md", {})
        self.assertEqual(str(raised.exception), "knowledge/procedural/PullRequestRule.md: 값이 없는 빈 자리: repository")


class AgentFilesTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Templates.md#8-구현"""

    def test_common_files_follow_the_configured_agents(self) -> None:
        base = COMMON_FILES + UPGRADE_FILES
        self.assertEqual(common_files(Config()), base + AGENT_FILES["claude"])
        self.assertEqual(common_files(Config(agents=("codex",))), base + AGENT_FILES["codex"])
        both = base + AGENT_FILES["claude"] + AGENT_FILES["codex"]
        self.assertEqual(common_files(Config(agents=("codex", "claude"))), both)
        self.assertEqual(common_files(Config(agents=())), base)
        self.assertEqual(common_files(Config(agents=(), upgrade_pr=False)), COMMON_FILES)

    def test_claude_file_imports_the_entry(self) -> None:
        claude = render("CLAUDE.md", _VALUES)
        self.assertIn("\n@AGENTS.md\n", claude)
        self.assertNotIn("](knowledge/", claude)
        self.assertTrue(render("AGENTS.md", _VALUES).startswith("# AGENTS.md\n"))

    def test_skills_come_from_one_template_for_both_agents(self) -> None:
        names = sorted(path.parent.name for path in (template_dir() / "skills").glob("*/SKILL.md"))
        self.assertEqual(names, ["events", "facts", "feedback", "guide", "recall", "review", "start", "team-assign", "team-review", "team-setup", "workflow"])
        for name in names:
            claude = _render(f".claude/skills/{name}/SKILL.md").split("---\n", 2)
            codex = _render(f".agents/skills/{name}/SKILL.md").split("---\n", 2)
            self.assertIn(f"name: {name}\n", claude[1])
            self.assertIn(f"사용자가 /{name}", claude[1])
            self.assertIn(f"사용자가 ${name}", codex[1])
            self.assertEqual(claude[2], codex[2], name)
        self.assertIn("disable-model-invocation: true", _render(".claude/skills/start/SKILL.md"))
        self.assertNotIn("disable-model-invocation", _render(".agents/skills/start/SKILL.md"))
        self.assertIn("argument-hint:", _render(".claude/skills/workflow/SKILL.md"))
        self.assertIn("allow_implicit_invocation: false", _render(".agents/skills/start/agents/openai.yaml"))
        self.assertIn(f"`{_VALUES['projinit']} workflow", _render(".claude/skills/workflow/SKILL.md"))


class RenderedProjectTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Templates.md#8-구현"""

    def setUp(self) -> None:
        super().setUp()
        for relative in _ALL_COMMON + INITIAL_FILES:
            self.write(relative, _render(relative))
        for relative in _DEVICE_FILES:
            self.write(relative, "")

    def test_common_documents_link_only_to_generated_files(self) -> None:
        generated = {(self.root / relative).resolve() for relative in _ALL_COMMON + INITIAL_FILES + _DEVICE_FILES}
        for relative in _ALL_COMMON:
            path = self.root / relative
            for link in extract_links(path, path.read_text(encoding="utf-8")):
                if is_external(link.target) or link.optional:
                    continue
                self.assertIn(resolve_link(link)[0], generated, f"{relative}:{link.line} {link.target}")

    def test_generated_documents_pass_the_document_and_task_checks(self) -> None:
        for checker in (check_docs, check_tasks):
            output = io.StringIO()
            with redirect_stdout(output):
                code = checker.main(["--root", str(self.root)])
            self.assertEqual(code, 0, output.getvalue())


if __name__ == "__main__":
    unittest.main()


class RuleBudgetTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산"""

    def test_rule_documents_stay_within_budget(self) -> None:
        self.assertEqual(set(template.RULE_DOCS_BUDGET), set(lang.LANGUAGES))
        for language, budget in template.RULE_DOCS_BUDGET.items():
            folder = template.template_dir(language) / "knowledge" / "procedural"
            with self.subTest(language=language):
                self.assertTrue(folder.is_dir(), folder)
                total = sum(len(path.read_text(encoding="utf-8").encode("utf-8")) for path in folder.glob("*.md"))
                self.assertLessEqual(total, budget, f"{language} 공통 규칙 문서 {total}바이트가 예산 {budget}바이트를 넘음")


class OrcaFilesTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Templates.md#8-구현"""

    def test_orca_files_follow_the_setting_and_carry_the_command(self) -> None:
        self.assertNotIn("orca.yaml", common_files(Config()))
        config = Config(orca=True, command="uv run projinit")
        self.assertEqual([name for name in common_files(config) if name in ("orca.yaml", ".worktreeinclude")], ["orca.yaml", ".worktreeinclude"])
        from projinit.template import render_values

        text = render_common("orca.yaml", config, render_values(config))
        self.assertIn("uv run projinit worktree setup", text)
        self.assertIn("setupAgentStartupPolicy: wait-for-setup", text)
        with self.assertRaises(TemplateError):
            render_common("orca.yaml", Config(orca=True), {})

