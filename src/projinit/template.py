"""Read the initialization templates and fill their placeholders.

@doc: knowledge/semantic/design/Templates.md#8-구현
"""

import json
import re
from pathlib import Path

from projinit import lang
from projinit.check_hooks import agent_hooks, projinit_command
from projinit.orca import ORCA_YAML, WORKTREE_INCLUDE, orca_yaml, worktree_include
from projinit.config import AGENTS, Config, Project, slot_names
from projinit.team import EVALUATOR, shared_read

# @doc: knowledge/semantic/design/Language.md#9-구현
TEMPLATES_ROOT = Path(__file__).resolve().parent / "templates"


def template_dir(language: str | None = None) -> Path:
    """Return the template folder of a language, the current one when none is given.

    @doc: knowledge/semantic/design/Language.md#9-구현
    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    return TEMPLATES_ROOT / (language or lang.current())


# @doc: knowledge/semantic/design/Templates.md#8-구현
COMMON_FILES = (
    "AGENTS.md",
    "knowledge/procedural/DocumentationRule.md",
    "knowledge/procedural/CodeRule.md",
    "knowledge/procedural/Traceability.md",
    "knowledge/procedural/TaskRule.md",
    "knowledge/procedural/CommitRule.md",
    "knowledge/procedural/PullRequestRule.md",
    "knowledge/procedural/VerificationTools.md",
    "knowledge/procedural/MaterialRule.md",
    "knowledge/procedural/TeamRule.md",
    ".githooks/.gitattributes",
    ".githooks/pre-commit",
    ".githooks/commit-msg",
    ".github/workflows/verify.yml",
    ".github/pull_request_template.md",
)
# @doc: knowledge/semantic/design/Templates.md#8-구현
AGENT_FILES = {
    "claude": (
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
    "codex": (
        ".codex/hooks.json",
        ".agents/skills/start/SKILL.md",
        ".agents/skills/start/agents/openai.yaml",
        ".agents/skills/workflow/SKILL.md",
        ".agents/skills/review/SKILL.md",
        ".agents/skills/facts/SKILL.md",
        ".agents/skills/events/SKILL.md",
        ".agents/skills/recall/SKILL.md",
        ".agents/skills/feedback/SKILL.md",
        ".agents/skills/guide/SKILL.md",
    ),
}


# @doc: knowledge/semantic/design/Templates.md#8-구현
RETIRED_FILES = (".claude/commands/start.md", ".claude/commands/workflow.md", ".claude/commands/review.md")
# @doc: knowledge/semantic/design/Templates.md#8-구현
SKILL_DIRS = {".claude/skills": "/", ".agents/skills": "$"}
# @doc: knowledge/semantic/design/Templates.md#8-구현
CLAUDE_SKILL_FIELDS = {
    "start": ("disable-model-invocation: true",),
    "workflow": ('argument-hint: "[--pr-unit task|milestone] [--questions now|batch] [--upgrade-pr on|off]"',),
}
# @doc: knowledge/semantic/design/Templates.md#8-구현
HOOK_FILES = {".claude/settings.json": "claude", ".codex/hooks.json": "codex"}
# @doc: knowledge/semantic/design/Templates.md#8-구현
ORCA_FILES = (ORCA_YAML, WORKTREE_INCLUDE)
# @doc: knowledge/semantic/design/Templates.md#8-구현
UPGRADE_FILES = (".github/workflows/projinit-upgrade.yml",)
# @doc: knowledge/semantic/design/Templates.md#8-구현
TEAM_FILES = (".claude/skills/team-assign/SKILL.md", ".claude/skills/team-review/SKILL.md")


def common_files(config: Config) -> tuple[str, ...]:
    """Return the common files of a project: the shared ones, those of each configured agent, then the team ones.

    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    agents = [agent for agent in AGENTS if agent in config.agents]
    team = TEAM_FILES if config.team.enabled else ()
    upgrade = UPGRADE_FILES if config.upgrade_pr else ()
    orca = ORCA_FILES if config.orca else ()
    return COMMON_FILES + upgrade + orca + tuple(relative for agent in agents for relative in AGENT_FILES[agent]) + team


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
    values["source"] = config.source
    command = projinit_command(config)
    if command is not None:
        values["projinit"] = command
    return values


def render(relative: str, values: dict[str, str]) -> str:
    """Return a template file with every placeholder replaced by its value.

    @doc: knowledge/semantic/design/Templates.md#8-구현
    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    text = (template_dir() / relative).read_text(encoding="utf-8")
    missing = sorted({name for name in _PLACEHOLDER_RE.findall(text) if name not in values})
    if missing:
        raise TemplateError(f"{relative}: 값이 없는 빈 자리: {', '.join(missing)}")
    return _PLACEHOLDER_RE.sub(lambda match: values[match.group(1)], text)


# @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
AGENT_MARK = "<!-- projinit이 projinit.toml의 [team]에서 만든다. 손으로 고치지 않고 projinit team으로 바꾼다. -->"


# @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
AGENTS_DIR = ".claude/agents"

# @doc: knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산
RULE_DOCS_BUDGET = 162_455

_WORKER_TOOLS = "Read, Grep, Glob, Edit, Write, Bash, Skill, WebSearch, WebFetch"
_EVALUATOR_TOOLS = "Read, Grep, Glob, Bash, Skill"


def team_agent_files(project: Project) -> dict[str, str]:
    """Return the role definition files of the team (the evaluator and the worker slots), by relative path.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    @doc: knowledge/semantic/design/Team.md#15-작업자의-웹-도구-i51
    """
    team = project.config.team
    if not team.enabled:
        return {}
    shared = ", ".join(f"`{glob}`" for glob in shared_read(project))
    files = {
        f"{AGENTS_DIR}/{EVALUATOR}.md": _agent(
            EVALUATOR,
            "리드·작업자 팀의 평가자. 리드가 맡긴 작업자의 보고를 반려 기준으로 검토해 수락 권고나 반려 권고를 낸다.",
            _EVALUATOR_TOOLS,
            team.evaluator_model,
            render("team/evaluator.md", {}),
        )
    }
    for slot in slot_names(team):
        body = render("team/worker.md", {"slot": slot, "reads": shared})
        files[f"{AGENTS_DIR}/{slot}.md"] = _agent(
            slot,
            "리드·작업자 팀의 작업자 칸. 리드가 팀 스펙에서 이 칸에 배정한 역할로, blackboard로 맡긴 일을 그 역할의 범위 안에서 한다.",
            _WORKER_TOOLS,
            "",
            body,
        )
    return files


def _agent(name: str, description: str, tools: str, model: str, body: str) -> str:
    lines = ["---", f"name: {name}", f"description: {json.dumps(description, ensure_ascii=False)}", f"tools: {tools}"]
    if model:
        lines.append(f"model: {model}")
    return "\n".join(lines + ["---", ""]) + "\n" + body


# @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
CLAUDE_ONLY_SKILLS = ("team-setup", "team-assign", "team-review")


def skill_source(relative: str) -> tuple[str, str] | None:
    """Return the one skill template and the call prefix behind an agent's SKILL.md, or None for other files.

    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    for folder, call in SKILL_DIRS.items():
        prefix = folder + "/"
        if relative.startswith(prefix) and relative.endswith("/SKILL.md") and relative.count("/") == folder.count("/") + 2:
            return "skills/" + relative[len(prefix):], call
    return None


def render_common(relative: str, config: Config, values: dict[str, str]) -> str:
    """Return a common file made from its template and the settings.

    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    skill = skill_source(relative)
    if skill is not None:
        source, call = skill
        text = render(source, {**values, "call": call})
        name = source.split("/")[1]
        extra = CLAUDE_SKILL_FIELDS.get(name, ()) if call == "/" else ()
        if extra:
            head, _, body = text[4:].partition("\n---\n")
            text = "---\n" + head + "\n" + "\n".join(extra) + "\n---\n" + body
        return text
    if relative == ORCA_YAML:
        if "projinit" not in values:
            raise TemplateError(f"{relative}: 값이 없는 빈 자리: projinit")
        return orca_yaml(values["projinit"])
    if relative == WORKTREE_INCLUDE:
        return worktree_include()
    agent = HOOK_FILES.get(relative)
    if agent is not None:
        if "projinit" not in values:
            raise TemplateError(f"{relative}: 값이 없는 빈 자리: projinit")
        text = json.dumps({"hooks": agent_hooks(agent, values["projinit"])}, ensure_ascii=False, indent=2) + "\n"
        if agent == "claude" and config.team.enabled:
            text = with_team_hooks(text, values["projinit"])
        return text
    return render(relative, values)


# @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
TEAM_REPORT_TIMEOUT = 1800


def with_team_hooks(text: str, command: str) -> str:
    """Return the Claude Code settings JSON with the team hooks added.

    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    settings = json.loads(text)
    hooks = settings.setdefault("hooks", {})

    def entry(name: str, matcher: str | None = None, timeout: int = 60) -> dict:
        command = {"type": "command", "command": f'cd "$CLAUDE_PROJECT_DIR" && {command_line} {name} "$CLAUDE_PROJECT_DIR"', "timeout": timeout}
        group: dict = {"hooks": [command]}
        if matcher is not None:
            group = {"matcher": matcher, **group}
        return group

    command_line = command
    hooks.setdefault("PreToolUse", []).append(entry("team-guard", "Read|Grep|Glob|Edit|Write|MultiEdit|NotebookEdit|Bash"))
    hooks.setdefault("PostToolUse", []).append(entry("team-board", "*"))
    hooks.setdefault("SubagentStart", []).extend([entry("team-board"), entry("team-report")])
    # The report hook runs the task's done criteria; a hook that times out lets the worker through unchecked.
    hooks.setdefault("SubagentStop", []).append(entry("team-report", timeout=TEAM_REPORT_TIMEOUT))
    return json.dumps(settings, ensure_ascii=False, indent=2) + "\n"

