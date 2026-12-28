"""Show or change the workflow settings (PR unit, question mode, upgrade PR) of a project.

@doc: knowledge/semantic/design/LongRun.md#71-cli
"""

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import quote

from projinit.check_commits import _BRANCH_RE, _milestone_of_branch, check_branch, work_statuses
from projinit.config import (
    CONFIG_FILE,
    PR_UNITS,
    QUESTION_MODES,
    ConfigError,
    load_project,
    report_config_error,
)
from projinit.lang import t
from projinit.template import UPGRADE_FILES

_TABLE_RE = re.compile(r"^\s*\[")
# @doc: knowledge/semantic/design/LongRun.md#71-cli
# @doc: knowledge/semantic/design/Language.md#98-메시지-표
def upgrade_pr_hint() -> str:
    """Return how to let the upgrade workflow open pull requests in the repository settings."""
    return t("갱신 PR 워크플로(.github/workflows/projinit-upgrade.yml)가 PR을 열려면 GitHub 저장소 Settings → Actions → General에서 'Allow GitHub Actions to create and approve pull requests'를 켠다. 끄려면 projinit workflow --upgrade-pr off.")


# @doc: knowledge/semantic/design/LongRun.md#74-갱신-pr-진단-i75
GH_TIMEOUT = 5


def gh(root: Path, args: list[str]) -> subprocess.CompletedProcess[str] | None:
    """Run the GitHub CLI in the project folder; return None when it is missing, fails to start or takes too long.

    @doc: knowledge/semantic/design/LongRun.md#74-갱신-pr-진단-i75
    """
    if shutil.which("gh") is None:
        return None
    # Never waits for a prompt: a missing login or a slow network only skips the check.
    env = {**os.environ, "GH_PROMPT_DISABLED": "1", "GH_NO_UPDATE_NOTIFIER": "1"}
    try:
        return subprocess.run(["gh", *args], cwd=root, capture_output=True, encoding="utf-8", timeout=GH_TIMEOUT, env=env)
    except (OSError, subprocess.SubprocessError):
        return None


def _has_origin(root: Path) -> bool:
    # Which host the origin is, gh decides: an SSH alias host (git@github-me:...) is GitHub too, and gh fails fast offline elsewhere.
    shown = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, encoding="utf-8")
    return shown.returncode == 0 and bool(shown.stdout.strip())


# @doc: knowledge/semantic/design/LongRun.md#74-갱신-pr-진단-i75
def missing_workflow_problem(branch: str) -> str:
    """Return the line that says the upgrade workflow is not on the default branch and how to fix it."""
    return t("갱신 PR: 기본 브랜치({branch})에 {path}이 없어 갱신 PR이 돌지 않는다. 이 파일을 커밋해 기본 브랜치에 넣는다.", branch=branch, path=UPGRADE_FILES[0])


# @doc: knowledge/semantic/design/LongRun.md#74-갱신-pr-진단-i75
def pr_permission_problem() -> str:
    """Return the line that says GitHub Actions may not open pull requests and how to allow it."""
    return t("갱신 PR: GitHub Actions가 PR을 만들 수 없게 되어 있다. 저장소 Settings → Actions → General에서 'Allow GitHub Actions to create and approve pull requests'를 켠다.")


def upgrade_pr_problems(root: Path) -> list[str] | None:
    """Ask GitHub whether the upgrade PR can run: the workflow on the default branch, and Actions allowed to open PRs.

    Returns one line per problem, or None when nothing could be asked (no origin, not GitHub, no gh, no login, no network).
    Only reads; it changes no repository setting.

    @doc: knowledge/semantic/design/LongRun.md#74-갱신-pr-진단-i75
    @doc: knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3
    """
    if not _has_origin(root):
        return None
    viewed = gh(root, ["repo", "view", "--json", "nameWithOwner,defaultBranchRef"])
    if viewed is None or viewed.returncode != 0:
        return None
    try:
        repo = json.loads(viewed.stdout)
        name, branch = repo["nameWithOwner"], repo["defaultBranchRef"]["name"]
    except (ValueError, KeyError, TypeError):
        return None
    problems: list[str] = []
    checked = False
    found = gh(root, ["api", f"repos/{name}/contents/{UPGRADE_FILES[0]}?ref={quote(branch, safe='')}", "--silent"])
    if found is not None and found.returncode == 0:
        checked = True
    elif found is not None and "404" in found.stderr:
        checked = True
        problems.append(missing_workflow_problem(branch))
    permissions = gh(root, ["api", f"repos/{name}/actions/permissions/workflow"])
    if permissions is not None and permissions.returncode == 0:
        try:
            allowed = json.loads(permissions.stdout)["can_approve_pull_request_reviews"]
        except (ValueError, KeyError, TypeError):
            allowed = None
        if isinstance(allowed, bool):
            checked = True
            if not allowed:
                problems.append(pr_permission_problem())
    return problems if checked else None


def set_workflow_value(text: str, key: str, value: str | bool) -> str:
    """Return the settings text with one key of the workflow table set, keeping every other line.

    @doc: knowledge/semantic/design/LongRun.md#71-cli
    """
    return set_table_value(text, "workflow", key, value)


def set_table_value(text: str, table: str, key: str, value: str | bool) -> str:
    """Return the settings text with one key of a table set, adding the table at the end when it is missing.

    @doc: knowledge/semantic/design/LongRun.md#71-cli
    @doc: knowledge/semantic/design/Learning.md#141-설정과-명령
    """
    lines = text.splitlines()
    entry = f"{key} = {str(value).lower()}" if isinstance(value, bool) else f'{key} = "{value}"'
    key_re = re.compile(rf"^\s*{re.escape(key)}\s*=")
    start = next((index for index, line in enumerate(lines) if line.strip() == f"[{table}]"), None)
    if start is None:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ([""] if lines else []) + [f"[{table}]", entry]
        return "\n".join(lines) + "\n"
    end = next((index for index in range(start + 1, len(lines)) if _TABLE_RE.match(lines[index])), len(lines))
    for index in range(start + 1, end):
        if key_re.match(lines[index]):
            lines[index] = entry
            return "\n".join(lines) + "\n"
    last = max((index for index in range(start, end) if lines[index].strip()), default=start)
    lines.insert(last + 1, entry)
    return "\n".join(lines) + "\n"


def branch_problem(root: Path, pr_unit: str) -> str | None:
    """Say why the current work branch does not fit a new PR unit, or None when it does or is no work branch.

    @doc: knowledge/semantic/design/LongRun.md#71-cli
    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    shown = subprocess.run(
        ["git", "-C", str(root), "branch", "--show-current"], capture_output=True, encoding="utf-8"
    )
    name = shown.stdout.strip()
    if shown.returncode != 0 or not name:
        return None
    if _milestone_of_branch(name) is None and not _BRANCH_RE.match(name):
        return None
    problems = check_branch(name, work_statuses(load_project(root)), pr_unit)
    return problems[0] if problems else None


def main(argv: list[str] | None = None) -> int:
    """Print the workflow settings, or change the given ones and print the result.

    @doc: knowledge/semantic/design/LongRun.md#71-cli
    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    """
    parser = argparse.ArgumentParser(prog="projinit workflow", description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--pr-unit", choices=PR_UNITS)
    parser.add_argument("--questions", choices=QUESTION_MODES)
    parser.add_argument("--upgrade-pr", choices=("on", "off"), help=t("새 ProjInit 버전이 나오면 갱신 PR을 여는 워크플로를 켜고 끈다"))
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        config = load_project(root).config
    except ConfigError as error:
        return report_config_error(error)
    changes: dict[str, str | bool] = {key: value for key, value in (("pr_unit", args.pr_unit), ("questions", args.questions)) if value}
    if args.upgrade_pr:
        changes["upgrade_pr"] = args.upgrade_pr == "on"
    if changes.get("pr_unit", config.pr_unit) != config.pr_unit:
        problem = branch_problem(root, changes["pr_unit"])
        if problem:
            print(t("workflow: 지금 브랜치에서 PR 단위를 바꿀 수 없다: {problem}", problem=problem))
            print(t("workflow: 새 PR 단위에 맞는 작업 브랜치를 먼저 만들고 그 위에서 바꾼다."))
            return 1
    if changes:
        path = root / CONFIG_FILE
        original = path.read_text(encoding="utf-8") if path.is_file() else None
        text = original or ""
        for key, value in changes.items():
            text = set_workflow_value(text, key, value)
        path.write_text(text, encoding="utf-8", newline="\n")
        try:
            config = load_project(root).config
        except ConfigError as error:
            if original is None:
                path.unlink()
            else:
                path.write_text(original, encoding="utf-8", newline="\n")
            return report_config_error(error)
    if "upgrade_pr" in changes:
        from projinit.init import note_refresh, refresh_actions

        actions = refresh_actions(load_project(root))
        note_refresh(root, actions)
        for action in actions:
            print(f"{action.label}: {action.path}")
    # Viewing the settings or turning the upgrade PR on asks GitHub whether it can run (E333); it only tells.
    problems = upgrade_pr_problems(root) if config.upgrade_pr and (not changes or changes.get("upgrade_pr") is True) else None
    if changes.get("upgrade_pr") is True and problems is None:
        print(upgrade_pr_hint())
    print(f"pr_unit = {config.pr_unit} ({', '.join(PR_UNITS)})")
    print(f"questions = {config.questions} ({', '.join(QUESTION_MODES)})")
    print(f"upgrade_pr = {'on' if config.upgrade_pr else 'off'} (on, off)")
    for problem in problems or ():
        print(problem)
    return 0
