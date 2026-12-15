"""Read the initialization templates and fill their placeholders.

@doc: knowledge/semantic/design/Templates.md#8-구현
"""

import re
from pathlib import Path

from projinit.check_hooks import projinit_command
from projinit.config import AGENTS, Config

# @doc: knowledge/semantic/design/Templates.md#8-구현
TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"
# @doc: knowledge/semantic/design/Templates.md#8-구현
COMMON_FILES = (
    "CLAUDE.md",
    "knowledge/procedural/DocumentationRule.md",
    "knowledge/procedural/CodeRule.md",
    "knowledge/procedural/Traceability.md",
    "knowledge/procedural/TaskRule.md",
    "knowledge/procedural/CommitRule.md",
    "knowledge/procedural/PullRequestRule.md",
    "knowledge/procedural/VerificationTools.md",
    "knowledge/procedural/MaterialRule.md",
    "knowledge/procedural/TeamRule.md",
    ".githooks/pre-commit",
    ".githooks/commit-msg",
    ".github/workflows/verify.yml",
    ".github/pull_request_template.md",
)
# @doc: knowledge/semantic/design/Templates.md#8-구현
AGENT_FILES = {
    "claude": (
        ".claude/settings.json",
        ".claude/commands/start.md",
        ".claude/commands/workflow.md",
        ".claude/commands/review.md",
        ".claude/skills/facts/SKILL.md",
        ".claude/skills/events/SKILL.md",
        ".claude/skills/recall/SKILL.md",
    ),
    "codex": (
        "AGENTS.md",
        ".codex/hooks.json",
        ".agents/skills/start/SKILL.md",
        ".agents/skills/start/agents/openai.yaml",
        ".agents/skills/workflow/SKILL.md",
        ".agents/skills/review/SKILL.md",
        ".agents/skills/facts/SKILL.md",
        ".agents/skills/events/SKILL.md",
        ".agents/skills/recall/SKILL.md",
    ),
}


# @doc: knowledge/semantic/design/Templates.md#8-구현
TEAM_FILES = (".claude/skills/team-assign/SKILL.md",)


def common_files(config: Config) -> tuple[str, ...]:
    """Return the common files of a project: the shared ones, those of each configured agent, then the team ones.

    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    agents = [agent for agent in AGENTS if agent in config.agents]
    team = TEAM_FILES if config.team.enabled else ()
    return COMMON_FILES + tuple(relative for agent in agents for relative in AGENT_FILES[agent]) + team


# @doc: knowledge/semantic/design/Templates.md#8-구현
INITIAL_FILES = (
    "knowledge/index.md",
    "knowledge/prospective/Roadmap.md",
    "knowledge/episodic/Ongoing.md",
    "knowledge/episodic/Done.md",
    "knowledge/prospective/Issue.md",
    "projinit.toml",
)

# @doc: knowledge/semantic/design/Templates.md#8-구현
EXECUTABLE_FILES = (".githooks/pre-commit", ".githooks/commit-msg")

_PLACEHOLDER_RE = re.compile(r"\{\{([a-z0-9_]+)\}\}")


class TemplateError(Exception):
    """A template with placeholders that have no value.

    @doc: knowledge/semantic/design/Templates.md#8-구현
    """


def render_values(config: Config) -> dict[str, str]:
    """Return the placeholder values: the template table and the run command built from the settings.

    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    values = config.template_values
    command = projinit_command(config)
    if command is not None:
        values["projinit"] = command
    return values


def render(relative: str, values: dict[str, str]) -> str:
    """Return a template file with every placeholder replaced by its value.

    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    text = (TEMPLATE_DIR / relative).read_text(encoding="utf-8")
    missing = sorted({name for name in _PLACEHOLDER_RE.findall(text) if name not in values})
    if missing:
        raise TemplateError(f"{relative}: 값이 없는 빈 자리: {', '.join(missing)}")
    return _PLACEHOLDER_RE.sub(lambda match: values[match.group(1)], text)


# @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
AGENT_MARK = "<!-- projinit이 projinit.toml의 [team]에서 만든다. 손으로 고치지 않고 projinit team으로 바꾼다. -->"


def team_agent_files(project) -> dict[str, str]:
    """Return the role definition files of the team, by relative path.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @stub: M9-T4
    """
    raise NotImplementedError

