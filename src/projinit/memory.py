"""Search the knowledge folder with an in-memory full text index, no models and no stored index.

@doc: knowledge/semantic/design/Checkers.md#18-기억-검색
"""

from dataclasses import dataclass
from pathlib import Path

from projinit.config import Project


@dataclass(frozen=True)
class SearchUnit:
    """One searchable unit: a fact, an event, a record section or a document section.

    @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
    """

    kind: str
    id: str
    path: Path
    line: int
    date: str
    text: str
    replaced: bool = False


def collect_units(project: Project) -> list[SearchUnit]:
    """Return the searchable units of the semantic and episodic folders.

    @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
    @stub: M11-T6
    """
    raise NotImplementedError


def search(
    units: list[SearchUnit], query: str, kind: str | None = None, limit: int = 10, include_replaced: bool = False
) -> list[tuple[SearchUnit, str]]:
    """Return (unit, matched line) pairs ranked by BM25.

    @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
    @stub: M11-T6
    """
    raise NotImplementedError


def format_hit(unit: SearchUnit, snippet: str, root: Path) -> str:
    """Return the printed lines of one result.

    @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
    @stub: M11-T6
    """
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    """Run the memory search command and print the results; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
    @stub: M11-T6
    """
    raise NotImplementedError
