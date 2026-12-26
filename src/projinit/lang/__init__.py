"""The language of the project a command works on: which one it is, and its word and message tables.

@doc: knowledge/semantic/design/Language.md#9-구현
"""

import locale
import os
import re
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager

from projinit.lang import en, ko
from projinit.lang.table import Words

# @doc: knowledge/semantic/design/Language.md#9-구현
LANGUAGES = ("ko", "en")
# @doc: knowledge/semantic/design/Language.md#9-구현
DEFAULT = "ko"
# @doc: knowledge/semantic/design/Language.md#9-구현
NAMES = {"ko": "한국어", "en": "English"}
# @doc: knowledge/semantic/design/Language.md#9-구현
ENV = "PROJINIT_LANGUAGE"

_TABLES = {"ko": ko, "en": en}
_LOCALE_VARIABLES = ("LC_ALL", "LC_MESSAGES", "LANG")
_NO_LOCALE = ("", "C", "POSIX")
_KOREAN_RE = re.compile(r"ko(?![a-z])|korean", re.IGNORECASE)

_current: str | None = None


def _system_locale() -> str:
    try:
        return locale.getlocale()[0] or ""
    except (ValueError, TypeError):
        return ""


def detect(environ: Mapping[str, str] | None = None, system: Callable[[], str] = _system_locale) -> str:
    """Return the language the computer is set to: the forcing variable, then the locale variables, then the operating system.

    @doc: knowledge/semantic/design/Language.md#9-구현
    """
    environ = os.environ if environ is None else environ
    forced = environ.get(ENV, "").strip().lower()
    if forced in LANGUAGES:
        return forced
    for name in _LOCALE_VARIABLES:
        value = environ.get(name, "").strip()
        if value.partition(".")[0] not in _NO_LOCALE:
            return _language_of(value)
    return _language_of(system())


def _language_of(value: str) -> str:
    return "ko" if _KOREAN_RE.match(value.strip()) else "en"


def use(language: str | None) -> None:
    """Make a language the current one of this process; None goes back to the computer's language.

    @doc: knowledge/semantic/design/Language.md#9-구현
    """
    global _current
    if language is not None and language not in LANGUAGES:
        raise ValueError(f"unknown language: {language}")
    _current = language


def current() -> str:
    """Return the current language: the one last given to use, or else the computer's.

    @doc: knowledge/semantic/design/Language.md#9-구현
    """
    return detect() if _current is None else _current


@contextmanager
def using(language: str) -> Iterator[None]:
    """Make a language the current one inside a with block and put the earlier one back after it.

    @doc: knowledge/semantic/design/Language.md#9-구현
    """
    global _current
    before = _current
    use(language)
    try:
        yield
    finally:
        _current = before


def words() -> Words:
    """Return the word table of the current language.

    @doc: knowledge/semantic/design/Language.md#9-구현
    """
    return _TABLES[current()].WORDS


def t(key: str, **values: object) -> str:
    """Return a message in the current language with its values filled in; the key is the Korean text.

    A key the table of the language lacks is shown in Korean.

    @doc: knowledge/semantic/design/Language.md#9-구현
    """
    return _TABLES[current()].MESSAGES.get(key, key).format(**values)
