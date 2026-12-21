"""The list of structural migrations that projinit upgrade applies, each with the version that introduced it.

@doc: knowledge/semantic/design/Templates.md#101-이전-목록
@doc: knowledge/semantic/design/Upgrade.md#6-이전-목록
"""

import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from projinit.config import CONFIG_FILE, Config, load_project
from projinit.migrate import find_old_paths, migrate, needs_migration, old_docs_name, plan_moves
from projinit.template import common_files

_NOTE_LIMIT = 50
_NUMBER_RE = re.compile(r"\d+")


@dataclass(frozen=True)
class Migration:
    """A structural migration with the version that introduced it.

    @doc: knowledge/semantic/design/Templates.md#101-이전-목록
    """

    id: str
    since: str
    needed: Callable[[Path], bool]
    describe: Callable[[Path], list[str]]
    apply: Callable[[Path], tuple[list[str], list[str]]]


def version_key(text: str | None) -> tuple[int, ...]:
    """Return a comparable tuple for a version string, or an empty tuple when it cannot be read.

    @doc: knowledge/semantic/design/Templates.md#101-이전-목록
    """
    if not text:
        return ()
    parts = text.strip().lstrip("v").split(".")
    numbers = []
    for part in parts:
        match = _NUMBER_RE.match(part)
        if not match:
            return ()
        numbers.append(int(match.group(0)))
    return tuple(numbers)


def _describe_layout(root: Path) -> list[str]:
    old_name = old_docs_name(root)
    moves = plan_moves(root, old_name)
    return [f"{old_name}/의 문서 {len(moves)}개를 {Config.knowledge}/ 구조로 옮기고 링크, 포인터, 설정 키를 고친다"]


def _apply_layout(root: Path) -> tuple[list[str], list[str]]:
    root = root.resolve()
    old_name = old_docs_name(root)
    moved = [path.relative_to(root).as_posix() for path in migrate(root, "move")]
    # The upgrade rewrites the managed files next, so old paths in them need no note.
    managed = set(common_files(load_project(root).config))
    found = sorted(entry for entry in find_old_paths(root, old_name) if entry[0] not in managed)
    return moved, _old_path_notes(found, old_name)


def _old_path_notes(found: list[tuple[str, int, str]], old_name: str) -> list[str]:
    if not found:
        return []
    notes = [f"옛 문서 경로({old_name}/)가 남은 곳이 {len(found)}곳 있다. 고치지 않았다. 필요하면 {Config.knowledge}/ 경로로 고친다:"]
    notes += [f"{path}:{number}: {line}" for path, number, line in found[:_NOTE_LIMIT]]
    if len(found) > _NOTE_LIMIT:
        notes.append(f"… 외 {len(found) - _NOTE_LIMIT}곳")
    return notes


_ENTRY_RE = re.compile(r'^(\s*entry\s*=\s*)"CLAUDE\.md"', re.MULTILINE)


def _entry_is_claude(root: Path) -> bool:
    path = root / CONFIG_FILE
    return path.is_file() and bool(_ENTRY_RE.search(path.read_text(encoding="utf-8")))


def _describe_entry(root: Path) -> list[str]:
    return ["설정의 진입 문서(paths.entry)를 CLAUDE.md에서 AGENTS.md로 바꾼다. CLAUDE.md는 AGENTS.md를 가져오는 파일이 된다"]


def _apply_entry(root: Path) -> tuple[list[str], list[str]]:
    path = root / CONFIG_FILE
    path.write_text(_ENTRY_RE.sub(r'\1"AGENTS.md"', path.read_text(encoding="utf-8"), count=1), encoding="utf-8", newline="\n")
    return [CONFIG_FILE], []


# @doc: knowledge/semantic/design/Templates.md#101-이전-목록
MIGRATIONS: tuple[Migration, ...] = (
    Migration("knowledge-layout", "0.5.0", needs_migration, _describe_layout, _apply_layout),
    Migration("agents-entry", "0.9.0", _entry_is_claude, _describe_entry, _apply_entry),
)


def pending_migrations(root: Path, old: str | None) -> list[Migration]:
    """Return the migrations newer than the old version that the project needs, in order.

    @doc: knowledge/semantic/design/Templates.md#101-이전-목록
    """
    old_key = version_key(old)
    return [
        migration
        for migration in MIGRATIONS
        if (not old_key or version_key(migration.since) > old_key) and migration.needed(root)
    ]
