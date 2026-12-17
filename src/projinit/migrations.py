"""The list of structural migrations that projinit upgrade applies, each with the version that introduced it.

@doc: knowledge/semantic/design/Templates.md#101-이전-목록
@doc: knowledge/semantic/design/Upgrade.md#6-이전-목록
"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Migration:
    """A structural migration with the version that introduced it.

    @doc: knowledge/semantic/design/Templates.md#101-이전-목록
    @stub: M14-T3
    """

    id: str
    since: str
    needed: Callable[[Path], bool]
    describe: Callable[[Path], list[str]]
    apply: Callable[[Path], tuple[list[str], list[str]]]


def version_key(text: str | None) -> tuple[int, ...]:
    """Return a comparable tuple for a version string, or an empty tuple when it cannot be read.

    @doc: knowledge/semantic/design/Templates.md#101-이전-목록
    @stub: M14-T3
    """
    raise NotImplementedError


# @doc: knowledge/semantic/design/Templates.md#101-이전-목록
# @stub: M14-T3
MIGRATIONS: tuple[Migration, ...] = ()


def pending_migrations(root: Path, old: str | None) -> list[Migration]:
    """Return the migrations newer than the old version that the project needs, in order.

    @doc: knowledge/semantic/design/Templates.md#101-이전-목록
    @stub: M14-T3
    """
    raise NotImplementedError
