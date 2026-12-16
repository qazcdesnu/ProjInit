"""Write task management records with commands instead of editing them by hand.

@doc: knowledge/semantic/design/Checkers.md#25-기록-명령
"""

from dataclasses import dataclass, field
from pathlib import Path

from projinit.config import Project
from projinit.doclib import Problem


class RecordError(Exception):
    """A record command stopped without writing.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """


@dataclass
class Change:
    """The new contents of the files that one command changes.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """

    files: dict[Path, str] = field(default_factory=dict)


def apply_change(project: Project, change: Change) -> list[str]:
    """Write a change after checking before and after, undoing it if the after check fails.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


def append_to_section(lines: list[str], section: str, line: str) -> list[str]:
    """Append a line to a section of one record, creating the section in record order if needed.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


def task_start(project: Project, work_id: str, today: str, **options: object) -> Change:
    """Mark a task or issue in progress and add its ongoing record.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


def task_append(project: Project, work_id: str, section: str, line: str) -> Change:
    """Append a line to a section of an ongoing record.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


def changed_files(project: Project, work_id: str) -> list[str]:
    """Return the files changed since the record of a task was first committed.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


def task_done(project: Project, work_id: str, today: str, result: str, facts: str, verify: str | None) -> Change:
    """Complete a task: fill its record, move it to the done document, mark it done and archive.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


def task_cancel(project: Project, work_id: str, today: str, reason: str) -> Change:
    """Cancel a task and move its record to the done document.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


def archive_milestone(done_text: str, roadmap_text: str, milestone: int) -> tuple[str, str]:
    """Return the done document without a closed milestone's records and the archive document.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


def task_show(project: Project, work_id: str | None) -> str:
    """Return the list of ongoing records or one record.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    """Run a task record command and print the result; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#25-기록-명령
    @stub: M13-T2
    """
    raise NotImplementedError


__all__ = ["Problem"]
