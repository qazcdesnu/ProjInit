"""Rule item IDs: a rule document name and a section number, such as TaskRule#4.10.

@doc: knowledge/semantic/design/Learning.md#103-규칙-항목-id
"""

import re
from dataclasses import dataclass
from pathlib import Path

from projinit.config import Project
from projinit.doclib import iter_prose_lines, section_anchor
from projinit.lang import t

_RULE_ID_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*)#(\d+(?:\.\d+)*)$")
_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(\d+(?:\.\d+)*)\.?\s+(.+?)\s*$")
_RULE_DOC = "TaskRule.md"


@dataclass(frozen=True)
class RuleSection:
    """One numbered section of a rule document.

    @doc: knowledge/semantic/design/Learning.md#103-규칙-항목-id
    """

    id: str
    path: Path
    number: str
    title: str
    anchor: str
    leaf: bool


def numbered_headings(text: str) -> list[tuple[int, str, str]]:
    """Return (line, section number, title) of every numbered heading outside code blocks.

    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    """
    found = []
    for line, content in iter_prose_lines(text):
        match = _HEADING_RE.match(content)
        if match:
            found.append((line, match.group(1), match.group(2)))
    return found


def rule_sections(project: Project) -> dict[str, RuleSection]:
    """Return the numbered sections of every rule document by rule ID.

    @doc: knowledge/semantic/design/Learning.md#103-규칙-항목-id
    """
    folder = project.doc_path(_RULE_DOC).parent
    if not folder.is_dir():
        return {}
    found: list[tuple[str, Path, str, str, str]] = []
    for path in sorted(folder.glob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for line, number, title in numbered_headings(text):
            found.append((path.stem, path, number, title, section_anchor(text, line)))
    numbers = {(doc, number) for doc, _, number, _, _ in found}
    sections: dict[str, RuleSection] = {}
    for doc, path, number, title, anchor in found:
        leaf = not any(other_doc == doc and other.startswith(f"{number}.") for other_doc, other in numbers)
        sections.setdefault(f"{doc}#{number}", RuleSection(f"{doc}#{number}", path, number, title, anchor, leaf))
    return sections


def rule_id_format(value: str) -> bool:
    """Say whether a value has the shape of a rule ID.

    @doc: knowledge/semantic/design/Learning.md#103-규칙-항목-id
    """
    return _RULE_ID_RE.match(value.strip()) is not None


def rule_problem(value: str, sections: dict[str, RuleSection]) -> str | None:
    """Say what is wrong with a rule ID, or None when it names an existing section.

    @doc: knowledge/semantic/design/Learning.md#103-규칙-항목-id
    """
    match = _RULE_ID_RE.match(value.strip())
    if not match:
        return t("규칙 형식 오류: '<규칙 문서 이름>#<절 번호>'여야 함 (예: TaskRule#4.10): {value}", value=value)
    if not any(section.path.stem == match.group(1) for section in sections.values()):
        return t("없는 규칙 문서: {doc}", doc=match.group(1))
    if value.strip() not in sections:
        return t("없는 규칙 절: {detail}", detail=value.strip())
    return None
