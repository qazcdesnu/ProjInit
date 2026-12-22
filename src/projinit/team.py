"""Team settings: the scopes of the lead and the worker roles, and the team command that changes them.

@doc: knowledge/semantic/design/Checkers.md#19-팀-설정
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

from projinit.config import (
    CONFIG_FILE,
    SECOND_AGENTS,
    TEAM_ISOLATIONS,
    ConfigError,
    Project,
    Role,
    TeamConfig,
    load_project,
    report_config_error,
    slot_names,
)

# @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
EVALUATOR = "evaluator"
# @doc: knowledge/semantic/design/Team.md#161-실험-기능
EXPERIMENTAL_NOTICE = "팀은 실험 기능이다. 설정과 hook, 역할 본문, 보고 형식이 1.x 안에서 바뀔 수 있고 1.0 호환성 약속에 들지 않는다."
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
# @doc: knowledge/semantic/design/Team.md#172-다른-에이전트의-반례
SECOND_AGENT_COMMANDS = {"codex": ("codex", "exec", "--sandbox", "read-only", "--ephemeral", "-C", "{root}", "-")}
# @doc: knowledge/semantic/design/Team.md#172-다른-에이전트의-반례
COUNTEREXAMPLES_TIMEOUT = 900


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
    @doc: knowledge/semantic/design/Team.md#174-구현
    """
    lines = [
        "[team]",
        f"enabled = {'true' if team.enabled else 'false'}",
        f"lead_paths = {_toml_list(team.lead_paths)}",
        f"shared_read = {_toml_list(team.shared_read)}",
        f"evaluator_model = {json.dumps(team.evaluator_model, ensure_ascii=False)}",
        f"second_agent = {json.dumps(team.second_agent)}",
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
        raise ConfigError("팀 설정을 쓰지 못함")
    changed = []
    if enabled and project.config.pr_unit == "task":
        problem = branch_problem(project.root, "milestone")
        if problem:
            print(f"team: PR 단위를 milestone으로 바꾸지 못했다: {problem}")
            print("team: 마일스톤 브랜치에서 `projinit workflow --pr-unit milestone`으로 바꾼다 (팀 규칙 2절).")
        else:
            path = project.root / CONFIG_FILE
            path.write_text(set_workflow_value(path.read_text(encoding="utf-8"), "pr_unit", "milestone"), encoding="utf-8", newline="\n")
            print("team: 여러 작업을 함께 맡기도록 PR 단위를 milestone으로 바꿨다 (팀 규칙 2절).")
            changed.append(CONFIG_FILE)
    return changed + refresh_common(load_project(project.root))


def main(argv: list[str] | None = None) -> int:
    """Show the team settings or change the roles; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    @doc: knowledge/semantic/design/Team.md#164-구현
    @doc: knowledge/semantic/design/Team.md#174-구현
    """
    parser = argparse.ArgumentParser(prog="projinit team", description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("on", help="팀을 켜고 공통 파일을 다시 만든다")
    commands.add_parser("off", help="팀을 끄고 공통 파일을 다시 만든다")
    settings = commands.add_parser("set", help="리드 쓰기 범위, 공통 읽기, 평가자 모델, 다른 에이전트, 작업자 칸 수, 격리 방식을 바꾼다")
    settings.add_argument("--lead-paths", nargs="*")
    settings.add_argument("--shared-read", nargs="*")
    settings.add_argument("--evaluator-model")
    settings.add_argument(
        "--second-agent", choices=(*SECOND_AGENTS[1:], "none"), help="평가자가 반례를 함께 짓게 할 다른 에이전트. none이면 끈다"
    )
    settings.add_argument("--slots", type=int)
    settings.add_argument("--isolation", choices=TEAM_ISOLATIONS, help="작업자를 같은 작업 트리(none)나 git worktree(worktree)에서 띄운다")
    role = commands.add_parser("role", help="역할을 더하거나 바꾸거나 지운다")
    role_commands = role.add_subparsers(dest="role_command", required=True)
    add = role_commands.add_parser("add", help="역할을 더하거나 바꾼다")
    add.add_argument("name")
    add.add_argument("--paths", nargs="+")
    add.add_argument("--description")
    add.add_argument("--read", nargs="*")
    add.add_argument("--model")
    add.add_argument("--slot", help="이 역할을 맡을 작업자 칸(worker-<k>). 새 역할에 주지 않으면 빈 칸을 받는다")
    remove = role_commands.add_parser("remove", help="역할을 지운다")
    remove.add_argument("name")
    counter = commands.add_parser("counterexamples", help="다른 에이전트에게 맡긴 일의 설계만 보고 반례를 짓게 하고 그 답을 출력한다")
    counter.add_argument("task_id")
    counter.add_argument("--timeout", type=float, default=COUNTEREXAMPLES_TIMEOUT, help=f"초 단위 상한 (기본 {COUNTEREXAMPLES_TIMEOUT})")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    if args.command == "counterexamples":
        return counterexamples_main(project, args.task_id, args.timeout)
    team = project.config.team
    if args.command in ("on", "off"):
        try:
            changed = set_team_enabled(project, args.command == "on")
        except ConfigError as error:
            return report_config_error(error)
        for relative in changed:
            print(f"다시 씀: {relative}")
        project = load_project(root)
    if args.command == "set":
        changes = {
            key: tuple(value) if isinstance(value, list) else value
            for key, value in (
                ("lead_paths", args.lead_paths),
                ("shared_read", args.shared_read),
                ("evaluator_model", args.evaluator_model),
                ("second_agent", "" if args.second_agent == "none" else args.second_agent),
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
            print(f"다시 씀: {action.path}")
    if args.command == "role":
        roles = {role.name: role for role in team.roles}
        if args.role_command == "remove":
            if args.name not in roles:
                print(f"team: 역할 없음: {args.name}")
                return 1
            del roles[args.name]
        else:
            current = roles.get(args.name)
            if current is None and not args.paths:
                print(f"team: 새 역할 {args.name}에는 --paths가 있어야 한다")
                return 1
            if current is None and not args.slot:
                used = {role.slot for role in roles.values()}
                free = [name for name in slot_names(team) if name not in used]
                if not free:
                    print(f"team: 빈 작업자 칸 없음. team set --slots로 칸을 늘리거나 역할을 지운다")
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
            print(f"다시 씀: {action.path}")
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
    print(f"team: {EXPERIMENTAL_NOTICE}")
    print(f"enabled = {'true' if team.enabled else 'false'}")
    print(f"lead_paths = {', '.join(lead_paths(project))}")
    print(f"shared_read = {', '.join(shared_read(project))}")
    print(f"{EVALUATOR}: 모델 {team.evaluator_model or '리드와 같음'}")
    print(f"second_agent = {team.second_agent or '없음 (꺼짐)'}")
    print(f"작업자 칸: {', '.join(slot_names(team))}")
    print(f"isolation = {team.isolation}" + (" (Agent 도구에 isolation: \"worktree\"를 넘겨 띄운다)" if team.isolation == "worktree" else ""))
    for role in team.roles:
        extra = f"; read {', '.join(role.read)}" if role.read else ""
        model = f"; model {role.model}" if role.model else ""
        print(f"role {role.name} ({role.slot}): paths {', '.join(role.paths)}{extra}{model}" + (f" ({role.description})" if role.description else ""))
    print(f"어느 역할에도 속하지 않는 추적 파일: {len(unowned_files(project))}개")


_SECTION_END_RE = re.compile(r"^#{2,3} ")
_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
_CODE_RE = re.compile(r"`([^`\s]+)`")


def counterexamples_main(project: Project, task_id: str, timeout: float) -> int:
    """Have the second agent write counterexamples from the design of an assignment and print its last answer.

    @doc: knowledge/semantic/design/Team.md#172-다른-에이전트의-반례
    @doc: knowledge/semantic/design/Team.md#174-구현
    """
    from projinit.board import BOARD_DOC, parse_board
    from projinit.template import render

    def fail(reason: str) -> int:
        print(f"team counterexamples: {reason}", file=sys.stderr)
        return 1

    agent = project.config.team.second_agent
    if not agent:
        return fail("[team] second_agent가 꺼져 있다. 자기 반례로만 평가한다")
    board = project.doc_path(BOARD_DOC)
    if not board.is_file():
        return fail(f"blackboard가 없다: {board.relative_to(project.root).as_posix()}")
    assignments, _ = parse_board(board)
    starts = [assignment.line for assignment in assignments if assignment.id == task_id]
    if not starts:
        return fail(f"blackboard에 맡긴 일이 없다: {task_id}")
    lines = board.read_text(encoding="utf-8").splitlines()
    sections = [_section_text(lines, start) for start in starts]
    documents = _document_paths(project, board, "\n".join(sections))
    prompt = render(
        "team/counterexamples.md",
        {
            "assignment": "\n\n".join(sections),
            "documents": "\n".join(f"- `{path}`" for path in documents) or "- 없음 (맡긴 일만 본다)",
        },
    )
    command = [part.format(root=project.root) for part in SECOND_AGENT_COMMANDS[agent]]
    if shutil.which(command[0]) is None:
        return fail(f"{agent} CLI가 없다: {command[0]}")
    try:
        result = subprocess.run(command, input=prompt, capture_output=True, encoding="utf-8", timeout=timeout)
    except subprocess.TimeoutExpired:
        return fail(f"{agent}가 {timeout:g}초 안에 끝나지 않았다")
    except OSError as error:
        return fail(f"{agent}를 부르지 못했다: {error}")
    if result.returncode != 0:
        tail = "\n".join((result.stderr or "").strip().splitlines()[-5:])
        return fail(f"{agent}가 {result.returncode}로 끝났다" + (f"\n{tail}" if tail else ""))
    if not result.stdout.strip():
        return fail(f"{agent}의 답이 비었다")
    sys.stdout.write(result.stdout if result.stdout.endswith("\n") else result.stdout + "\n")
    return 0


def _section_text(lines: list[str], start: int) -> str:
    """Return an assignment section from its heading (1-based line) to the next level 2 or 3 heading."""
    taken = [lines[start - 1]]
    fence = False
    for line in lines[start:]:
        if _FENCE_RE.match(line):
            fence = not fence
        elif not fence and _SECTION_END_RE.match(line):
            break
        taken.append(line)
    while taken and not taken[-1].strip():
        taken.pop()
    return "\n".join(taken)


def _document_paths(project: Project, board: Path, text: str) -> list[str]:
    """Return the knowledge store documents a section names by a link or inline code, root-relative and in order."""
    knowledge = project.knowledge_dir.resolve()
    root = project.root.resolve()
    found: list[str] = []
    references = sorted([*_LINK_RE.finditer(text), *_CODE_RE.finditer(text)], key=lambda match: match.start())
    candidates = [(board.parent if match.re is _LINK_RE else project.root, match.group(1)) for match in references]
    for base, target in candidates:
        if "://" in target or target.startswith(("#", "mailto:")):
            continue
        path_part, _, anchor = target.partition("#")
        if not path_part:
            continue
        path = (base / path_part).resolve()
        if not path.is_file() or not path.is_relative_to(knowledge):
            continue
        relative = path.relative_to(root).as_posix() + (f"#{anchor}" if anchor else "")
        if relative not in found:
            found.append(relative)
    return found
