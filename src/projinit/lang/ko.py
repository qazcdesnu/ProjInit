"""The Korean word table. Korean messages are their own keys, so the message table is empty.

@doc: knowledge/semantic/design/Language.md#9-구현
"""

from projinit.lang.table import Words

# @doc: knowledge/semantic/design/Language.md#9-구현
WORDS = Words()
# @doc: knowledge/semantic/design/Language.md#9-구현
MESSAGES: dict[str, str] = {}
