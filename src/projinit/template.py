"""Read the initialization templates and fill their placeholders.

@doc: knowledge/semantic/design/Templates.md#8-구현
"""

import json
import re
import tomllib
from pathlib import Path

from projinit import lang
from projinit.agents import ADAPTERS, adapter_files, get_adapter, hook_files, skill_dirs
from projinit.check_hooks import agent_hooks, agent_team_hooks, projinit_command
from projinit.orca import ORCA_YAML, WORKTREE_INCLUDE, orca_yaml, worktree_include
from projinit.config import AGENTS, Config, Project, slot_names
from projinit.team import EVALUATOR, shared_read
from projinit.lang import t, words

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
AGENT_FILES = {name: adapter_files(adapter) for name, adapter in ADAPTERS.items()}


# @doc: knowledge/semantic/design/Templates.md#8-구현
RETIRED_FILES = (".claude/commands/start.md", ".claude/commands/workflow.md", ".claude/commands/review.md")
# @doc: knowledge/semantic/design/Templates.md#8-구현
SKILL_DIRS = skill_dirs()
# @doc: knowledge/semantic/design/Templates.md#8-구현
CLAUDE_SKILL_FIELDS = {
    "start": ("disable-model-invocation: true",),
    "workflow": ('argument-hint: "[--pr-unit task|milestone] [--questions now|batch] [--upgrade-pr on|off]"',),
}
# @doc: knowledge/semantic/design/Templates.md#8-구현
HOOK_FILES = hook_files()
# @doc: knowledge/semantic/design/Templates.md#8-구현
ORCA_FILES = (ORCA_YAML, WORKTREE_INCLUDE)
# @doc: knowledge/semantic/design/Templates.md#8-구현
UPGRADE_FILES = (".github/workflows/projinit-upgrade.yml",)
# @doc: knowledge/semantic/design/Templates.md#8-구현
TEAM_FILES = tuple(f"{folder}/{name}/SKILL.md" for folder in SKILL_DIRS for name in ("team-assign", "team-review"))


def common_files(config: Config) -> tuple[str, ...]:
    """Return the common files of a project: the shared ones, those of each configured agent, then the team ones.

    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    agents = [agent for agent in AGENTS if agent in config.agents]
    folders = tuple(f"{ADAPTERS[agent].skill_dir}/" for agent in agents)
    team = tuple(relative for relative in TEAM_FILES if relative.startswith(folders)) if config.team.enabled else ()
    upgrade = UPGRADE_FILES if config.upgrade_pr else ()
    orca = ORCA_FILES if config.orca else ()
    files = tuple(dict.fromkeys(relative for agent in agents for relative in AGENT_FILES[agent]))
    return COMMON_FILES + upgrade + orca + files + team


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
        raise TemplateError(t("{relative}: 값이 없는 빈 자리: {missing}", relative=relative, missing=", ".join(missing)))
    return _PLACEHOLDER_RE.sub(lambda match: values[match.group(1)], text)


# @doc: knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산
RULE_DOCS_BUDGET: dict[str, int] = {"ko": 162_705, "en": 155_000}

# The tools each agent's role definitions name, for a worker and for the evaluator, who gets no tool that writes files.
_AGENT_TOOLS = {
    "claude": (
        ("Read", "Grep", "Glob", "Edit", "Write", "Bash", "Skill", "WebSearch", "WebFetch"),
        ("Read", "Grep", "Glob", "Bash", "Skill"),
    ),
    # A subagent of Antigravity may hang on a tool name it does not know, so only names its documents give are here.
    "antigravity": (
        ("read_file", "edit_file", "write_file", "run_command", "search_web", "send_message"),
        ("read_file", "run_command", "send_message"),
    ),
}


def is_team_agent(relative: str) -> bool:
    """Return whether a relative path lies where an agent keeps the role definitions of the team.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    """
    return any(relative.startswith(f"{_agents_dir(agent)}/") for agent in ADAPTERS if ADAPTERS[agent].team_agent_file)


def _agents_dir(agent: str) -> str:
    return ADAPTERS[agent].team_agent_file.rpartition("/")[0]


def made_team_agents(project: Project) -> list[str]:
    """Return the role definitions ProjInit made that are in the project, those of every agent when the team is off.

    The files of an agent the settings no longer name stay as they are while the team is on.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    """
    config = project.config
    made = []
    for agent in config.agents if config.team.enabled else ADAPTERS:
        pattern = ADAPTERS[agent].team_agent_file.rpartition("/")[2].replace("{name}", "*")
        for path in sorted((project.root / _agents_dir(agent)).glob(pattern)) if pattern else ():
            if words().agent_mark in path.read_text(encoding="utf-8"):
                made.append(path.relative_to(project.root).as_posix())
    return made


def team_agent_files(project: Project) -> dict[str, str]:
    """Return the role definition files of the team (the evaluator and the worker slots) for every configured agent, by relative path.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    @doc: knowledge/semantic/design/Team.md#15-작업자의-웹-도구-i51
    @doc: knowledge/semantic/design/Team.md#183-구현-m28-t7
    """
    team = project.config.team
    if not team.enabled:
        return {}
    shared = ", ".join(f"`{glob}`" for glob in shared_read(project))
    phrases = tomllib.loads((template_dir() / "team/agents.toml").read_text(encoding="utf-8"))
    files = {}
    for agent in [agent for agent in AGENTS if agent in project.config.agents]:
        path = ADAPTERS[agent].team_agent_file
        files[path.format(name=EVALUATOR)] = _agent(
            agent, EVALUATOR, words().agent_evaluator_text, 1, team.evaluator_model, render("team/evaluator.md", phrases[agent])
        )
        for slot in slot_names(team):
            body = render("team/worker.md", {**phrases[agent], "slot": slot, "reads": shared})
            files[path.format(name=slot)] = _agent(agent, slot, words().agent_worker_text, 0, "", body)
    return files


def _agent(agent: str, name: str, description: str, kind: int, model: str, body: str) -> str:
    quoted = json.dumps(description, ensure_ascii=False)
    if agent == "codex":
        text = f"'''\n{body}'''" if "'''" not in body else json.dumps(body, ensure_ascii=False)
        return f"name = {json.dumps(name)}\ndescription = {quoted}\ndeveloper_instructions = {text}\n"
    tools = _AGENT_TOOLS[agent][kind]
    lines = ["---", f"name: {name}", f"description: {quoted}"]
    if agent == "antigravity":
        lines += ["tools:", *(f"  - {tool}" for tool in tools), "mainAgent: false"]
    else:
        lines.append(f"tools: {', '.join(tools)}")
        # The settings hold the names of Claude Code's models; the other agents take the lead's.
        if model:
            lines.append(f"model: {model}")
    return "\n".join(lines + ["---", ""]) + "\n" + body


_CALL_MARK = "@@call@@"


def shared_call(name: str) -> str:
    """Return how a skill in .agents/skills is called in the current language, naming both Codex ($) and Antigravity (/).

    The Korean text ends with the particle that fits after "Antigravity"; the one that followed the name is dropped.

    @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
    @doc: knowledge/semantic/design/Templates.md#8-구현
    """
    return words().skill_shared_call.format(name=name)


# The name, then the particle a Korean sentence puts right after it (any non-ASCII letters before a space).
_CALL_RE = re.compile(re.escape(_CALL_MARK) + r"([a-z0-9-]+)[^\x00-\x7f\s]*")


def _shared_calls(text: str) -> str:
    return _CALL_RE.sub(lambda match: shared_call(match.group(1)), text)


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
        shared = any(adapter.uses_shared_skills and relative.startswith(f"{adapter.skill_dir}/") for adapter in ADAPTERS.values())
        if shared:
            # Codex and Antigravity share .agents/skills and either may be added later, so it names both calls (E361).
            text = _shared_calls(render(source, {**values, "call": _CALL_MARK}))
        else:
            text = render(source, {**values, "call": call})
        name = source.split("/")[1]
        claude = relative.startswith(f"{ADAPTERS['claude'].skill_dir}/")
        extra = CLAUDE_SKILL_FIELDS.get(name, ()) if claude else ()
        if extra:
            head, _, body = text[4:].partition("\n---\n")
            text = "---\n" + head + "\n" + "\n".join(extra) + "\n---\n" + body
        return text
    if relative == ORCA_YAML:
        if "projinit" not in values:
            raise TemplateError(t("{relative}: 값이 없는 빈 자리: projinit", relative=relative))
        return orca_yaml(values["projinit"])
    if relative == WORKTREE_INCLUDE:
        return worktree_include()
    agent = HOOK_FILES.get(relative) or hook_files().get(relative)
    if agent is not None:
        if "projinit" not in values:
            raise TemplateError(t("{relative}: 값이 없는 빈 자리: projinit", relative=relative))
        adapter = get_adapter(agent)
        table = adapter.wrap_hooks(agent_hooks(agent, values["projinit"], config))
        text = json.dumps(table, ensure_ascii=False, indent=2) + "\n"
        if adapter.supports_team and config.team.enabled:
            text = with_team_hooks(text, values["projinit"], agent, config)
        return text
    return render(relative, values)


def with_team_hooks(text: str, command: str, agent: str = "claude", config: Config | None = None) -> str:
    """Return the hook settings JSON of an agent with the team hooks added.

    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    settings = json.loads(text)
    hooks = settings.setdefault(get_adapter(agent).hook_top_key, {})
    for hook, group in agent_team_hooks(agent, command, config):
        hooks.setdefault(hook.event, []).append(group)
    return json.dumps(settings, ensure_ascii=False, indent=2) + "\n"
