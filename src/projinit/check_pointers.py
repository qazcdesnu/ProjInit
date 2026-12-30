"""Verify the bidirectional pointers between documents and code symbols.

@doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기
"""

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from projinit.code_index import ModuleIndex, SymbolRef, index_module
from projinit.config import ConfigError, Project, load_project, report_config_error
from projinit.doclib import (
    CODE_SUFFIXES,
    actual_case,
    Problem,
    display_path,
    extract_links,
    find_code_files,
    find_doc_files,
    heading_anchors,
    is_external,
    problem_count,
    resolve_link,
    section_anchor,
)
from projinit.check_tasks import ONGOING_DOC, WorkItem, read_work_items
from projinit.lang import t, words
from projinit.languages import DEFINITION

_LINE_ANCHOR_RE = re.compile(r"L\d+(-L?\d+)?")


@dataclass(frozen=True)
class CodePointer:
    """A pointer from a document line to a code symbol.

    @doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기
    """

    doc: Path
    line: int
    symbol: SymbolRef


def _describe(symbol: SymbolRef, root: Path) -> str:
    shown = display_path(symbol.file, root)
    return f"{shown}#{symbol.qualname}" if symbol.qualname else shown


def collect_code_pointers(
    project: Project, modules: dict[Path, ModuleIndex]
) -> tuple[list[CodePointer], list[Problem]]:
    """Gather pointers from documents to code and report those that do not resolve.

    Code files referenced from documents but outside the code roots are indexed into
    ``modules`` on demand.

    @doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기
    """
    pointers = []
    problems = []
    root = project.root
    for doc in find_doc_files(project):
        doc = doc.resolve()
        for link in extract_links(doc, doc.read_text(encoding="utf-8")):
            if is_external(link.target):
                continue
            path, anchor = resolve_link(link)
            if path.suffix not in CODE_SUFFIXES or project.in_materials(path):
                continue
            if not path.is_file():
                problems.append(Problem(doc, link.line, t("코드 포인터 대상 파일 없음: {target}", target=link.target)))
                continue
            if _LINE_ANCHOR_RE.fullmatch(anchor):
                problems.append(Problem(doc, link.line, t("줄 번호 포인터는 금지됨: {target}", target=link.target)))
                continue
            if path not in modules:
                modules[path] = index_module(path, root)
            if anchor not in modules[path].symbols:
                problems.append(Problem(doc, link.line, t("구문 트리에 심볼 없음: {target}", target=link.target)))
                continue
            pointers.append(CodePointer(doc, link.line, SymbolRef(path, anchor)))
    return pointers, problems


def check_doc_pointers(root: Path, modules: dict[Path, ModuleIndex]) -> list[Problem]:
    """Report pointers from code whose target document or heading anchor is missing.

    @doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기
    """
    problems = []
    anchor_cache: dict[Path, set[str]] = {}
    case_cache: dict[Path, list[str]] = {}
    for module in modules.values():
        for pointer in module.doc_pointers:
            target = display_path(pointer.doc, root)
            if pointer.doc.suffix != ".md" or not pointer.doc.is_file():
                problems.append(Problem(module.path, pointer.line, t("근거 문서 없음: {target}", target=target)))
                continue
            actual = actual_case(pointer.written, root, case_cache)
            if actual is not None:
                problems.append(Problem(module.path, pointer.line, t("근거 문서의 대소문자가 다름: {written} (실제: {actual})", written=display_path(pointer.written, root), actual=actual)))
                continue
            if not pointer.anchor:
                continue
            if pointer.doc not in anchor_cache:
                anchor_cache[pointer.doc] = heading_anchors(pointer.doc.read_text(encoding="utf-8"))
            if pointer.anchor not in anchor_cache[pointer.doc]:
                problems.append(
                    Problem(module.path, pointer.line, t("앵커 없음: {target}#{anchor}", target=target, anchor=pointer.anchor))
                )
    return problems


def check_coverage(
    project: Project, modules: dict[Path, ModuleIndex], code_files: list[Path] | None = None
) -> list[Problem]:
    """Report modules and public top-level symbols in the code roots lacking a document pointer.

    @doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기
    """
    problems = []
    for path in find_code_files(project) if code_files is None else code_files:
        module = modules[path.resolve()]
        if not module.has_code:
            continue
        owners = {pointer.symbol.qualname for pointer in module.doc_pointers}
        if "" not in owners:
            problems.append(Problem(module.path, 1, t("파일에 @doc 포인터 없음")))
        for qualname, definitions in module.symbols.items():
            if qualname in owners:
                continue
            for definition in definitions:
                if definition.kind == DEFINITION and definition.top_level and definition.public:
                    problems.append(
                        Problem(module.path, definition.line, t("공개 심볼 {qualname}에 @doc 포인터 없음", qualname=qualname))
                    )
                    break
    return problems


def check_reciprocity(
    root: Path, code_pointers: list[CodePointer], modules: dict[Path, ModuleIndex]
) -> list[Problem]:
    """Report pointers in either direction that have no pointer back between related symbols.

    A document pointer is the reference: its missing back pointer is reported at the code
    symbol with the exact @doc line to add, computed from the document.

    @doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기
    """
    doc_pointers = [pointer for module in modules.values() for pointer in module.doc_pointers]
    docs_by_pair: dict[tuple[Path, Path], list] = {}
    for pointer in doc_pointers:
        docs_by_pair.setdefault((pointer.doc, pointer.symbol.file), []).append(pointer)
    codes_by_pair: dict[tuple[Path, Path], list[CodePointer]] = {}
    for pointer in code_pointers:
        codes_by_pair.setdefault((pointer.doc, pointer.symbol.file), []).append(pointer)
    problems = []
    doc_texts: dict[Path, str] = {}
    for code_pointer in code_pointers:
        # A symbol named by a document must know that document itself; the file header does not count.
        candidates = docs_by_pair.get((code_pointer.doc, code_pointer.symbol.file), ())
        if any(
            pointer.symbol.is_related(code_pointer.symbol)
            and (pointer.symbol.qualname or not code_pointer.symbol.qualname)
            for pointer in candidates
        ):
            continue
        if code_pointer.doc not in doc_texts:
            doc_texts[code_pointer.doc] = code_pointer.doc.read_text(encoding="utf-8")
        anchor = section_anchor(doc_texts[code_pointer.doc], code_pointer.line)
        doc = display_path(code_pointer.doc, root)
        symbol = code_pointer.symbol
        definitions = modules[symbol.file].symbols.get(symbol.qualname) or []
        where = symbol.qualname or t("파일 머리")
        problems.append(
            Problem(
                symbol.file,
                definitions[0].line if definitions else 1,
                t("역방향 포인터 없음: {doc}:{line}이 {pair}을 가리킴. {where}에 @doc: {doc}{anchor}를 단다", doc=doc, line=code_pointer.line, pair=_describe(symbol, root), where=where, anchor=f"#{anchor}" if anchor else ""),
            )
        )
    for doc_pointer in doc_pointers:
        if not doc_pointer.doc.is_file():
            continue
        candidates = codes_by_pair.get((doc_pointer.doc, doc_pointer.symbol.file), ())
        if not any(pointer.symbol.is_related(doc_pointer.symbol) for pointer in candidates):
            problems.append(
                Problem(
                    doc_pointer.symbol.file,
                    doc_pointer.line,
                    t("받아 주는 문서 포인터 없음: {doc}가 {pair} 또는 관련 심볼을 가리키지 않음. 문서가 이 심볼을 뜻하는지 문서에서 판단한다", doc=display_path(doc_pointer.doc, root), pair=_describe(doc_pointer.symbol, root)),
                )
            )
    return problems


def _git_show(root: Path, relative: str) -> str | None:
    shown = subprocess.run(
        ["git", "-C", str(root), "show", f"HEAD:{relative}"], capture_output=True, encoding="utf-8"
    )
    return shown.stdout if shown.returncode == 0 else None


def _head_code_links(root: Path, doc: Path) -> set[tuple[Path, str]]:
    text = _git_show(root, display_path(doc, root))
    if text is None:
        return set()
    pairs = set()
    for link in extract_links(doc, text):
        if is_external(link.target):
            continue
        path, anchor = resolve_link(link)
        if path.suffix in CODE_SUFFIXES:
            pairs.add((path, anchor))
    return pairs


def _confirmed(lines: list[str], expected: str) -> bool:
    start = words().pointer_check + expected
    for line in lines:
        line = line.strip()
        if line.startswith(start) and line[len(start) :].strip():
            return True
    return False


def _changed_files(root: Path) -> set[Path] | None:
    """Return resolved paths that differ from HEAD (modified, staged, or untracked), or None on git error."""
    diff = subprocess.run(
        ["git", "-C", str(root), "-c", "core.quotePath=false", "diff", "--name-only", "-z", "HEAD"],
        capture_output=True,
        encoding="utf-8",
    )
    untracked = subprocess.run(
        ["git", "-C", str(root), "-c", "core.quotePath=false", "ls-files", "--others", "--exclude-standard", "-z"],
        capture_output=True,
        encoding="utf-8",
    )
    if diff.returncode != 0 or untracked.returncode != 0:
        return None
    names = [name for output in (diff.stdout, untracked.stdout) for name in output.split("\0") if name]
    return {(root / name).resolve() for name in names}


def check_confirmations(
    project: Project, code_pointers: list[CodePointer], modules: dict[Path, ModuleIndex]
) -> list[Problem]:
    """Report new document pointers that followed an older code pointer without a recorded confirmation.

    @doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기
    """
    root = project.root
    if subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "-q", "HEAD"], capture_output=True).returncode != 0:
        return []
    changed = _changed_files(root)
    ongoing = project.doc_path(ONGOING_DOC)
    lines = ongoing.read_text(encoding="utf-8").splitlines() if ongoing.is_file() else []
    head_links: dict[Path, set[tuple[Path, str]]] = {}
    head_modules: dict[Path, ModuleIndex | None] = {}
    problems = []
    for pointer in code_pointers:
        if changed is not None and pointer.doc not in changed:
            continue
        symbol = pointer.symbol
        if pointer.doc not in head_links:
            head_links[pointer.doc] = _head_code_links(root, pointer.doc)
        if (symbol.file, symbol.qualname) in head_links[pointer.doc]:
            continue
        if symbol.file not in head_modules:
            text = _git_show(root, display_path(symbol.file, root))
            head = None if text is None else index_module(symbol.file, root, text.encode("utf-8"))
            head_modules[symbol.file] = head if head is not None and not head.problems else None
        head = head_modules[symbol.file]
        if head is None or (symbol.qualname and symbol.qualname not in head.symbols):
            continue
        if not any(
            old.doc == pointer.doc
            and old.symbol.is_related(symbol)
            and (old.symbol.qualname or not symbol.qualname)
            for old in head.doc_pointers
        ):
            continue
        doc = display_path(pointer.doc, root)
        expected = f"{doc} → {_describe(symbol, root)}:"
        if not _confirmed(lines, expected):
            problems.append(
                Problem(
                    pointer.doc,
                    pointer.line,
                    t("포인터 확인 필요: {pair}의 @doc이 이 문서 포인터보다 먼저 있었음. 문서를 다시 읽고 진행 중 기록에 `{pointer_check}{expected} <이유>`를 남긴다", pair=_describe(symbol, root), pointer_check=words().pointer_check, expected=expected),
                )
            )
    return problems


def check_stubs(project: Project, modules: dict[Path, ModuleIndex]) -> list[Problem]:
    """Report mock-up markers whose task is unknown or not in progress, a record fragment counting as its status.

    @doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기
    @doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태
    """
    items: dict[str, WorkItem] = {item.id: item for item in read_work_items(project)}
    problems = []
    for module in modules.values():
        for line, task_id in module.stubs:
            item = items.get(task_id)
            if item is None:
                problems.append(Problem(module.path, line, t("목업의 작업 {task_id}가 로드맵·이슈에 없음", task_id=task_id)))
                continue
            status = items[item.link].status if item.link in items else item.status
            if status != "~":
                problems.append(Problem(module.path, line, t("작업 {task_id}가 진행 중([~])이 아닌데 목업이 남아 있음", task_id=task_id)))
    return problems


def main(argv: list[str] | None = None) -> int:
    """Run every pointer check and print problems; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#4-포인터-검사기
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    root = parser.parse_args(argv).root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    code_files = find_code_files(project)
    modules = {path.resolve(): index_module(path.resolve(), root) for path in code_files}
    code_pointers, pointer_problems = collect_code_pointers(project, modules)
    problems = (
        [problem for module in modules.values() for problem in module.problems]
        + pointer_problems
        + check_stubs(project, modules)
    )
    if pointer_problems:
        for problem in problems:
            print(problem.format(root))
        if len(pointer_problems) == 1:
            print(t("check_pointers: 문서→코드 포인터 문제 1건을 먼저 고친다. 코드 쪽 검사는 그 뒤에 한다"))
        else:
            print(t("check_pointers: 문서→코드 포인터 문제 {count}건을 먼저 고친다. 코드 쪽 검사는 그 뒤에 한다", count=len(pointer_problems)))
        return 1
    problems += (
        check_doc_pointers(root, modules)
        + check_coverage(project, modules, code_files)
        + check_reciprocity(root, code_pointers, modules)
        + check_confirmations(project, code_pointers, modules)
    )
    for problem in problems:
        print(problem.format(root))
    if problems:
        print(problem_count("check_pointers", len(problems)))
        return 1
    doc_pointer_count = sum(len(module.doc_pointers) for module in modules.values())
    stub_count = sum(len(module.stubs) for module in modules.values())
    print(
        t("check_pointers: 통과 (문서→코드 {doc_to_code}개, 코드→문서 {code_to_doc}개, 목업 {stubs}개)", doc_to_code=len(code_pointers), code_to_doc=doc_pointer_count, stubs=stub_count)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
