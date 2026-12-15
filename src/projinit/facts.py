"""The facts list: facts, decisions and preferences that hold now, kept as S<n> items.

@doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
"""

from dataclasses import dataclass, field
from pathlib import Path

from projinit.doclib import Problem

# @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
FACTS_DOC = "Facts.md"

# @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
FACT_KINDS = ("결정", "사실", "선호")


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
    @stub: M11-T4
    """
    raise NotImplementedError


def check_facts(facts: list[Fact], known: set[str]) -> list[Problem]:
    """Report bad kinds, fields, grounds and replacements of the items.

    @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
    @stub: M11-T4
    """
    raise NotImplementedError


def check_fact_preservation(facts: list[Fact], path: Path, head_text: str) -> list[Problem]:
    """Report items of the last commit that are gone, changed, or changed state the wrong way.

    @doc: knowledge/semantic/design/Checkers.md#62-사실결정-목록-검사
    @stub: M11-T4
    """
    raise NotImplementedError
