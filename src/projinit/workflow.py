"""Show or change the workflow settings (PR unit, question mode, upgrade PR) of a project.

@doc: knowledge/semantic/design/LongRun.md#71-cli
"""

import argparse
import re
import subprocess
from pathlib import Path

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

_TABLE_RE = re.compile(r"^\s*\[")
# @doc: knowledge/semantic/design/LongRun.md#71-cli
# @doc: knowledge/semantic/design/Language.md#98-메시지-표
def upgrade_pr_hint() -> str:
    """Return how to let the upgrade workflow open pull requests in the repository settings."""
    return t("갱신 PR 워크플로(.github/workflows/projinit-upgrade.yml)가 PR을 열려면 GitHub 저장소 Settings → Actions → General에서 'Allow GitHub Actions to create and approve pull requests'를 켠다. 끄려면 projinit workflow --upgrade-pr off.")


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
        if config.upgrade_pr:
            print(upgrade_pr_hint())
    print(f"pr_unit = {config.pr_unit} ({', '.join(PR_UNITS)})")
    print(f"questions = {config.questions} ({', '.join(QUESTION_MODES)})")
    print(f"upgrade_pr = {'on' if config.upgrade_pr else 'off'} (on, off)")
    return 0
