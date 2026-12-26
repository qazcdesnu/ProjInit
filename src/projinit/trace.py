"""Pointer pairs between document sections and code symbols, and the pairs whose one side changed.

@doc: knowledge/semantic/design/Trace.md#2-포인터-쌍과-절
"""

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from projinit.check_pointers import collect_code_pointers
from projinit.code_index import ModuleIndex, SymbolRef, index_module
from projinit.config import Project
from projinit.doclib import _heading_lines, display_path, find_code_files
from projinit.lang import t

# @doc: knowledge/semantic/design/Trace.md#8-구현
DOC_TO_CODE = "doc-to-code"
# @doc: knowledge/semantic/design/Trace.md#8-구현
CODE_TO_DOC = "code-to-doc"
# @doc: knowledge/semantic/design/Trace.md#8-구현
BOTH = "both"
_MARK_RE = re.compile(r"@(?:doc|stub):")


@dataclass(frozen=True)
class PointerPair:
    """One link between a document section and a code symbol.

    @doc: knowledge/semantic/design/Trace.md#2-포인터-쌍과-절
    """

    doc: Path
    anchor: str
    symbol: SymbolRef
    direction: str

    @property
    def direction_label(self) -> str:
        """The direction as the output shows it, in the current language."""
        return {DOC_TO_CODE: t("문서→코드"), CODE_TO_DOC: t("코드→문서"), BOTH: t("양쪽")}[self.direction]

    def describe(self, root: Path) -> str:
        section = display_path(self.doc, root) + (f"#{self.anchor}" if self.anchor else "")
        code = display_path(self.symbol.file, root) + (f"#{self.symbol.qualname}" if self.symbol.qualname else "")
        return f"{section} ↔ {code}"


@dataclass(frozen=True)
class Suspect:
    """A pointer pair whose document section or code symbol changed while the other did not.

    @doc: knowledge/semantic/design/Trace.md#3-의심-포인터-m16-t2
    """

    pair: PointerPair
    changed: str

    def describe(self, root: Path) -> str:
        if self.changed == "code":
            return t("{pair}: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다", pair=self.pair.describe(root))
        return t("{pair}: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다", pair=self.pair.describe(root))


def section_of_line(text: str, line: int) -> str:
    """Return the anchor of the section a document line belongs to ('' before the first heading).

    @doc: knowledge/semantic/design/Trace.md#2-포인터-쌍과-절
    """
    anchor = ""
    for number, slug in _heading_lines(text):
        if number > line:
            break
        anchor = slug
    return anchor


def section_text(text: str, anchor: str) -> str | None:
    """Return a section from its heading to the next heading of the same or a higher level, or None.

    @doc: knowledge/semantic/design/Trace.md#2-포인터-쌍과-절
    """
    lines = text.splitlines()
    headings = _heading_lines(text)
    if not anchor:
        end = headings[0][0] - 1 if headings else len(lines)
        return "\n".join(lines[:end])
    for index, (number, slug) in enumerate(headings):
        if slug != anchor:
            continue
        level = len(lines[number - 1]) - len(lines[number - 1].lstrip("#"))
        end = len(lines)
        for later, _ in headings[index + 1 :]:
            later_level = len(lines[later - 1]) - len(lines[later - 1].lstrip("#"))
            if later_level <= level:
                end = later - 1
                break
        return "\n".join(lines[number - 1 : end])
    return None


def symbol_text(source: str, module: ModuleIndex, qualname: str) -> str | None:
    """Return the lines of a symbol's definition (the whole file for the module), or None.

    @doc: knowledge/semantic/design/Trace.md#2-포인터-쌍과-절
    """
    if not qualname:
        return source
    definitions = module.symbols.get(qualname)
    if not definitions:
        return None
    lines = source.splitlines()
    return "\n".join(
        "\n".join(lines[definition.line - 1 : max(definition.end, definition.line)]) for definition in definitions
    )


def pointer_lines(section: str, symbol: SymbolRef) -> str:
    """Return the lines of a section that link the symbol, or the whole section when none does.

    @doc: knowledge/semantic/design/Trace.md#3-의심-포인터-m16-t2
    """
    needle = f"{symbol.file.name}#{symbol.qualname})"
    lines = [line for line in section.splitlines() if needle in line]
    return "\n".join(lines) if lines else section


def normalize(text: str) -> str:
    """Return a text without whitespace and pointer or stub marks, for comparing two versions.

    @doc: knowledge/semantic/design/Trace.md#3-의심-포인터-m16-t2
    """
    kept = [line for line in text.splitlines() if not _MARK_RE.search(line)]
    return re.sub(r"\s+", "", "\n".join(kept))


def pointer_pairs(project: Project, modules: dict[Path, ModuleIndex] | None = None) -> list[PointerPair]:
    """Return every pointer pair of the project, merging the two directions.

    @doc: knowledge/semantic/design/Trace.md#2-포인터-쌍과-절
    """
    if modules is None:
        modules = {path.resolve(): index_module(path.resolve(), project.root) for path in find_code_files(project)}
    found: dict[tuple[Path, str, SymbolRef], set[str]] = {}
    code_pointers, _ = collect_code_pointers(project, modules)
    texts: dict[Path, str] = {}
    for pointer in code_pointers:
        if pointer.doc not in texts:
            texts[pointer.doc] = pointer.doc.read_text(encoding="utf-8")
        key = (pointer.doc, section_of_line(texts[pointer.doc], pointer.line), pointer.symbol)
        found.setdefault(key, set()).add(DOC_TO_CODE)
    for module in modules.values():
        for pointer in module.doc_pointers:
            key = (pointer.doc.resolve(), pointer.anchor, pointer.symbol)
            found.setdefault(key, set()).add(CODE_TO_DOC)
    pairs = []
    for (doc, anchor, symbol), directions in found.items():
        direction = BOTH if len(directions) == 2 else next(iter(directions))
        pairs.append(PointerPair(doc, anchor, symbol, direction))
    return sorted(pairs, key=lambda pair: (str(pair.doc), pair.anchor, str(pair.symbol.file), pair.symbol.qualname))


def _show(root: Path, ref: str, path: Path) -> str | None:
    try:
        relative = path.resolve().relative_to(root).as_posix()
    except ValueError:
        return None
    shown = subprocess.run(["git", "-C", str(root), "show", f"{ref}:{relative}"], capture_output=True)
    if shown.returncode != 0:
        return None
    return shown.stdout.decode("utf-8", errors="replace")


def suspects(project: Project, base: str, pairs: list[PointerPair] | None = None) -> list[Suspect]:
    """Return the pairs whose section or symbol differs from the base commit while the other side does not.

    @doc: knowledge/semantic/design/Trace.md#3-의심-포인터-m16-t2
    """
    root = project.root
    modules: dict[Path, ModuleIndex] = {}
    if pairs is None:
        modules = {path.resolve(): index_module(path.resolve(), root) for path in find_code_files(project)}
        pairs = pointer_pairs(project, modules)
    now_docs: dict[Path, str | None] = {}
    old_docs: dict[Path, str | None] = {}
    now_code: dict[Path, tuple[str, ModuleIndex] | None] = {}
    old_code: dict[Path, tuple[str, ModuleIndex] | None] = {}

    def doc_now(path: Path) -> str | None:
        if path not in now_docs:
            now_docs[path] = path.read_text(encoding="utf-8") if path.is_file() else None
        return now_docs[path]

    def doc_old(path: Path) -> str | None:
        if path not in old_docs:
            old_docs[path] = _show(root, base, path)
        return old_docs[path]

    def code_now(path: Path) -> tuple[str, ModuleIndex] | None:
        if path not in now_code:
            now_code[path] = (path.read_text(encoding="utf-8"), modules.get(path) or index_module(path, root)) if path.is_file() else None
        return now_code[path]

    def code_old(path: Path) -> tuple[str, ModuleIndex] | None:
        if path not in old_code:
            source = _show(root, base, path)
            old_code[path] = None if source is None else (source, index_module(path, root, source.encode("utf-8")))
        return old_code[path]

    found = []
    for pair in pairs:
        if not pair.symbol.qualname:
            continue  # a module pointer changes with any edit in the file, so it would only add noise
        new_section, old_section = doc_now(pair.doc), doc_old(pair.doc)
        new_module, old_module = code_now(pair.symbol.file), code_old(pair.symbol.file)
        if new_section is None or old_section is None or new_module is None or old_module is None:
            continue
        section_new = section_text(new_section, pair.anchor)
        section_old = section_text(old_section, pair.anchor)
        body_new = symbol_text(new_module[0], new_module[1], pair.symbol.qualname)
        body_old = symbol_text(old_module[0], old_module[1], pair.symbol.qualname)
        if None in (section_new, section_old, body_new, body_old):
            continue  # a new pair: the existence and confirmation checks handle it
        doc_changed = normalize(pointer_lines(section_new, pair.symbol)) != normalize(pointer_lines(section_old, pair.symbol))
        code_changed = normalize(body_new) != normalize(body_old)
        if code_changed and not doc_changed:
            found.append(Suspect(pair, "code"))
        elif doc_changed and not code_changed and pair.direction != CODE_TO_DOC:
            # A @doc-only pair is a back-pointer to a whole section; a change elsewhere in it says little.
            found.append(Suspect(pair, "doc"))
    return found


def pair_json(pair: PointerPair, root: Path) -> dict[str, str]:
    """Return a pointer pair as the JSON object that `projinit trace --json` prints.

    @doc: knowledge/semantic/design/Trace.md#5-포인터-질의-m16-t4
    """
    return {
        "doc": display_path(pair.doc, root),
        "anchor": pair.anchor,
        "file": display_path(pair.symbol.file, root),
        "symbol": pair.symbol.qualname,
        "direction": pair.direction_label,
    }


def query(project: Project, target: str, pairs: list[PointerPair]) -> list[PointerPair]:
    """Return the pairs of a symbol (and the symbols inside it), a code file, a document section or a document.

    @doc: knowledge/semantic/design/Trace.md#5-포인터-질의-m16-t4
    """
    path_text, _, anchor = target.partition("#")
    path = (project.root / path_text).resolve()
    if path.suffix == ".md":
        return [pair for pair in pairs if pair.doc == path and (not anchor or pair.anchor == anchor)]
    return [
        pair
        for pair in pairs
        if pair.symbol.file == path
        and (not anchor or pair.symbol.qualname == anchor or pair.symbol.qualname.startswith(anchor + "."))
    ]


def main(argv: list[str] | None = None) -> int:
    """Answer which documents and symbols a pointer links, list suspect pointers, or export every pair.

    @doc: knowledge/semantic/design/Trace.md#5-포인터-질의-m16-t4
    """
    import argparse
    import json
    import os
    import sys

    from projinit.check_tasks import BASE_ENV, frozen_ref
    from projinit.config import ConfigError, load_project, report_config_error

    parser = argparse.ArgumentParser(prog="projinit trace", description=t("문서 절과 심볼 사이의 포인터를 묻는다"))
    parser.add_argument("target", nargs="?", help=t("파일#심볼, 파일, 문서#앵커, 문서"))
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--json", action="store_true", help=t("기계가 읽는 JSON으로 출력"))
    parser.add_argument("--all", action="store_true", help=t("모든 포인터 쌍"))
    parser.add_argument("--suspects", action="store_true", help=t("한쪽만 바뀐 포인터"))
    parser.add_argument("--base", help=t("--suspects의 비교 기준 ref(기본 HEAD)"))
    args = parser.parse_args(argv)
    if sum(bool(value) for value in (args.target, args.all, args.suspects)) != 1:
        parser.print_usage(sys.stderr)
        print(t("projinit trace: 대상 하나, --all, --suspects 가운데 하나만 준다"), file=sys.stderr)
        return 2
    try:
        project = load_project(args.root.resolve())
    except ConfigError as error:
        return report_config_error(error)
    root = project.root
    pairs = pointer_pairs(project)
    if args.suspects:
        if args.base:
            os.environ[BASE_ENV] = args.base
        found = suspects(project, frozen_ref(project), pairs)
        if args.json:
            print(json.dumps({"ok": True, "result": [{**pair_json(item.pair, root), "changed": item.changed} for item in found]}, ensure_ascii=False))
        else:
            for item in found:
                print(item.describe(root))
            print(t("trace: 의심 포인터 {count}개", count=len(found)))
        return 0
    selected = pairs if args.all else query(project, args.target, pairs)
    if args.json:
        print(json.dumps({"ok": bool(selected), "result": [pair_json(pair, root) for pair in selected]}, ensure_ascii=False))
    else:
        for pair in selected:
            print(f"{pair.describe(root)} ({pair.direction_label})")
        if not selected:
            print(t("trace: {target}에 이어진 포인터가 없다", target=args.target))
    return 0 if selected else 1
