"""Show or change the workflow settings (PR unit, question mode) of a project.

@doc: docs/design/LongRun.md#71-cli
"""

from pathlib import Path


def set_workflow_value(text: str, key: str, value: str) -> str:
    """Return the settings text with one key of the workflow table set, keeping every other line.

    @doc: docs/design/LongRun.md#71-cli
    @stub: M10-T7
    """
    raise NotImplementedError


def branch_problem(root: Path, pr_unit: str) -> str | None:
    """Say why the current work branch does not fit a new PR unit, or None when it does or is no work branch.

    @doc: docs/design/LongRun.md#71-cli
    @stub: M10-T7
    """
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    """Print the workflow settings, or change the given ones and print the result.

    @doc: docs/design/LongRun.md#71-cli
    @stub: M10-T7
    """
    raise NotImplementedError
