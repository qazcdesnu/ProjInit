"""The projinit init command: create the rule system in a folder, or rewrite its common documents.

@doc: knowledge/semantic/design/Templates.md#9-초기화-명령
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from typing import TypeVar

from projinit.config import AGENTS, Config, ConfigError, Project, load_project, report_config_error
from projinit.template import (
    AGENT_MARK,
    AGENTS_DIR,
    EXECUTABLE_FILES,
    INITIAL_FILES,
    TemplateError,
    common_files,
    TEAM_FILES,
    render,
    render_common,
    render_values,
    team_agent_files,
)

# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
DEFAULT_SOURCE = "git+https://github.com/qazcdesnu/ProjInit"
# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
NO_REPOSITORY = "아직 없음"
# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
START_HINT = "이 폴더에서 Claude Code를 열고 /start를 입력하면 첫 작업을 시작합니다."
# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
CODEX_START_HINT = (
    "Codex에서는 이 폴더를 열어 프로젝트를 신뢰하고, /hooks에서 이 프로젝트의 hook을 신뢰한 뒤 "
    "$start를 입력하면 첫 작업을 시작합니다."
)


T = TypeVar("T")


class InitError(Exception):
    """A folder that cannot be initialized.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """


def package_version() -> str:
    """Return the version of the running projinit package.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    return version("projinit")


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def repository_url(root: Path, given: str | None) -> str:
    """Return the remote repository address for the templates.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    if given:
        return given
    if root.is_dir():
        origin = _git(root, "remote", "get-url", "origin")
        if origin.returncode == 0 and origin.stdout.strip():
            return origin.stdout.strip()
    return NO_REPOSITORY


def init_project(root: Path, repository: str | None, agents: tuple[str, ...] = ("claude",)) -> list[str]:
    """Write the common and initial files into a folder and return their relative paths.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    root = root.resolve()
    agents = tuple(agent for agent in AGENTS if agent in agents)
    settings = {"version": package_version(), "source": DEFAULT_SOURCE, "repository": repository_url(root, repository)}
    config = Config(
        version=settings["version"],
        source=settings["source"],
        agents=agents,
        template=(("repository", settings["repository"]),),
    )
    targets = common_files(config) + INITIAL_FILES
    existing = [relative for relative in targets if (root / relative).exists()]
    if existing:
        raise InitError(f"이미 있는 파일이 있어 초기화하지 않음: {', '.join(existing)}")
    values = {**render_values(config), **settings, "agents": json.dumps(list(agents))}
    # Render everything first so that a template error leaves the folder untouched.
    rendered = {relative: render_common(relative, config, values) for relative in targets}
    for relative, text in rendered.items():
        _write(root / relative, text, relative in EXECUTABLE_FILES)
    if _git(root, "rev-parse", "--is-inside-work-tree").returncode != 0:
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "config", "core.hooksPath", ".githooks"], cwd=root, check=True)
    ignored = ensure_ignored(Project(root, config))
    return list(targets) + ([GITIGNORE] if ignored else [])


# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
GITIGNORE = ".gitignore"


def ensure_ignored(project: Project) -> bool:
    """Make the root .gitignore ignore the private folder; return whether the file changed.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    name = project.config.private.strip("/")
    path = project.root / GITIGNORE
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    if {f"/{name}/", f"{name}/", f"/{name}", name} & {line.strip() for line in text.splitlines()}:
        return False
    if text and not text.endswith("\n"):
        text += "\n"
    path.write_text(f"{text}/{name}/\n", encoding="utf-8")
    return True


def _write(path: Path, text: str, executable: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if executable:
        path.chmod(0o755)


# @doc: knowledge/semantic/design/Templates.md#102-미리-보기
WRITE = "쓰기"
# @doc: knowledge/semantic/design/Templates.md#102-미리-보기
DELETE = "지움"
# @doc: knowledge/semantic/design/Templates.md#102-미리-보기
MIGRATE = "이전"


@dataclass(frozen=True)
class FileAction:
    """What the refresh or upgrade does to one file.

    @doc: knowledge/semantic/design/Templates.md#102-미리-보기
    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    """

    action: str
    path: str


def refresh_actions(project: Project) -> list[FileAction]:
    """Rewrite the managed files from the templates and return what was done to each changed one.

    @doc: knowledge/semantic/design/Templates.md#102-미리-보기
    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    values = render_values(project.config)
    rendered = {relative: render_common(relative, project.config, values) for relative in common_files(project.config)}
    actions = []
    for relative, text in rendered.items():
        path = project.root / relative
        executable = relative in EXECUTABLE_FILES
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            if executable:
                path.chmod(0o755)
            continue
        _write(path, text, executable)
        actions.append(FileAction(WRITE, relative))
    if not project.config.team.enabled:
        for relative in TEAM_FILES:
            path = project.root / relative
            if path.is_file():
                path.unlink()
                actions.append(FileAction(DELETE, relative))
    actions += write_team_agents(project)
    if ensure_ignored(project):
        actions.append(FileAction(WRITE, GITIGNORE))
    return actions


def in_scratch_copy(root: Path, run: Callable[[Path], T]) -> T:
    """Run a function on a temporary copy of the project's tracked and unignored files and return its result.

    @doc: knowledge/semantic/design/Templates.md#102-미리-보기
    """
    root = root.resolve()
    listed = _git(root, "-c", "core.quotePath=false", "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if listed.returncode != 0:
        raise InitError("git 저장소가 아니라 미리 볼 수 없다")
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder).resolve() / root.name
        copy.mkdir()
        for relative in dict.fromkeys(name for name in listed.stdout.split("\0") if name):
            source = root / relative
            if source.is_file() and not source.is_symlink():
                target = copy / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        subprocess.run(["git", "init", "-q"], cwd=copy, check=True)
        return run(copy)


def refresh_common(project: Project) -> list[str]:
    """Rewrite the common files from the templates and return the ones that changed.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    """
    return [action.path for action in refresh_actions(project)]


def write_team_agents(project: Project) -> list[FileAction]:
    """Write the role definitions of the team, remove the generated ones of roles no longer configured, and return what was done to each changed file.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    """
    changed = []
    agents = team_agent_files(project)
    for relative, text in agents.items():
        path = project.root / relative
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            continue
        _write(path, text, False)
        changed.append(FileAction(WRITE, relative))
    agents_dir = project.root / AGENTS_DIR
    for path in sorted(agents_dir.glob("*.md")) if agents_dir.is_dir() else []:
        relative = path.relative_to(project.root).as_posix()
        if relative not in agents and AGENT_MARK in path.read_text(encoding="utf-8"):
            path.unlink()
            changed.append(FileAction(DELETE, relative))
    return changed


def main(argv: list[str] | None = None) -> int:
    """Initialize a folder or refresh its common documents; return the exit code.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    parser = argparse.ArgumentParser(prog="projinit init", description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--repository")
    parser.add_argument("--agent", action="append", choices=AGENTS, dest="agents")
    parser.add_argument("--refresh-common", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="--refresh-common이 바꿀 것만 보여 준다")
    parser.add_argument("--team", action="store_true", help="리드·작업자 팀을 켜고 초기화한다(Claude Code만)")
    args = parser.parse_args(argv)
    try:
        if args.refresh_common and args.dry_run:
            actions = in_scratch_copy(args.root, lambda copy: refresh_actions(load_project(copy)))
            for action in actions:
                print(f"{action.action}: {action.path}")
            print(f"init: 공통 문서 {len(actions)}개가 바뀐다 (미리 보기, 아무것도 바꾸지 않았다)")
        elif args.refresh_common:
            changed = refresh_common(load_project(args.root))
            for relative in changed:
                print(f"다시 씀: {relative}")
            print(f"init: 공통 문서 {len(changed)}개를 다시 씀")
        elif args.dry_run:
            raise InitError("--dry-run은 --refresh-common과 함께 쓴다")
        else:
            agents = tuple(args.agents or ("claude",))
            if args.team and "claude" not in agents:
                raise InitError("팀은 Claude Code에서만 쓴다: --agent claude가 있어야 함")
            created = init_project(args.root, args.repository, agents)
            if args.team:
                from projinit.team import set_team_enabled

                created += [relative for relative in set_team_enabled(load_project(args.root), True) if relative not in created]
            for relative in created:
                print(f"만듦: {relative}")
            print(f"init: 파일 {len(created)}개를 만듦")
            print(START_HINT if "claude" in agents else CODEX_START_HINT)
            if "claude" in agents and "codex" in agents:
                print(CODEX_START_HINT)
    except ConfigError as error:
        return report_config_error(error)
    except (InitError, TemplateError) as error:
        print(f"init: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
