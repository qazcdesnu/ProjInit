"""Move a project from the docs/ layout to the knowledge/ layout of memory kinds.

@doc: docs/design/Checkers.md#17-지식-저장소-이관
"""

from collections.abc import Callable
from pathlib import Path

# @doc: docs/design/Checkers.md#17-지식-저장소-이관
OLD_DOCS = "docs"


def new_doc_path(old: str) -> str:
    """Return the knowledge-relative path for a path relative to the old docs folder.

    @doc: docs/design/Checkers.md#17-지식-저장소-이관
    @stub: M11-T2
    """
    raise NotImplementedError


def rewrite_links(text: str, old_file: Path, new_file: Path, mapping: Callable[[Path], Path]) -> str:
    """Return a markdown text with its relative links recomputed for the file's new place.

    @doc: docs/design/Checkers.md#17-지식-저장소-이관
    @stub: M11-T2
    """
    raise NotImplementedError


def rewrite_pointers(text: str) -> str:
    """Return a code text with its @doc pointers into the old docs folder moved to the knowledge folder.

    @doc: docs/design/Checkers.md#17-지식-저장소-이관
    @stub: M11-T2
    """
    raise NotImplementedError


def plan_moves(root: Path) -> list[tuple[Path, Path]]:
    """Return (old path, new path) for every markdown file in the old docs folder.

    @doc: docs/design/Checkers.md#17-지식-저장소-이관
    @stub: M11-T2
    """
    raise NotImplementedError


def migrate(root: Path, mode: str) -> list[Path]:
    """Move or copy the docs folder into the knowledge layout and fix links, pointers and settings.

    @doc: docs/design/Checkers.md#17-지식-저장소-이관
    @stub: M11-T2
    """
    raise NotImplementedError
