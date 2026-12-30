"""The language of the project a command works on: which one it is, and its word and message tables.

@doc: knowledge/semantic/design/Language.md#9-구현
"""

import functools
import locale
import os
import re
import string
import subprocess
import sys
from collections.abc import Callable, Iterable, Iterator, Mapping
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
_APPLE_TIMEOUT_SECONDS = 5

_current: str | None = None


def _system_locale() -> str:
    try:
        return locale.getlocale()[0] or ""
    except (ValueError, TypeError):
        return ""


@functools.cache
def _apple_locale() -> str:
    """Return the system language of macOS, or nothing elsewhere or when it cannot be read."""
    if sys.platform != "darwin":
        return ""
    try:
        read = subprocess.run(
            ["defaults", "read", "-g", "AppleLocale"], capture_output=True, encoding="utf-8", timeout=_APPLE_TIMEOUT_SECONDS
        )
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return ""
    return read.stdout.strip() if read.returncode == 0 else ""


def detect(
    environ: Mapping[str, str] | None = None,
    system: Callable[[], str] = _system_locale,
    apple: Callable[[], str] | None = None,
) -> str:
    """Return the language the computer is set to: the forcing variable, the locale variables, macOS, then the operating system.

    The macOS setting of this computer is read only with the real environment; a given environment
    stands for another computer, whose macOS setting is what apple returns.

    @doc: knowledge/semantic/design/Language.md#9-구현
    """
    if apple is None:
        apple = _apple_locale if environ is None else str
    environ = os.environ if environ is None else environ
    forced = environ.get(ENV, "").strip().lower()
    if forced in LANGUAGES:
        return forced
    for name in _LOCALE_VARIABLES:
        value = environ.get(name, "").strip()
        if value.partition(".")[0] not in _NO_LOCALE:
            return _language_of(value)
    return _language_of(apple().strip() or system())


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


def match_word(value: str, choices: Iterable[str]) -> str | None:
    """Return the choice a command argument names, whatever its letter case, or None when it names none.

    @doc: knowledge/semantic/design/Language.md#97-낱말-표
    """
    given = value.strip().casefold()
    return next((choice for choice in choices if choice.casefold() == given), None)


class _PluralFormatter(string.Formatter):
    """Read a format spec with a bar as two texts: the one for the value 1 and the one for any other value."""

    def format_field(self, value: object, format_spec: str) -> str:
        one, bar, other = format_spec.partition("|")
        if bar:
            return one if value == 1 else other
        return super().format_field(value, format_spec)


_FORMATTER = _PluralFormatter()


def fill(text: str, /, **values: object) -> str:
    """Return a text with its values filled in; the texts of the word table that hold a count go through it too.

    `{count:document|documents}` in the text shows the first word when the value is 1 and the second otherwise.

    @doc: knowledge/semantic/design/Language.md#98-메시지-표
    """
    return _FORMATTER.vformat(text, (), values)


def t(key: str, /, **values: object) -> str:
    """Return a message in the current language with its values filled in; the key is the Korean text.

    A key the table of the language lacks is shown in Korean.

    @doc: knowledge/semantic/design/Language.md#9-구현
    @doc: knowledge/semantic/design/Language.md#98-메시지-표
    """
    return fill(_TABLES[current()].MESSAGES.get(key, key), **values)


class MessageTable(Mapping[str, str]):
    """A read-only mapping of messages that a function builds again in the current language on every read.

    A module-level table of messages would keep the language of the moment the module was imported.

    @doc: knowledge/semantic/design/Language.md#98-메시지-표
    """

    def __init__(self, build: Callable[[], Mapping[str, str]]) -> None:
        self._build = build

    def __getitem__(self, key: str) -> str:
        return self._build()[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self._build())

    def __len__(self) -> int:
        return len(self._build())
