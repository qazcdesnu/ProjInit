"""Team settings: the scopes of the lead and the worker roles, and the team command that changes them.

@doc: knowledge/semantic/design/Checkers.md#19-팀-설정
"""

import argparse
import json
import re
import subprocess
from dataclasses import replace
from pathlib import Path

from projinit.config import (
    CONFIG_FILE,
    TEAM_ISOLATIONS,
    ConfigError,
    Project,
    Role,
    TeamConfig,
    load_project,
    report_config_error,
    slot_names,
)
from projinit.lang import t

# @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
EVALUATOR = "evaluator"
# @doc: knowledge/semantic/design/Team.md#161-정식-편입과-비용-안내
# @doc: knowledge/semantic/design/Language.md#98-메시지-표
def cost_notice() -> str:
    """Return the cost notice shown when using the team feature."""
    return t("혼자 할 때보다 비용이 약 2배 든다. 작고 순서가 정해진 일은 혼자가 낫다.")


# @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
DEFAULT_LEAD_PATHS = (
    "{knowledge}/prospective/**",
    "{knowledge}/episodic/**",
    "{knowledge}/semantic/Facts.md",
    "{knowledge}/index.md",
    "projinit.toml",
)
# @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
DEFAULT_SHARED_READ = (
    "{entry}",
    "CLAUDE.md",
    "{knowledge}/index.md",
    "{knowledge}/procedural/**",
    "{knowledge}/episodic/Board.md",
    "projinit.toml",
)


def lead_paths(project: Project) -> tuple[str, ...]:
    """Return the globs the lead writes.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    """
    return project.config.team.lead_paths or _filled(project, DEFAULT_LEAD_PATHS)


def shared_read(project: Project) -> tuple[str, ...]:
    """Return the globs every worker may read.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    """
    return project.config.team.shared_read or _filled(project, DEFAULT_SHARED_READ)


def _filled(project: Project, globs: tuple[str, ...]) -> tuple[str, ...]:
    knowledge = project.config.knowledge.strip("/")
    return tuple(glob.format(knowledge=knowledge, entry=project.config.entry) for glob in globs)


def matches(relative: str, globs: tuple[str, ...]) -> bool:
    """Return whether a root-relative path matches one of the globs.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    """
    relative = relative.strip("/")
    return any(_glob_re(glob).fullmatch(relative) for glob in globs)


def _glob_re(glob: str) -> re.Pattern[str]:
    glob = glob.strip("/")
    parts = []
    index = 0
    while index < len(glob):
        if glob.startswith("**/", index):
            parts.append("(?:.*/)?")
            index += 3
        elif glob.startswith("**", index):
            parts.append(".*")
            index += 2
        elif glob[index] == "*":
            parts.append("[^/]*")
            index += 1
        elif glob[index] == "?":
            parts.append("[^/]")
            index += 1
        else:
            parts.append(re.escape(glob[index]))
            index += 1
    return re.compile("".join(parts))


def unowned_files(project: Project) -> list[str]:
    """Return the tracked files no role and not the lead may write, leaving out the files projinit manages.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    """
    listed = subprocess.run(
        ["git", "-C", str(project.root), "ls-files"], capture_output=True, encoding="utf-8"
    )
    if listed.returncode != 0:
        return []
    from projinit.template import common_files, team_agent_files

    managed = set(common_files(project.config)) | set(team_agent_files(project)) | {CONFIG_FILE, ".gitignore"}
    owned = lead_paths(project) + tuple(glob for role in project.config.team.roles for glob in role.paths)
    return [path for path in listed.stdout.splitlines() if path and path not in managed and not matches(path, owned)]


def render_team_section(team: TeamConfig) -> list[str]:
    """Return the TOML lines of the team table and its role tables.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @doc: knowledge/semantic/design/Team.md#164-구현
    """
    lines = [
        "[team]",
        f"enabled = {'true' if team.enabled else 'false'}",
        f"lead_paths = {_toml_list(team.lead_paths)}",
        f"shared_read = {_toml_list(team.shared_read)}",
        f"evaluator_model = {json.dumps(team.evaluator_model, ensure_ascii=False)}",
        f"slots = {team.slots}",
        f"isolation = {json.dumps(team.isolation)}",
    ]
    for role in team.roles:
        lines += [
            "",
            f"[team.roles.{role.name}]",
            f"description = {json.dumps(role.description, ensure_ascii=False)}",
            f"paths = {_toml_list(role.paths)}",
            f"read = {_toml_list(role.read)}",
            f"model = {json.dumps(role.model, ensure_ascii=False)}",
            f"slot = {json.dumps(role.slot, ensure_ascii=False)}",
        ]
    return lines


def _toml_list(values: tuple[str, ...]) -> str:
    return "[" + ", ".join(json.dumps(value, ensure_ascii=False) for value in values) + "]"


_HEADER_RE = re.compile(r"^\s*\[\s*([^\]]+?)\s*\]")


def replace_team_section(text: str, team: TeamConfig) -> str:
    """Return the settings text with the team tables replaced, keeping the other tables.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    """
    kept: list[str] = []
    in_team = False
    for line in text.splitlines():
        header = _HEADER_RE.match(line)
        if header:
            name = header.group(1)
            in_team = name == "team" or name.startswith("team.")
        if not in_team:
            kept.append(line)
    insert_at = next((index for index, line in enumerate(kept) if line.strip() == "[template]"), None)
    section = render_team_section(team)
    if insert_at is None:
        while kept and not kept[-1].strip():
            kept.pop()
        lines = kept + ([""] if kept else []) + section
    else:
        before = kept[:insert_at]
        while before and not before[-1].strip():
            before.pop()
        lines = before + ([""] if before else []) + section + [""] + kept[insert_at:]
    return "\n".join(lines) + "\n"


def set_team_enabled(project: Project, enabled: bool) -> list[str]:
    """Turn the team on or off, rewrite the common files and return the changed paths.

    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    from projinit.init import refresh_common

    from projinit.workflow import branch_problem, set_workflow_value

    code = _write(project.root, replace(project.config.team, enabled=enabled))
    if code:
        raise ConfigError(t("팀 설정을 쓰지 못함"))
    changed = []
    if enabled and project.config.pr_unit == "task":
        problem = branch_problem(project.root, "milestone")
        if problem:
            print(t("team: PR 단위를 milestone으로 바꾸지 못했다: {problem}", problem=problem))
            print(t("team: 마일스톤 브랜치에서 `projinit workflow --pr-unit milestone`으로 바꾼다 (팀 규칙 2절)."))
        else:
            path = project.root / CONFIG_FILE
            path.write_text(set_workflow_value(path.read_text(encoding="utf-8"), "pr_unit", "milestone"), encoding="utf-8", newline="\n")
            print(t("team: 여러 작업을 함께 맡기도록 PR 단위를 milestone으로 바꿨다 (팀 규칙 2절)."))
            changed.append(CONFIG_FILE)
    return changed + refresh_common(load_project(project.root))


def main(argv: list[str] | None = None) -> int:
    """Show the team settings or change the roles; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    @doc: knowledge/semantic/design/Team.md#164-구현
    """
    parser = argparse.ArgumentParser(prog="projinit team", description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("on", help=t("팀을 켜고 공통 파일을 다시 만든다"))
    commands.add_parser("off", help=t("팀을 끄고 공통 파일을 다시 만든다"))
    settings = commands.add_parser("set", help=t("리드 쓰기 범위, 공통 읽기, 평가자 모델, 작업자 칸 수, 격리 방식을 바꾼다"))
    settings.add_argument("--lead-paths", nargs="*")
    settings.add_argument("--shared-read", nargs="*")
    settings.add_argument("--evaluator-model")
    settings.add_argument("--slots", type=int)
    settings.add_argument("--isolation", choices=TEAM_ISOLATIONS, help=t("작업자를 같은 작업 트리(none)나 git worktree(worktree)에서 띄운다"))
    role = commands.add_parser("role", help=t("역할을 더하거나 바꾸거나 지운다"))
    role_commands = role.add_subparsers(dest="role_command", required=True)
    add = role_commands.add_parser("add", help=t("역할을 더하거나 바꾼다"))
    add.add_argument("name")
    add.add_argument("--paths", nargs="+")
    add.add_argument("--description")
    add.add_argument("--read", nargs="*")
    add.add_argument("--model")
    add.add_argument("--slot", help=t("이 역할을 맡을 작업자 칸(worker-<k>). 새 역할에 주지 않으면 빈 칸을 받는다"))
    remove = role_commands.add_parser("remove", help=t("역할을 지운다"))
    remove.add_argument("name")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    team = project.config.team
    if args.command in ("on", "off"):
        from projinit.init import codex_approval_notes, codex_commands

        before = codex_commands(root)
        try:
            changed = set_team_enabled(project, args.command == "on")
        except ConfigError as error:
            return report_config_error(error)
        for relative in changed:
            print(t("다시 씀: {relative}", relative=relative))
        for note in codex_approval_notes(root, before):
            print(note)
        project = load_project(root)
    if args.command == "set":
        changes = {
            key: tuple(value) if isinstance(value, list) else value
            for key, value in (
                ("lead_paths", args.lead_paths),
                ("shared_read", args.shared_read),
                ("evaluator_model", args.evaluator_model),
                ("slots", args.slots),
                ("isolation", args.isolation),
            )
            if value is not None
        }
        code = _write(root, replace(team, **changes))
        if code:
            return code
        project = load_project(root)
        from projinit.init import write_team_agents

        for action in write_team_agents(project):
            print(t("다시 씀: {path}", path=action.path))
    if args.command == "role":
        roles = {role.name: role for role in team.roles}
        if args.role_command == "remove":
            if args.name not in roles:
                print(t("team: 역할 없음: {name}", name=args.name))
                return 1
            del roles[args.name]
        else:
            current = roles.get(args.name)
            if current is None and not args.paths:
                print(t("team: 새 역할 {name}에는 --paths가 있어야 한다", name=args.name))
                return 1
            if current is None and not args.slot:
                used = {role.slot for role in roles.values()}
                free = [name for name in slot_names(team) if name not in used]
                if not free:
                    print(t("team: 빈 작업자 칸 없음. team set --slots로 칸을 늘리거나 역할을 지운다"))
                    return 1
                args.slot = free[0]
            current = current or Role(args.name)
            changes = {
                key: tuple(value) if isinstance(value, list) else value
                for key, value in (
                    ("paths", args.paths),
                    ("description", args.description),
                    ("read", args.read),
                    ("model", args.model),
                    ("slot", args.slot),
                )
                if value is not None
            }
            roles[args.name] = replace(current, **changes)
        code = _write(root, replace(team, roles=tuple(roles.values())))
        if code:
            return code
        project = load_project(root)
        from projinit.init import write_team_agents

        for action in write_team_agents(project):
            print(t("다시 씀: {path}", path=action.path))
    _show(project)
    return 0


def _write(root: Path, team: TeamConfig) -> int:
    path = root / CONFIG_FILE
    original = path.read_text(encoding="utf-8") if path.is_file() else None
    path.write_text(replace_team_section(original or "", team), encoding="utf-8", newline="\n")
    try:
        load_project(root)
    except ConfigError as error:
        if original is None:
            path.unlink()
        else:
            path.write_text(original, encoding="utf-8", newline="\n")
        return report_config_error(error)
    return 0


def _show(project: Project) -> None:
    team = project.config.team
    print(f"team: {cost_notice()}")
    print(f"enabled = {'true' if team.enabled else 'false'}")
    print(f"lead_paths = {', '.join(lead_paths(project))}")
    print(f"shared_read = {', '.join(shared_read(project))}")
    print(t("{evaluator}: 모델 {model}", evaluator=EVALUATOR, model=team.evaluator_model) if team.evaluator_model else t("{evaluator}: 모델 리드와 같음", evaluator=EVALUATOR))
    print(t("작업자 칸: {slots}", slots=", ".join(slot_names(team))))
    print(f"isolation = {team.isolation}" + (t(' (Agent 도구에 isolation: "worktree"를 넘겨 띄운다)') if team.isolation == "worktree" else ""))
    for role in team.roles:
        extra = f"; read {', '.join(role.read)}" if role.read else ""
        model = f"; model {role.model}" if role.model else ""
        print(f"role {role.name} ({role.slot}): paths {', '.join(role.paths)}{extra}{model}" + (f" ({role.description})" if role.description else ""))
    print(t("어느 역할에도 속하지 않는 추적 파일: {count}개", count=len(unowned_files(project))))
