"""Find git commands that write inside a shell command line, also in text handed to another shell.

@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
"""

import re
from bisect import bisect_left
from dataclasses import dataclass, field

# Words of one command: a newline ends the command unless a backslash continues the line.
_GAP = r"(?:[ \t]|\\\r?\n)+"
# The alternatives never overlap, so long inputs cannot backtrack exponentially.
_VALUE = r"""(?:"(?:\\.|[^"\\])*"|'[^']*'|\$\([^()]*\)|\\.|[^\s;&|()<>'"\\])+"""
_GIT_VALUE_OPTIONS = r"(?:git-dir|work-tree|namespace|config-env|attr-source|super-prefix)"
# --help and --version only print, whatever follows them.
_GIT_OPTION = (
    rf"(?:-[Cc]{_GAP}{_VALUE}|-[pP]|--{_GIT_VALUE_OPTIONS}(?:=|{_GAP}){_VALUE}"
    rf"|--(?!(?:help|version|{_GIT_VALUE_OPTIONS})\b)[a-z-]+(?:={_VALUE})?)"
)
# Display options and redirections do not decide the mode: `git tag --sort=x v1` still creates a tag.
_TAG_NEUTRAL = (
    rf"(?:{_GAP}(?:--(?:sort|format)(?:=|{_GAP}){_VALUE}|--(?:no-)?(?:column|color)(?:={_VALUE})?|--ignore-case|--omit-empty|-i)(?![\w-])"
    rf"|(?:{_GAP}\d*)?[<>]+&?(?:{_GAP})?{_VALUE})"
)
_TAG_READ = (
    rf"{_TAG_NEUTRAL}*(?:{_GAP}(?:-i?[hlnv]|--(?:list|(?:no-)?(?:contains|merged)|points-at|verify|help)\b)"
    rf"|(?:{_GAP})?(?:[;&|()\r\n]|$)|{_GAP}#)"
)
_GIT_WRITE_RE = re.compile(
    rf"(?:^|[;&|()\s])(?:/[^\s;&|()]+/)?git(?:{_GAP}{_GIT_OPTION})*{_GAP}"
    r"(commit|push|checkout|switch|reset|rebase|merge-file(?![\w-])|merge(?!-(?:base|tree)(?![\w-]))|stash|add|restore|clean|cherry-pick|revert|apply|am|mv|rm"
    rf"|branch(?={_GAP}(?:-[dDmMf]|--(?:delete|move|force)\b))"
    rf"|tag(?={_GAP})(?!{_TAG_READ}))\b"
)
# Commands that write nothing with one option: its letter, its long name, the start of what turns it off,
# and the letter and the long name of the option that takes the next word as its value.
_PRINT_ONLY = {
    "clean": ("n", "--dry-run", "--no-d", "e", "--exclude"),
    "merge-file": ("p", "--stdout", "--no-s", "L", None),
}
_SHELL_RE = re.compile(r"(?:.*/)?(?:ba|z|da|k|c|tc|fi)?sh|\$\{?(?:SHELL|BASH)\b.*", re.DOTALL)
_SHELL_VALUE_OPTIONS = ("--rcfile", "--init-file")
# Commands that run the text they are given, or hand it to a shell.
_TEXT_RUNNERS = ("eval", "trap", "alias", "su", "ssh", "watch", "parallel", "script", "flock", "tmux", "at", "batch")
# Commands for which the name of a shell is only a word.
_INERT = ("echo", "printf", "grep", "egrep", "fgrep", "rg", "cat", "ls", "which", "type", "man", "sed", "awk", "git")
# Words that may stand before the command itself.
_PREFIX_RE = re.compile(
    r"[A-Za-z_]\w*\+?=.*|-.*|[!{]|if|then|else|elif|while|until|do|time|command|builtin|exec|env|sudo|nohup|nice|xargs", re.DOTALL
)
# A shell inside a shell needs escaping that grows with every level, so real commands stay far below this.
_MAX_DEPTH = 8
_TOKEN_RE = re.compile(
    r"""(?P<continued>\\\r?\n)
    |\\(?P<escaped>.)
    |'(?P<single>[^']*)'
    |\$'(?P<ansi>(?:[^'\\]|\\.)*)'
    |(?P<double>\$?")
    |(?P<open>\$\()
    |(?P<backtick>`)
    |(?P<heredoc><<-?(?!<)[ \t]*(?P<quoted>['"\\]?)(?P<delimiter>[\w.-]+)['"]?)
    |(?P<redirect>[<>]+&?)
    |(?P<blank>[ \t]+)
    |(?P<newline>\r?\n)
    |(?P<end>[;&|()])
    |(?P<hash>\#)
    |(?P<plain>[^\\'"$`<>\s;&|()\#]+|.)""",
    re.VERBOSE | re.DOTALL,
)
_DOUBLE_RE = re.compile(
    r"""(?P<continued>\\\r?\n)|\\(?P<escaped>[\\"$`])|(?P<close>")|(?P<open>\$\()|(?P<backtick>`)|(?P<plain>[^\\"$`]+|.)""",
    re.DOTALL,
)
_SIMPLE_RE = re.compile(r"[\w./-]+")
_ASSIGNMENT_RE = re.compile(r"^\w+=")
_COMMAND_REST_RE = re.compile(r"(?:\\\r?\n|[^;&|()\r\n])*")
_REDIRECT_RE = re.compile(r"(?:(?<!\S)\d+)?[<>]+\s*\S*")


@dataclass
class _Frame:
    """One script being read: the whole text, or the inside of a command substitution."""

    kind: str = ""
    depth: int = 0
    # The script with quoted text blanked out, so that only what the shell runs as a command is left.
    plain: list[str] = field(default_factory=list)
    words: list[str] = field(default_factory=list)
    word: list[str] | None = None
    # The text read so far inside double quotes, or None outside them.
    double: list[str] | None = None
    skip_word: bool = False
    heredocs: list[tuple[str, bool]] = field(default_factory=list)

    def add(self, value: str, shown: str) -> None:
        self.word = self.word if self.word is not None else []
        self.word.append(value)
        self.plain.append(shown)

    def add_quoted(self, value: str) -> None:
        """Add quoted text: shown as it is when it is one simple word, or blanked out."""
        simple = _SIMPLE_RE.fullmatch(value) is not None
        if simple and value.rsplit("/", 1)[-1] == "git":
            # A quoted `git` is the command only where a command stands, not in `grep "git" commit.py`.
            simple = self.word is None and all(_PREFIX_RE.fullmatch(word) for word in self.words)
        self.add(value, value if simple else '"_"')


def find_git_write(command: str) -> str | None:
    """Return the first git subcommand that writes in a shell command line, or None.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    """
    pending = [(command, 0)]
    while pending:
        text, depth = pending.pop()
        if depth > _MAX_DEPTH:
            # Too deep to follow: judge the words themselves, whatever quotes them.
            plains, scripts = [re.sub(r"""['"\\]+""", " ", text)], []
        else:
            plains, scripts = _read(text)
        for plain in plains:
            found = _search(plain)
            if found:
                return found
        pending.extend((script, depth + 1) for script in scripts)
    return None


def _search(plain: str) -> str | None:
    position = 0
    while found := _GIT_WRITE_RE.search(plain, position):
        name = found.group(1)
        if name not in _PRINT_ONLY:
            return name
        rest = _COMMAND_REST_RE.match(plain, found.end())
        if not _only_prints(name, rest.group()):
            return name
        position = rest.end()
    return None


def _only_prints(name: str, arguments: str) -> bool:
    """Return whether the arguments of a command in `_PRINT_ONLY` make it only print its result."""
    letter, long_name, off, value_letter, value_name = _PRINT_ONLY[name]
    prints = skip = False
    for word in _REDIRECT_RE.sub(" ", re.sub(r"\\\r?\n", " ", arguments)).split():
        if skip:
            skip = False
        elif word == "--":
            break
        elif word == long_name:
            prints = True
        elif word.startswith(off):
            prints = False
        elif word == value_name:
            skip = True
        elif re.fullmatch(r"-[A-Za-z]+", word):
            # The rest of the word, or the next word, is the value.
            flags, takes_value, value = word[1:].partition(value_letter)
            prints = prints or letter in flags
            skip = bool(takes_value) and not value
    return prints


def _runs_text(words: list[str]) -> bool:
    """Return whether one simple command runs text as shell commands, from its arguments or its input."""
    leading, inert, shell, skip = True, False, False, False
    for word in words:
        if shell:
            if skip:
                skip = False
            elif word.startswith("--"):
                skip = word in _SHELL_VALUE_OPTIONS
            elif word.startswith(("-", "+")):
                if "c" in word or "s" in word:
                    return True
                skip = word[-1] in "oO"
            elif word.startswith(("/dev/", "/proc/")):
                return True
            else:
                # The shell runs this file.
                shell = False
        elif leading and word in _TEXT_RUNNERS:
            return True
        elif (not inert and _SHELL_RE.fullmatch(word)) or (leading and word in ("source", ".")):
            leading, shell = False, True
        elif leading and not _PREFIX_RE.fullmatch(word):
            leading, inert = False, word in _INERT
    return shell


def _read(text: str) -> tuple[list[str], list[str]]:
    """Split a script into its command texts with quotes blanked out, and the texts another shell may run.

    Which text reaches the shell is not followed: when any command runs text, every text in the script counts.
    """
    plains: list[str] = []
    commands: list[list[str]] = []
    texts: list[str] = []
    bodies: list[tuple[str, bool]] = []
    stack = [_Frame()]
    lines: dict[str, list[int]] | None = None
    broken = False

    def end_word(frame: _Frame) -> None:
        if frame.word is None:
            return
        (texts if frame.skip_word else frame.words).append("".join(frame.word))
        frame.word = None
        frame.skip_word = False

    def end_command(frame: _Frame) -> None:
        end_word(frame)
        commands.append(frame.words)
        frame.words = []
        frame.skip_word = False

    def close(frame: _Frame) -> None:
        end_command(frame)
        plains.append("".join(frame.plain))

    def leave() -> None:
        close(stack.pop())
        if stack[-1].double is not None:
            stack[-1].double.append("$_")
        else:
            stack[-1].add("$_", "$_")

    position = 0
    while position < len(text):
        frame = stack[-1]
        token = (_TOKEN_RE if frame.double is None else _DOUBLE_RE).match(text, position)
        position = token.end()
        kind, value = token.lastgroup, token.group()
        if kind == "open":
            stack.append(_Frame("("))
        elif kind == "backtick":
            if frame.kind == "`" and frame.double is None:
                leave()
            else:
                stack.append(_Frame("`"))
        elif frame.double is not None:
            if kind == "close":
                quoted = "".join(frame.double)
                frame.double = None
                frame.add_quoted(quoted)
            elif kind != "continued":
                frame.double.append(token.group("escaped") or value)
        elif kind == "continued":
            frame.plain.append(value)
        elif kind == "escaped":
            escaped = token.group("escaped")
            frame.add(escaped, escaped if _SIMPLE_RE.fullmatch(escaped) else "_")
        elif kind == "single":
            frame.add_quoted(token.group("single"))
        elif kind == "ansi":
            ansi = re.sub(r"\\(.)", lambda found: {"n": "\n", "t": "\t"}.get(found.group(1), found.group(1)), token.group("ansi"), flags=re.DOTALL)
            frame.add_quoted(ansi)
        elif kind == "double":
            frame.double = []
        elif kind in ("redirect", "heredoc"):
            if frame.word is not None and "".join(frame.word).isdigit():
                frame.word = None
            end_word(frame)
            frame.plain.append(value if kind == "redirect" else "<_")
            frame.skip_word = kind == "redirect"
            if kind == "heredoc":
                frame.heredocs.append((token.group("delimiter"), bool(token.group("quoted"))))
        elif kind == "blank":
            end_word(frame)
            frame.plain.append(value)
        elif kind == "newline":
            end_command(frame)
            frame.plain.append(value)
            if frame.heredocs and lines is None:
                lines = _line_starts(text)
            for delimiter, literal in frame.heredocs:
                starts = lines.get(delimiter, [])
                index = bisect_left(starts, position)
                if index == len(starts):
                    continue
                bodies.append((text[position : starts[index]], literal))
                position = text.find("\n", starts[index]) + 1 or len(text)
            frame.heredocs = []
        elif kind == "end":
            if value == ")" and frame.kind == "(" and frame.depth == 0:
                leave()
                continue
            frame.depth += {"(": 1, ")": -1}.get(value, 0)
            end_command(frame)
            frame.plain.append(value)
        elif kind == "hash" and frame.word is None:
            comment = re.compile(r"[^\n`]*" if frame.kind == "`" else r"[^\n]*").match(text, position)
            position = comment.end()
            frame.plain.append(value)
        else:
            broken = broken or value == "'"
            frame.add(value, value)
    broken = broken or len(stack) > 1 or stack[0].double is not None
    for frame in stack:
        if frame.double is not None:
            frame.add("".join(frame.double), '"_"')
        close(frame)
    if broken:
        # The quotes do not pair up, so they do not tell what is quoted: judge the text as it is.
        plains.append(text)
    if not any(_runs_text(words) for words in commands):
        # Only substitutions run in a here-document that no shell reads.
        plains.extend(body for body, literal in bodies if not literal and ("$(" in body or "`" in body))
        return plains, []
    for words in commands:
        # eval joins its arguments into one command.
        texts.extend([" ".join(words[words.index("eval") + 1 :])] if "eval" in words else words)
    texts.extend(body for body, _ in bodies)
    # A text may arrive through printf, which turns \n into a newline, or through a variable or an alias.
    scripts = [_ASSIGNMENT_RE.sub("", script.replace("\\n", "\n")) for script in texts if not _SIMPLE_RE.fullmatch(script)]
    return plains, scripts


def _line_starts(text: str) -> dict[str, list[int]]:
    """Return where each line starts, by the line without its leading tabs."""
    starts: dict[str, list[int]] = {}
    position = 0
    for line in text.split("\n"):
        starts.setdefault(line.lstrip("\t").rstrip("\r"), []).append(position)
        position += len(line) + 1
    return starts
