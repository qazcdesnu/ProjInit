"""The shape of a word table, which every language fills with the same names.

@doc: knowledge/semantic/design/Language.md#9-구현
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Words:
    """The words the checkers and record commands read and write, by name. M21-T3 adds the names.

    @doc: knowledge/semantic/design/Language.md#9-구현
    """
