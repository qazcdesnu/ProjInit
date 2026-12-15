"""The blackboard of a lead and worker team: its format check and the hook that hands it to workers.

@doc: knowledge/semantic/design/Checkers.md#20-blackboard
"""

from dataclasses import dataclass
from pathlib import Path

from projinit.doclib import Problem
from projinit.config import Project

# @doc: knowledge/semantic/design/Checkers.md#20-blackboard
BOARD_DOC = "Board.md"


@dataclass(frozen=True)
class Assignment:
    """One assigned piece of work on the blackboard.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    """

    id: str
    role: str
    line: int
    fields: dict[str, str]


def parse_board(path: Path) -> tuple[list[Assignment], list[Problem]]:
    """Return the assignments of a blackboard and its format problems.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    @stub: M9-T3
    """
    raise NotImplementedError


def check_board(path: Path, assignments: list[Assignment], known: set[str], roles: set[str]) -> list[Problem]:
    """Return problems with the work IDs and roles of the assignments.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    @stub: M9-T3
    """
    raise NotImplementedError


def board_context(project: Project, event: dict) -> str | None:
    """Return the blackboard text to hand to the agent of a hook event, or None.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    @stub: M9-T3
    """
    raise NotImplementedError


def team_board_main(argv: list[str] | None = None) -> int:
    """Run the team-board hook on the JSON from stdin; always return 0.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    @stub: M9-T3
    """
    raise NotImplementedError
