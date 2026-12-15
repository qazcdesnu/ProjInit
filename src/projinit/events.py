"""Event records: interactions between the user, the lead and workers, one document per milestone.

@doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
"""

from dataclasses import dataclass, field
from pathlib import Path

from projinit.config import Project
from projinit.doclib import Problem

# @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
EVENTS_GLOB = "Events-M*.md"

# @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
EVENT_KINDS = ("사용자 요청", "사용자 결정", "맡김", "보고", "수락", "반려", "사용자에게 올림")

# @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
REJECT_CRITERIA = ("보고 충돌", "지나치게 구체적", "지나치게 넓음", "결정 충돌", "근거 없음")


@dataclass
class Event:
    """One event of an event record.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    """

    number: int
    kind: str
    path: Path
    line: int
    fields: dict[str, str] = field(default_factory=dict)
    lines: list[str] = field(default_factory=list)

    @property
    def id(self) -> str:
        return f"E{self.number}"


def parse_events(path: Path, text: str | None = None) -> tuple[list[Event], list[Problem]]:
    """Read the events of one event record and report malformed event lines.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    @stub: M11-T3
    """
    raise NotImplementedError


def find_event_files(project: Project) -> list[Path]:
    """Return the event records next to the done document.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    @stub: M11-T3
    """
    raise NotImplementedError


def check_events(files: dict[Path, list[Event]], known: set[str], milestones: set[int]) -> list[Problem]:
    """Report bad names, kinds, fields and numbering across the event records.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    @stub: M11-T3
    """
    raise NotImplementedError


def check_event_placement(files: dict[Path, list[Event]], head_ids: set[str], current: set[int]) -> list[Problem]:
    """Report new events that are not in the record of a milestone in progress.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    @stub: M11-T3
    """
    raise NotImplementedError


def check_event_preservation(files: dict[Path, list[Event]], head_texts: dict[Path, str]) -> list[Problem]:
    """Report events of the last commit that are gone or lost lines.

    @doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
    @stub: M11-T3
    """
    raise NotImplementedError
