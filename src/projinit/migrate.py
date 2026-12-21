"""Move a project from the docs/ layout to the knowledge/ layout of memory kinds.

@doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
"""

import os
import re
import shutil
import subprocess
import tomllib
from collections.abc import Callable
from pathlib import Path, PurePosixPath

from projinit.config import CONFIG_FILE, INDEX_NAME, Config, doc_kind, load_project
from projinit.doclib import CODE_SUFFIXES, README_DOC, find_reference_docs, is_external

# @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
OLD_DOCS = "docs"

_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_LINK_RE = re.compile(r"(?<!!)(\[[^\]]*\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")
_CODE_SPAN_RE = re.compile(r"(`+)(.+?)\1")
_POINTER_RE = re.compile(r"(@doc:\s*)" + re.escape(OLD_DOCS) + r"/([^\s#]+)")
_MAX_SCAN_BYTES = 1_000_000
_DOCS_KEY_RE = re.compile(r'^(\s*)docs(\s*=\s*)"[^"]*"', re.MULTILINE)


def new_doc_path(old: str) -> str:
    """Return the knowledge-relative path for a path relative to the old docs folder.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    """
    if old == INDEX_NAME:
        return old
    return f"{doc_kind(old)}/{old}"


def old_doc_path(new: str, knowledge: str = Config.knowledge) -> str | None:
    """Return the old docs path of a repository-relative knowledge path, or None outside the knowledge folder.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    """
    parts = PurePosixPath(new).parts
    if len(parts) < 2 or parts[0] != knowledge:
        return None
    if parts[1:] == (INDEX_NAME,):
        return f"{OLD_DOCS}/{INDEX_NAME}"
    if len(parts) < 3:
        return None
    return "/".join((OLD_DOCS, *parts[2:]))


def rewrite_links(text: str, old_file: Path, new_file: Path, mapping: Callable[[Path], Path]) -> str:
    """Return a markdown text with its relative links recomputed for the file's new place.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    """

    def fix(match: re.Match[str]) -> str:
        target = match.group(2)
        if is_external(target) or target.startswith("#"):
            return match.group(0)
        path, hash_, anchor = target.partition("#")
        old_target = Path(os.path.normpath(old_file.parent / path))
        new_target = mapping(old_target)
        relative = Path(os.path.relpath(new_target, new_file.parent)).as_posix()
        return f"{match.group(1)}{relative}{hash_}{anchor}{match.group(3)}"

    lines = []
    fence = ""
    for line in text.splitlines(keepends=True):
        opened = _FENCE_RE.match(line)
        if fence:
            if opened and opened.group(1)[0] == fence[0] and len(opened.group(1)) >= len(fence):
                fence = ""
            lines.append(line)
            continue
        if opened:
            fence = opened.group(1)
            lines.append(line)
            continue
        pieces = []
        last = 0
        for span in _CODE_SPAN_RE.finditer(line):
            pieces.append(_LINK_RE.sub(fix, line[last : span.start()]))
            pieces.append(span.group(0))
            last = span.end()
        pieces.append(_LINK_RE.sub(fix, line[last:]))
        lines.append("".join(pieces))
    return "".join(lines)


def rewrite_pointers(text: str, knowledge: str = Config.knowledge, old_name: str = OLD_DOCS) -> str:
    """Return a code text with its @doc pointers into the old docs folder moved to the knowledge folder.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    """
    pattern = _POINTER_RE if old_name == OLD_DOCS else re.compile(r"(@doc:\s*)" + re.escape(old_name) + r"/([^\s#]+)")
    return pattern.sub(lambda match: f"{match.group(1)}{knowledge}/{new_doc_path(match.group(2))}", text)


def rewrite_plain_paths(text: str, knowledge: str = Config.knowledge, old_name: str = OLD_DOCS) -> str:
    """Return a text with the old document paths written outside links moved to the knowledge layout.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    """
    pattern = re.compile(r"(?<![\w./-])" + re.escape(old_name) + r"/([\w./-]*\.md)")
    return pattern.sub(lambda match: f"{knowledge}/{new_doc_path(match.group(1))}", text)


def find_old_paths(root: Path, old_name: str = OLD_DOCS) -> list[tuple[str, int, str]]:
    """Return where tracked text files still mention the old document folder.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    @doc: knowledge/semantic/design/Templates.md#101-이전-목록
    """
    root = root.resolve()
    listed = subprocess.run(
        ["git", "-C", str(root), "-c", "core.quotePath=false", "ls-files", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
        encoding="utf-8",
    )
    if listed.returncode != 0:
        return []
    project = load_project(root)
    skipped = [
        project.knowledge_dir / "episodic",
        project.legacy_dir,
        project.private_dir,
        root / old_name,
    ]
    pattern = re.compile(r"(?<![\w./-])" + re.escape(old_name) + r"/")
    found = []
    for relative in dict.fromkeys(listed.stdout.splitlines()):
        path = root / relative
        if not path.is_file() or any(path.is_relative_to(folder) for folder in skipped):
            continue
        try:
            if path.stat().st_size > _MAX_SCAN_BYTES:
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            if pattern.search(line):
                found.append((relative, number, line.strip()))
    return found


def old_docs_name(root: Path) -> str:
    """Return the old docs folder name: the paths.docs setting if it is still there, else docs.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    """
    path = root / CONFIG_FILE
    if path.is_file():
        value = tomllib.loads(path.read_text(encoding="utf-8")).get("paths", {}).get("docs")
        if isinstance(value, str) and value:
            return value.strip("/")
    return OLD_DOCS


def needs_migration(root: Path) -> bool:
    """Return whether a project still uses the old docs layout.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    """
    path = root / CONFIG_FILE
    if path.is_file() and "docs" in tomllib.loads(path.read_text(encoding="utf-8")).get("paths", {}):
        return True
    return (root / OLD_DOCS).is_dir() and not (root / Config.knowledge).exists()


def plan_moves(root: Path, old_name: str = OLD_DOCS) -> list[tuple[Path, Path]]:
    """Return (old path, new path) for every file in the old docs folder.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    """
    old_dir = root / old_name
    if not old_dir.is_dir():
        return []
    moves = []
    for path in sorted(old_dir.rglob("*")):
        if path.is_file() and path.name != ".DS_Store":
            relative = path.relative_to(old_dir).as_posix()
            moves.append((path, root / Config.knowledge / new_doc_path(relative)))
    return moves


def migrate(root: Path, mode: str) -> list[Path]:
    """Move or copy the docs folder into the knowledge layout and fix links, pointers and settings.

    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    @doc: knowledge/semantic/design/Templates.md#101-이전-목록
    """
    if mode not in ("move", "copy"):
        raise ValueError(f"unknown mode: {mode}")
    root = root.resolve()
    old_name = old_docs_name(root)
    _rename_settings_key(root)
    moves = plan_moves(root, old_name)
    old_dir = root / old_name
    new_dir = root / Config.knowledge

    def mapping(path: Path) -> Path:
        # Map every path under the old folder, also documents that do not exist yet (optional links).
        if path == old_dir or not path.is_relative_to(old_dir):
            return path
        return new_dir / new_doc_path(path.relative_to(old_dir).as_posix())

    changed = []
    for old, new in moves:
        new.parent.mkdir(parents=True, exist_ok=True)
        if old.suffix == ".md":
            new.write_text(rewrite_links(old.read_text(encoding="utf-8"), old, new, mapping), encoding="utf-8", newline="\n")
        else:
            shutil.copy2(old, new)
        changed.append(new)
    settings = root / CONFIG_FILE
    if settings.is_file():
        text = settings.read_text(encoding="utf-8")
        fixed = rewrite_plain_paths(text, Config.knowledge, old_name)
        if fixed != text:
            settings.write_text(fixed, encoding="utf-8", newline="\n")
            changed.append(settings)
    project = load_project(root)
    for doc in (*project.entry_docs, root / README_DOC, *find_reference_docs(project)):
        if doc.is_file():
            text = doc.read_text(encoding="utf-8")
            fixed = rewrite_links(text, doc, doc, mapping)
            if fixed != text:
                doc.write_text(fixed, encoding="utf-8", newline="\n")
                changed.append(doc)
    for code_root in project.code_roots:
        if not code_root.is_dir():
            continue
        for path in sorted(code_root.rglob("*")):
            if path.is_file() and path.suffix in CODE_SUFFIXES:
                text = path.read_text(encoding="utf-8")
                fixed = rewrite_pointers(text, project.config.knowledge, old_name)
                if fixed != text:
                    path.write_text(fixed, encoding="utf-8", newline="\n")
                    changed.append(path)
    if mode == "move":
        for old, _ in moves:
            old.unlink()
        shutil.rmtree(old_dir, ignore_errors=True)
    return changed


def _rename_settings_key(root: Path) -> None:
    path = root / CONFIG_FILE
    if not path.is_file():
        return
    text = path.read_text(encoding="utf-8")
    if "docs" not in tomllib.loads(text).get("paths", {}):
        return
    path.write_text(_DOCS_KEY_RE.sub(rf'\1knowledge\2"{Config.knowledge}"', text, count=1), encoding="utf-8", newline="\n")
