"""The facts list: facts, decisions and preferences that hold now, kept as S<n> items.

@doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
"""

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from projinit.config import Project
from projinit.doclib import Problem, iter_prose_lines, strip_inline_code
from projinit.lang import t, words

# @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
FACTS_DOC = "Facts.md"

_FACT_RE = re.compile(r"^- S(\d+) ([^:]+): \S")
_DETAIL_RE = re.compile(r"^\s+- ([^:]+):\s*(.*)$")
_REF_RE = re.compile(r"(?<![0-9A-Za-z-])(M\d+-T\d+|[IHERS]\d+)(?![0-9A-Za-z-])")
_LINK_TARGET_RE = re.compile(r"(?<!!)(\[[^\]]*\])\([^)\s]+(?:\s+\"[^\"]*\")?\)")


def _replaced_re() -> re.Pattern[str]:
    return re.compile(rf"^{re.escape(words().replaced)}, (S\d+)$")


@dataclass
class Fact:
    """One item of the facts list.

    @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
    """

    number: int
    kind: str
    path: Path
    line: int
    fields: dict[str, str] = field(default_factory=dict)
    lines: list[str] = field(default_factory=list)

    @property
    def id(self) -> str:
        return f"S{self.number}"


def parse_facts(path: Path, text: str | None = None) -> tuple[list[Fact], list[Problem]]:
    """Read the items of the facts list and report malformed lines and numbering.

    @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
    """
    facts: list[Fact] = []
    problems = []
    source = path.read_text(encoding="utf-8") if text is None else text
    for number, line in iter_prose_lines(source):
        line = line.rstrip()
        if line.startswith("- "):
            match = _FACT_RE.match(line)
            if not match:
                problems.append(Problem(path, number, t("사실·결정 항목 줄 형식 오류: '- S<n> <종류>: <내용>'이어야 함")))
                continue
            fact = Fact(int(match.group(1)), match.group(2).strip(), path, number, lines=[line])
            if fact.number != len(facts) + 1:
                problems.append(Problem(path, number, t("사실·결정 항목 번호 차례 오류: S{count}이어야 함", count=len(facts) + 1)))
            facts.append(fact)
            continue
        detail = _DETAIL_RE.match(line)
        if detail and facts:
            facts[-1].fields[detail.group(1).strip()] = detail.group(2).strip()
            facts[-1].lines.append(line)
    return facts, problems


def check_facts(facts: list[Fact], known: set[str]) -> list[Problem]:
    """Report bad kinds, fields, grounds and replacements of the items.

    @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
    """
    numbers = {fact.number for fact in facts}
    problems = []
    table = words()
    replaced_re = _replaced_re()
    for fact in facts:

        def report(message: str, fact: Fact = fact) -> None:
            problems.append(Problem(fact.path, fact.line, f"{fact.id}: {message}"))

        if fact.kind not in table.fact_kinds:
            report(t("모르는 종류: {kind} ({fact_kinds} 중 하나)", kind=fact.kind, fact_kinds=", ".join(table.fact_kinds)))
        for name in (table.field_registered, table.field_basis, table.field_state):
            if not fact.fields.get(name):
                report(t("'{name}' 필드 없음", name=name))
        registered = fact.fields.get(table.field_registered)
        if registered:
            try:
                date.fromisoformat(registered)
            except ValueError:
                report(t("날짜 형식 오류: {registered}", registered=registered))
        ground = fact.fields.get(table.field_basis)
        if ground:
            ids = _REF_RE.findall(strip_inline_code(ground))
            unknown = [ref for ref in ids if ref not in known]
            if unknown:
                report(t("{field}에 없는 ID: {unknown}", field=table.field_basis, unknown=", ".join(unknown)))
            elif not ids:
                report(t("{field}에 작업·사건·검토 항목 ID가 없음", field=table.field_basis))
            if fact.kind == table.kind_preference and not any(ref.startswith("E") for ref in ids):
                report(t("{kind}의 {field}에 사건 ID(E<n>)가 없음", kind=table.kind_preference, field=table.field_basis))
        state = fact.fields.get(table.field_state)
        if state and state != table.valid:
            replaced = replaced_re.match(state)
            if not replaced:
                report(t("{field} 형식 오류: '{valid}'나 '{replaced}, S<m>'이어야 함", field=table.field_state, valid=table.valid, replaced=table.replaced))
            elif int(replaced.group(1)[1:]) not in numbers or int(replaced.group(1)[1:]) <= fact.number:
                report(t("대체한 항목 {id}이(가) 없거나 이 항목보다 앞임", id=replaced.group(1)))
    return problems


def check_fact_preservation(facts: list[Fact], path: Path, head_text: str) -> list[Problem]:
    """Report items of the last commit that are gone, changed, or changed state the wrong way.

    @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
    """
    current = {fact.id: fact for fact in facts}
    problems = []
    table = words()
    replaced_re = _replaced_re()
    for old in parse_facts(path, head_text)[0]:
        now = current.get(old.id)
        if now is None:
            problems.append(Problem(path, 1, t("{id}: 마지막 커밋에 있던 항목이 사라짐", id=old.id)))
            continue
        kept = {_without_link_targets(line) for line in now.lines if not _is_state(line)}
        missing = [line for line in old.lines if not _is_state(line) and _without_link_targets(line) not in kept]
        if missing:
            problems.append(Problem(path, now.line, t("{id}: {field}가 아닌 줄이 바뀌거나 지워짐 {count}개, 예: {detail}", id=old.id, field=table.field_state, count=len(missing), detail=missing[0].strip())))
        before, after = old.fields.get(table.field_state), now.fields.get(table.field_state)
        if before != after and not (before == table.valid and after and replaced_re.match(after)):
            problems.append(Problem(path, now.line, t("{id}: {field}는 '{valid}'에서 '{replaced}, S<m>'으로만 바뀔 수 있음({before} → {after})", id=old.id, field=table.field_state, valid=table.valid, replaced=table.replaced, before=before, after=after)))
    return problems


def _is_state(line: str) -> bool:
    detail = _DETAIL_RE.match(line)
    return bool(detail) and detail.group(1).strip() == words().field_state


def _without_link_targets(line: str) -> str:
    return _LINK_TARGET_RE.sub(r"\1", line)


# Korean particles attach to an ID ("S2대로"), so only ASCII word characters end it.
_CITE_RE = re.compile(r"(?<![A-Za-z0-9_`])S(\d+)(?![A-Za-z0-9_`])")


def check_fact_citations(project: Project, facts: list[Fact]) -> list[Problem]:
    """Report design and rule documents that cite a fact that has been replaced.

    @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
    @doc: knowledge/semantic/design/Trace.md#61-semantic-lint
    """
    replaced = {}
    for fact in facts:
        status = fact.fields.get(words().field_state, "")
        if status.startswith(words().replaced):
            replaced[fact.number] = status.partition(",")[2].strip()
    if not replaced:
        return []
    own = project.doc_path(FACTS_DOC).resolve()
    problems = []
    for kind in ("semantic", "procedural"):
        folder = project.knowledge_dir / kind
        for path in sorted(folder.rglob("*.md")) if folder.is_dir() else []:
            if path.resolve() == own:
                continue
            for number, line in iter_prose_lines(path.read_text(encoding="utf-8")):
                for match in _CITE_RE.finditer(strip_inline_code(line)):
                    by = replaced.get(int(match.group(1)))
                    if by is not None:
                        problems.append(Problem(path, number, t("대체된 결정 S{number}을 인용함(대체: {by}). 대체한 항목을 인용하거나, 옛 결정을 일부러 말하면 인라인 코드로 감싼다", number=match.group(1), by=by)))
    return problems

