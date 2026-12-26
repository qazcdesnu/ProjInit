"""Search the knowledge folder with an in-memory full text index, no models and no stored index.

@doc: knowledge/semantic/design/Checkers.md#18-기억-검색
"""

import argparse
import re
import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path

from projinit.config import ConfigError, Project, load_project, report_config_error
from projinit.events import EVENTS_GLOB, parse_events
from projinit.facts import FACTS_DOC, parse_facts
from projinit.lang import t, words

KINDS = ("semantic", "episodic")

_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_RECORD_DOC_RE = re.compile(r"(?:Ongoing|Done|Done-M\d+)\.md")
_WORD_RE = re.compile(r"[\w-]+")
_RECORD_ID_RE = re.compile(r"^(M\d+-T\d+|[IH]\d+) ")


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
    """
    units: list[SearchUnit] = []
    facts_path = project.doc_path(FACTS_DOC)
    for kind in KINDS:
        folder = project.knowledge_dir / kind
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*.md")):
            if path == facts_path:
                units += _fact_units(path)
            elif path.parent == folder and path.match(EVENTS_GLOB):
                units += _event_units(path)
            elif kind == "episodic" and path.parent == folder and _RECORD_DOC_RE.fullmatch(path.name):
                units += _record_units(path)
            else:
                units += [
                    SearchUnit(kind, title, path, line, "", text) for title, line, text in _sections(path, "## ")
                ]
    return units


def _fact_units(path: Path) -> list[SearchUnit]:
    return [
        SearchUnit(
            "semantic",
            fact.id,
            path,
            fact.line,
            fact.fields.get(words().field_registered, ""),
            "\n".join(fact.lines),
            fact.fields.get(words().field_state, "").startswith(words().replaced),
        )
        for fact in parse_facts(path)[0]
    ]


def _event_units(path: Path) -> list[SearchUnit]:
    return [
        SearchUnit("episodic", event.id, path, event.line, event.fields.get(words().field_date, ""), "\n".join(event.lines))
        for event in parse_events(path)[0]
    ]


def _record_units(path: Path) -> list[SearchUnit]:
    """Split each record (## <ID> <title>) into its head and its ### sections."""
    units = []
    started, finished = words().field_started, words().field_finished
    field_re = re.compile(rf"^- ({re.escape(finished)}|{re.escape(started)}): (\d{{4}}-\d{{2}}-\d{{2}})\s*$")
    for record_title, record_line, record_text in _sections(path, "## "):
        match = _RECORD_ID_RE.match(record_title)
        if not match:
            continue
        record_id = match.group(1)
        dates = dict(match.groups() for line in record_text.splitlines() if (match := field_re.match(line)))
        day = dates.get(finished) or dates.get(started, "")
        for title, offset, text in _split(record_text.splitlines(), "### ", record_title):
            name = record_id if title == record_title else f"{record_id} {title}"
            units.append(SearchUnit("episodic", name, path, record_line + offset - 1, day, text))
    return units


def _sections(path: Path, marker: str) -> list[tuple[str, int, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    head = next((line[2:].strip() for line in lines if line.startswith("# ")), path.stem)
    return _split(lines, marker, head)


def _split(lines: list[str], marker: str, head: str) -> list[tuple[str, int, str]]:
    """Return (title, first line number, text) for the part before the first heading and each heading part."""
    parts: list[tuple[str, int, list[str]]] = [(head, 1, [])]
    fence = ""
    for number, line in enumerate(lines, start=1):
        opened = _FENCE_RE.match(line)
        if opened and (not fence or (opened.group(1)[0] == fence[0] and len(opened.group(1)) >= len(fence))):
            fence = "" if fence else opened.group(1)
        elif not fence and line.startswith(marker):
            parts.append((line[len(marker) :].strip(), number, []))
        parts[-1][2].append(line)
    return [(title, line, "\n".join(body)) for title, line, body in parts if "\n".join(body).strip()]


# Particles and endings that attach to a Korean word, longest first.
_KOREAN_ENDINGS = tuple(sorted((
    "으로", "에서", "에게", "부터", "까지", "인가", "인지", "이다", "하나", "한다", "하는", "하고", "했다", "했나",
    "은", "는", "이", "가", "을", "를", "의", "에", "로", "와", "과", "도", "만", "나", "냐", "한", "할", "된", "될",
), key=len, reverse=True))
_HANGUL_RE = re.compile(r"[가-힣]")


# @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
DECISION_BOOST = 2.0
_DECISION_ID_RE = re.compile(r"[SE]\d+$")


def korean_stem(word: str) -> str:
    """Return a Korean word without one trailing particle or ending, keeping at least two syllables.

    @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
    """
    if not _HANGUL_RE.search(word[-1:]):
        return word
    for ending in _KOREAN_ENDINGS:
        if word.endswith(ending):
            stem = word[: -len(ending)]
            return stem if len(stem) >= 2 else word
    return word


def search(
    units: list[SearchUnit], query: str, kind: str | None = None, limit: int = 10, include_replaced: bool = False
) -> list[tuple[SearchUnit, str]]:
    """Return (unit, matched line) pairs ranked by BM25.

    @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
    """
    words = [word.strip("-") for word in _WORD_RE.findall(query) if word.strip("-")]
    if not words:
        return []
    words = list(dict.fromkeys(form for word in words for form in (word, korean_stem(word))))
    chosen = [unit for unit in units if (kind is None or unit.kind == kind) and (include_replaced or not unit.replaced)]
    database = sqlite3.connect(":memory:")
    try:
        database.execute("CREATE VIRTUAL TABLE units USING fts5(body, tokenize='unicode61')")
        database.executemany("INSERT INTO units(rowid, body) VALUES (?, ?)", [(index, unit.text) for index, unit in enumerate(chosen)])
        expression = " OR ".join(f'"{word}"*' for word in words)
        rows = database.execute(
            "SELECT rowid, snippet(units, 0, '[', ']', '…', 16), bm25(units) FROM units WHERE units MATCH ? "
            "ORDER BY bm25(units) LIMIT ?",
            (expression, max(limit * 5, 50)),
        ).fetchall()
    finally:
        database.close()
    # bm25 is negative (lower is better); decisions (facts, events) are what recall looks for first.
    ranked = sorted(rows, key=lambda row: row[2] * (DECISION_BOOST if _DECISION_ID_RE.match(chosen[row[0]].id) else 1))
    return [(chosen[rowid], " ".join(snippet.split())) for rowid, snippet, _ in ranked[:limit]]


def format_hit(unit: SearchUnit, snippet: str, root: Path) -> str:
    """Return the printed lines of one result.

    @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
    """
    try:
        shown = unit.path.relative_to(root).as_posix()
    except ValueError:
        shown = unit.path.as_posix()
    head = f"{shown}:{unit.line} {unit.id} [{unit.kind}] {unit.date}".rstrip()
    return f"{head}\n    {snippet}"


def main(argv: list[str] | None = None) -> int:
    """Run the memory search command and print the results; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#18-기억-검색
    """
    parser = argparse.ArgumentParser(prog="projinit memory", description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["search"])
    parser.add_argument("query", nargs="+")
    parser.add_argument("--kind", choices=KINDS)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--all", action="store_true", help=t("대체된 사실 항목도 넣는다"))
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    hits = search(collect_units(project), " ".join(args.query), args.kind, args.limit, args.all)
    if not hits:
        print(t("memory: 맞는 결과 없음. 다른 말이나 더 짧은 말로 다시 찾는다."))
        return 0
    for unit, snippet in hits:
        print(format_hit(unit, snippet, root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
