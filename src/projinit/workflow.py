"""Show or change the workflow settings (PR unit, question mode) of a project.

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

_TABLE_RE = re.compile(r"^\s*\[")
# @doc: knowledge/semantic/design/LongRun.md#71-cli
# @stub: M14-T6
UPGRADE_PR_HINT = ""


def set_workflow_value(text: str, key: str, value: str) -> str:
    """Return the settings text with one key of the workflow table set, keeping every other line.

    @doc: knowledge/semantic/design/LongRun.md#71-cli
    """
    lines = text.splitlines()
    entry = f'{key} = "{value}"'
    key_re = re.compile(rf"^\s*{re.escape(key)}\s*=")
    start = next((index for index, line in enumerate(lines) if line.strip() == "[workflow]"), None)
    if start is None:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ([""] if lines else []) + ["[workflow]", entry]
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
    """
    parser = argparse.ArgumentParser(prog="projinit workflow", description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--pr-unit", choices=PR_UNITS)
    parser.add_argument("--questions", choices=QUESTION_MODES)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        config = load_project(root).config
    except ConfigError as error:
        return report_config_error(error)
    changes = {key: value for key, value in (("pr_unit", args.pr_unit), ("questions", args.questions)) if value}
    if changes.get("pr_unit", config.pr_unit) != config.pr_unit:
        problem = branch_problem(root, changes["pr_unit"])
        if problem:
            print(f"workflow: 지금 브랜치에서 PR 단위를 바꿀 수 없다: {problem}")
            print("workflow: 새 PR 단위에 맞는 작업 브랜치를 먼저 만들고 그 위에서 바꾼다.")
            return 1
    if changes:
        path = root / CONFIG_FILE
        original = path.read_text(encoding="utf-8") if path.is_file() else None
        text = original or ""
        for key, value in changes.items():
            text = set_workflow_value(text, key, value)
        path.write_text(text, encoding="utf-8")
        try:
            config = load_project(root).config
        except ConfigError as error:
            if original is None:
                path.unlink()
            else:
                path.write_text(original, encoding="utf-8")
            return report_config_error(error)
    print(f"pr_unit = {config.pr_unit} ({', '.join(PR_UNITS)})")
    print(f"questions = {config.questions} ({', '.join(QUESTION_MODES)})")
    return 0
