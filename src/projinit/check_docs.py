"""Verify document links, the entry document, and that no document is orphaned.

@doc: knowledge/semantic/design/Checkers.md#3-문서-링크-검사기
"""

import argparse
import sys
from collections import deque
from pathlib import Path
from urllib.parse import unquote

from projinit.fragments import fragments_dir
from projinit.config import CLAUDE_ENTRY, ConfigError, Project, load_project, report_config_error
from projinit.doclib import (
    CODE_SUFFIXES,
    actual_case,
    display_path,
    Problem,
    extract_links,
    find_doc_files,
    find_reference_docs,
    heading_anchors,
    is_external,
    iter_prose_lines,
    problem_count,
    resolve_link,
    strip_inline_code,
    written_path,
)
from projinit.lang import t


def check_links(project: Project) -> list[Problem]:
    """Report links whose target file, directory or document anchor is missing.

    @doc: knowledge/semantic/design/Checkers.md#3-문서-링크-검사기
    """
    problems = []
    anchor_cache: dict[Path, set[str]] = {}
    case_cache: dict[Path, list[str]] = {}
    resolve_cache: dict[tuple[Path, str], Path] = {}
    exists_cache: dict[Path, bool] = {}
    root = project.root.resolve()
    private_dir = project.private_dir.resolve()
    material_dirs = (project.reference_dir.resolve(), project.legacy_dir.resolve(), private_dir)
    references = find_reference_docs(project)
    reference_set = set(references)
    for doc in find_doc_files(project) + references:
        doc_parent = doc.parent
        doc_resolved = doc.resolve()
        is_reference = doc in reference_set
        for link in extract_links(doc, doc.read_text(encoding="utf-8")):
            if is_external(link.target):
                continue
            path_part, _, raw_anchor = link.target.partition("#")
            if path_part:
                key = (doc_parent, path_part)
                path = resolve_cache.get(key)
                if path is None:
                    path = resolve_link(link)[0]
                    resolve_cache[key] = path
            else:
                path = doc_resolved
            anchor = unquote(raw_anchor) if raw_anchor else ""
            if path.is_relative_to(private_dir):
                problems.append(Problem(doc, link.line, t("로컬 자료로 링크할 수 없음: {target}. 경로는 인라인 코드로 적는다", target=link.target)))
                continue
            if is_reference and any(path.is_relative_to(folder) for folder in material_dirs):
                # Links between materials may come from outside the project.
                continue
            actual = actual_case(written_path(doc_parent, link.target), root, case_cache)
            if actual is not None:
                problems.append(Problem(doc, link.line, t("링크 대상의 대소문자가 다름: {target} (실제: {actual})", target=link.target, actual=actual)))
                continue
            if path.suffix in CODE_SUFFIXES and not any(path.is_relative_to(folder) for folder in material_dirs):
                continue
            exists = exists_cache.get(path)
            if exists is None:
                exists = path.exists()
                exists_cache[path] = exists
            if not exists:
                if link.optional:
                    continue
                problems.append(Problem(doc, link.line, t("링크 대상 없음: {target}", target=link.target)))
                continue
            if anchor and path.suffix == ".md":
                if path not in anchor_cache:
                    anchor_cache[path] = heading_anchors(path.read_text(encoding="utf-8"))
                if anchor not in anchor_cache[path]:
                    problems.append(Problem(doc, link.line, t("앵커 없음: {target}", target=link.target)))
    return problems


def check_entry(project: Project) -> list[Problem]:
    """Report a missing entry document or a missing link from it to the index.

    @doc: knowledge/semantic/design/Checkers.md#3-문서-링크-검사기
    """
    index = project.index_doc.resolve()
    problems = []
    for entry in project.entry_docs:
        if not entry.is_file():
            problems.append(Problem(entry, 1, t("진입 문서 없음")))
            continue
        links = extract_links(entry, entry.read_text(encoding="utf-8"))
        if not any(not is_external(link.target) and resolve_link(link)[0] == index for link in links):
            problems.append(Problem(entry, 1, t("진입 문서에 {index} 링크 없음", index=display_path(index, project.root))))
    return problems


def check_claude_import(project: Project) -> list[Problem]:
    """Report a missing CLAUDE.md, or one without the line that imports the entry document, when Claude is on.

    @doc: knowledge/semantic/design/Checkers.md#3-문서-링크-검사기
    """
    if "claude" not in project.config.agents:
        return []
    path = project.root / CLAUDE_ENTRY
    if path == project.entry_doc:
        return []
    if not path.is_file():
        return [Problem(path, 1, t("CLAUDE.md 없음"))]
    wanted = f"@{project.config.entry}"
    if any(line.strip() == wanted for _, line in iter_prose_lines(path.read_text(encoding="utf-8"))):
        return []
    return [Problem(path, 1, t("진입 문서를 가져오는 줄 없음: {wanted}", wanted=wanted))]


def check_entry_format(project: Project) -> list[Problem]:
    """Report lines of the entry document that go beyond a title, one purpose paragraph and link lists.

    @doc: knowledge/semantic/design/Checkers.md#3-문서-링크-검사기
    """
    problems = []
    for entry in project.entry_docs:
        if entry.is_file():
            problems.extend(_entry_format_problems(project, entry))
    return problems


def _entry_format_problems(project: Project, entry: Path) -> list[Problem]:
    text = entry.read_text(encoding="utf-8")
    lines = text.splitlines()
    prose = {number for number, _ in iter_prose_lines(text)}
    docs_dir = project.knowledge_dir.resolve()
    body_start = _purpose_end(lines)
    problems = []
    if not lines or not lines[0].startswith("# "):
        problems.append(Problem(entry, 1, t("진입 문서는 '# ' 제목으로 시작해야 함")))
    for number, line in enumerate(lines, start=1):
        if number not in prose:
            problems.append(Problem(entry, number, t("진입 문서에 코드 블록을 쓸 수 없음")))
        elif strip_inline_code(line) != line:
            problems.append(Problem(entry, number, t("진입 문서에 인라인 코드를 쓸 수 없음")))
        elif number > body_start and line.strip() and not _is_entry_item(entry, docs_dir, line):
            problems.append(Problem(entry, number, t("진입 문서에는 '## ' 제목과 하위 문서 링크 목록 줄만 쓸 수 있음")))
    return problems


def _purpose_end(lines: list[str]) -> int:
    """Return the line number of the last line of the purpose paragraph after the title."""
    number = 1
    while number < len(lines) and not lines[number].strip():
        number += 1
    while number < len(lines) and lines[number].strip():
        number += 1
    return number


def _is_entry_item(entry: Path, docs_dir: Path, line: str) -> bool:
    if line.startswith("## "):
        return True
    if not line.startswith("- "):
        return False
    for link in extract_links(entry, line):
        if is_external(link.target):
            continue
        path = resolve_link(link)[0]
        if path.suffix == ".md" and docs_dir in path.parents:
            return True
    return False


def find_orphans(project: Project) -> list[Problem]:
    """Report documents under the docs directory, and the README, unreachable from the index, leaving out record fragments.

    @doc: knowledge/semantic/design/Checkers.md#3-문서-링크-검사기
    @doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태
    """
    index = project.index_doc.resolve()
    if not index.is_file():
        return [Problem(index, 1, t("인덱스 문서 없음"))]
    reachable = {index}
    queue = deque([index])
    while queue:
        doc = queue.popleft()
        for link in extract_links(doc, doc.read_text(encoding="utf-8")):
            if is_external(link.target):
                continue
            path = resolve_link(link)[0]
            if path.suffix == ".md" and path.is_file() and path not in reachable:
                reachable.add(path)
                queue.append(path)
    entries = {entry.resolve() for entry in project.entry_docs}
    # Fragments are folded into the records and removed, so the index never links them.
    fragments = fragments_dir(project).resolve()
    return [
        Problem(doc, 1, t("고아 문서: {index}에서 도달할 수 없음", index=display_path(index, project.root)))
        for doc in find_doc_files(project)
        if doc.resolve() not in entries and doc.resolve() not in reachable and fragments not in doc.resolve().parents
    ]


def main(argv: list[str] | None = None) -> int:
    """Run every document check and print problems; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#3-문서-링크-검사기
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    root = parser.parse_args(argv).root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    problems = check_links(project) + check_entry(project) + check_claude_import(project) + check_entry_format(project) + find_orphans(project)
    for problem in problems:
        print(problem.format(root))
    if problems:
        print(problem_count("check_docs", len(problems)))
        return 1
    print(t("check_docs: 통과 (문서 {count}개)", count=len(find_doc_files(project))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
