"""The worktree command: check a new worktree before work starts, and name unfinished records before it goes.

@doc: knowledge/semantic/design/Orca.md#3-worktree-점검
"""

import argparse
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from projinit import check_hooks
from projinit.check_commits import check_branch, work_statuses
from projinit.check_tasks import ONGOING_DOC, parse_records
from projinit.config import CONFIG_FILE, ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem
from projinit.fragments import list_fragments, uses_fragments
from projinit.lang import t, words
from projinit.managed import git_env
from projinit.orca import orca_status
from projinit.system import find_sh


def check_command(project: Project) -> list[Problem]:
    """Report when the program that starts projinit in the hooks cannot be found from the worktree.

    @doc: knowledge/semantic/design/Orca.md#31-worktree-setup
    """
    command = check_hooks.projinit_command(project.config)
    if command is None:
        return []
    settings = project.root / CONFIG_FILE
    try:
        words = shlex.split(command)
    except ValueError as error:
        return [Problem(settings, 1, t("실행 명령을 해석할 수 없음: {command} ({error})", command=command, error=error))]
    if not words:
        return [Problem(settings, 1, t("실행 명령이 비었음"))]
    # The shell looks the word up as the hooks will: builtins, PATH, and paths relative to the worktree root.
    sh = find_sh()
    if sh is None:
        found = shutil.which(words[0]) is not None
    else:
        looked_up = subprocess.run(
            [sh, "-c", 'command -v "$1"', "sh", words[0]], cwd=project.root, capture_output=True, stdin=subprocess.DEVNULL
        )
        found = looked_up.returncode == 0
    if not found:
        return [Problem(settings, 1, t("실행 명령의 프로그램을 찾을 수 없음: {program} (명령: {command})", program=words[0], command=command))]
    return []


def branch_warnings(project: Project) -> list[str]:
    """Say why the branch of the worktree does not lead to a work ID; an empty list when it does.

    @doc: knowledge/semantic/design/Orca.md#31-worktree-setup
    """
    shown = subprocess.run(
        ["git", "-C", str(project.root), "branch", "--show-current"], capture_output=True, encoding="utf-8", env=git_env()
    )
    name = shown.stdout.strip()
    if shown.returncode != 0 or not name:
        return [t("브랜치가 없어(detached HEAD) 작업 ID와 이을 수 없음")]
    return check_branch(name, work_statuses(project), project.config.pr_unit, project.config.host_branches)


def unfinished_records(project: Project) -> list[str]:
    """Return a line for each record of this worktree that was started but not finished.

    @doc: knowledge/semantic/design/Orca.md#32-worktree-archive
    """
    fragments, problems = list_fragments(project)
    lines = [fragment.block[0].removeprefix("## ") for fragment in fragments if fragment.state == words().running]
    lines += [problem.format(project.root) for problem in problems]
    ongoing = project.doc_path(ONGOING_DOC)
    if not uses_fragments(project) and ongoing.is_file():
        lines += [record.lines[0][1].removeprefix("## ") for record in parse_records(ongoing)[0]]
    return lines


def setup(root: Path) -> int:
    """Check the hooks and the run command of a worktree; return 1 on a problem, and only warn about the branch.

    @doc: knowledge/semantic/design/Orca.md#31-worktree-setup
    """
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    hooks_failed = check_hooks.main(["--root", str(project.root)]) != 0
    problems = check_command(project)
    for problem in problems:
        print(problem.format(project.root))
    for warning in branch_warnings(project):
        print(t("경고: {warning}", warning=warning))
    if project.config.orca:
        status = orca_status()
        print(f"Orca: {status.version or t('버전을 알 수 없음')}" if status.installed else t("Orca: 명령이 없음(점검 결과와 상관없음)"))
    if hooks_failed or problems:
        print(t("worktree setup: 문제가 있음. 고친 뒤 작업을 시작한다"))
        return 1
    print(t("worktree setup: 통과"))
    return 0


def archive(root: Path) -> int:
    """Name the unfinished records of a worktree that is about to go; always return 0.

    @doc: knowledge/semantic/design/Orca.md#32-worktree-archive
    """
    try:
        lines = unfinished_records(load_project(root))
    except Exception as error:  # noqa: BLE001 - removing a worktree must not be blocked
        print(t("worktree archive: 기록을 읽지 못함: {error}", error=error))
        return 0
    if not lines:
        print(t("worktree archive: 끝내지 않은 작업 기록 없음"))
        return 0
    if len(lines) == 1:
        print(t("worktree archive: 끝내지 않은 작업 기록 1건"))
    else:
        print(t("worktree archive: 끝내지 않은 작업 기록 {count}건", count=len(lines)))
    for line in lines:
        print(f"- {line}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run worktree setup or worktree archive; return the exit code.

    @doc: knowledge/semantic/design/Orca.md#3-worktree-점검
    """
    parser = argparse.ArgumentParser(prog="projinit worktree", description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=("setup", "archive"))
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    return (setup if args.action == "setup" else archive)(args.root)


if __name__ == "__main__":
    sys.exit(main())
