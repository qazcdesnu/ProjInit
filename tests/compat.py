"""The 1.0 public surface: extract it from the code, compare it with the kept list, and add new entries to the list.

Run `python -m tests.compat` to compare, or `python -m tests.compat --add` to add what is new. Adding never removes.

@doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
"""

import argparse
import contextlib
import dataclasses
import io
import json
import re
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from unittest import mock

from projinit import cli, code_index, config, help as guide, lang
from projinit.init import init_project
from projinit.rule_ids import numbered_headings
from projinit.template import common_files, template_dir

# @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
SURFACE_FILE = Path(__file__).parent / "unit" / "surface-1.0.json"
# @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
ADD_COMMAND = "uv run python -m tests.compat --add"

# Left out of the promise (E316): the team and the Orca integration.
_TEAM_COMMANDS = ("team", "team-board", "team-guard", "team-report")
_ORCA_COMMANDS = ("worktree",)
_LEFT_OUT_SETTINGS = ("team.", "integrations.")
_LEFT_OUT_DOCS = ("TeamRule.md", "Board.md")
_RECORD_WORD_PREFIXES = ("section_", "field_", "kind_", "actor_", "reject_")
_RECORD_WORDS = (
    "cancelled", "none", "not_yet", "no_issues", "in_progress_mark", "rule_candidate", "protect_mark", "pointer_check",
    "optional_title", "decision", "valid", "replaced", "stopped", "review_approved", "review_changed", "running", "run_finished",
    # Record fragments are a record format (E320): their title and their two states.
    "done", "fragment_title",
)
_TEAM_WORDS = (
    "section_assignments", "section_shared", "section_report", "field_goal", "field_notes", "field_result", "field_changed",
    "field_checks", "field_blockers", "field_worker", "field_verdict", "field_checked", "field_raise", "field_auto_reject",
)


class _Parsed(Exception):
    def __init__(self, parser: argparse.ArgumentParser) -> None:
        super().__init__(parser.prog)
        self.parser = parser


def _capture_parser(name: str) -> argparse.ArgumentParser | None:
    """Return the argument parser a subcommand builds, stopping it before it parses anything."""

    def stop(self: argparse.ArgumentParser, *args: object, **kwargs: object) -> None:
        raise _Parsed(self)

    with mock.patch.object(argparse.ArgumentParser, "parse_args", stop), mock.patch.object(argparse.ArgumentParser, "parse_known_args", stop):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try:
                cli._SUBCOMMANDS[name](["--root", "."])
            except _Parsed as parsed:
                return parsed.parser
            except BaseException:  # noqa: BLE001 - a subcommand without argparse
                return None
    return None


def _parser_entries(parser: argparse.ArgumentParser, prefix: str) -> Iterator[str]:
    position = 0
    for action in parser._actions:
        if isinstance(action, argparse._HelpAction):
            continue
        if isinstance(action, argparse._SubParsersAction):
            for name, sub in action.choices.items():
                yield f"{prefix} {name}"
                yield from _parser_entries(sub, f"{prefix} {name}")
            continue
        names = list(action.option_strings)
        if not names:
            position += 1
            names = [f"<{position}>"]
        for option in names:
            if "team" in option:
                continue
            yield f"{prefix} {option}"
            for choice in action.choices or ():
                yield f"{prefix} {option}={choice}"


def command_surface() -> list[str]:
    """Return the subcommands, their kinds and every option and choice, leaving out the team and Orca commands.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    kinds = {command.name: command.kind for command in guide.COMMANDS}
    entries: list[str] = []
    for name in cli._SUBCOMMANDS:
        if name in _TEAM_COMMANDS + _ORCA_COMMANDS:
            continue
        entries.append(f"{name} [{kinds.get(name, '?')}]")
        parser = _capture_parser(name)
        if parser is not None:
            entries += _parser_entries(parser, name)
    return sorted(set(entries))


def settings_surface() -> list[str]:
    """Return the settings keys, leaving out the team and integration tables.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    return sorted(key for key in config.settings_keys() if not key.startswith(_LEFT_OUT_SETTINGS))


def folder_surface() -> list[str]:
    """Return the four memory folders and the paths of the common documents.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    paths = {f"knowledge/{kind}/" for kind in config.KNOWLEDGE_KINDS}
    paths |= {f"knowledge/{kind}/{name}" for name, kind in config.DOC_KINDS.items() if name not in _LEFT_OUT_DOCS}
    paths |= {
        relative
        for relative in common_files(config.Config())
        if relative.startswith("knowledge/") and Path(relative).name not in _LEFT_OUT_DOCS
    }
    paths |= {"knowledge/episodic/Events-M<n>.md", "knowledge/episodic/Done-M<n>.md", "knowledge/episodic/tasks/<ID>.md"}
    return sorted(paths)


def record_surface() -> list[str]:
    """Return the record words of every language and the numbered sections of the rule documents.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    entries = []
    for language in lang.LANGUAGES:
        with lang.using(language):
            table = lang.words()
        for field in dataclasses.fields(table):
            name = field.name
            if name in _TEAM_WORDS or not (name.startswith(_RECORD_WORD_PREFIXES) or name in _RECORD_WORDS):
                continue
            value = getattr(table, name)
            for item in value if isinstance(value, tuple) else (value,):
                entries.append(f"{language} {name}: {item}")
        folder = template_dir(language) / "knowledge" / "procedural"
        for path in sorted(folder.glob("*.md")):
            if path.name in _LEFT_OUT_DOCS:
                continue
            for _, number, _ in numbered_headings(path.read_text(encoding="utf-8")):
                entries.append(f"{language} {path.stem}#{number}")
    return sorted(set(entries))


def pointer_surface() -> list[str]:
    """Return the code tags and the shape of a document link to a symbol.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    tags = [re.match(r"[@\w]+:", pattern.pattern).group(0) for pattern in (code_index._DOC_TAG_RE, code_index._STUB_TAG_RE)]
    return sorted(tags + ["<file>#<symbol>", "<file>#<Class>.<method>"])


# (name in the list, arguments) of each run; the project is new and Korean.
_JSON_RUNS = (
    ("status", ("status", "--offline")),
    ("tasks", ("tasks",)),
    ("trace --all", ("trace", "--all")),
    ("rules usage", ("rules", "usage")),
    ("rules candidates", ("rules", "candidates")),
    ("task show", ("task", "show")),
    ("task start", ("task", "start", "M0-T1")),
    ("task start (fail)", ("task", "start", "M9-T9")),
    ("issue add", ("issue", "add", "compat")),
    ("event add", ("event", "add", "사용자 요청", "compat", "--task", "M0-T1")),
    ("fact add", ("fact", "add", "결정", "compat", "--basis", "M0-T1")),
)


def _json_type(value: object) -> str:
    return {dict: "object", list: "array", str: "string", bool: "boolean", int: "number", float: "number"}.get(type(value), "null")


def _json_entries(value: object, path: str, depth: int) -> Iterator[str]:
    kind = _json_type(value)
    yield f"{path}: {kind}" if kind != "null" else path
    if depth == 0:
        return
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _json_entries(item, f"{path}.{key}", depth - 1)
    elif isinstance(value, list) and value:
        yield from _json_entries(value[0], f"{path}[]", depth - 1)


def json_surface() -> list[str]:
    """Return the keys and value types of the --json output of each command, run in a new project.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    entries: set[str] = set()
    with tempfile.TemporaryDirectory() as holder, lang.using(lang.current()):
        root = Path(holder) / "project"
        with contextlib.redirect_stdout(io.StringIO()):
            init_project(root, None, language="ko")
        for name, args in _JSON_RUNS:
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                try:
                    cli.main([*args, "--json", "--root", str(root)])
                except SystemExit:
                    pass
            text = out.getvalue().strip()
            entries.update(_json_entries(json.loads(text), name, 3) if text else [f"{name}: no output"])
    # The team line of the status is the team feature, left out of the promise.
    return sorted(entry for entry in entries if not entry.startswith("status.team"))


def current_surface() -> dict[str, list[str]]:
    """Return the public surface of the running code, by kind.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    return {
        "settings": settings_surface(),
        "folders": folder_surface(),
        "records": record_surface(),
        "pointers": pointer_surface(),
        "commands": command_surface(),
        "json": json_surface(),
    }


def load_surface(path: Path = SURFACE_FILE) -> dict[str, list[str]]:
    """Return the kept surface list, or an empty one when the file is missing.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def compare(listed: dict[str, list[str]], current: dict[str, list[str]]) -> list[str]:
    """Return a message for each listed entry that is gone and for each new entry not listed yet.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    messages = []
    for kind in sorted(set(listed) | set(current)):
        old, new = set(listed.get(kind, [])), set(current.get(kind, []))
        messages += [f"{kind}: gone: {entry}. It cannot be removed within 1.x: add the new name and keep accepting the old one (Compatibility.md)." for entry in sorted(old - new)]
        messages += [f"{kind}: new: {entry}. Add it to the surface list: {ADD_COMMAND}" for entry in sorted(new - old)]
    return messages


def add_new(listed: dict[str, list[str]], current: dict[str, list[str]]) -> dict[str, list[str]]:
    """Return the list with the new entries added; nothing listed is removed.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    return {kind: sorted(set(listed.get(kind, [])) | set(current.get(kind, []))) for kind in sorted(set(listed) | set(current))}


def main(argv: list[str] | None = None) -> int:
    """Compare the surface with the list, or add the new entries with --add; return the exit code.

    @doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
    """
    parser = argparse.ArgumentParser(prog="python -m tests.compat", description=__doc__.splitlines()[0])
    parser.add_argument("--add", action="store_true", help="add new entries to the list; never removes")
    args = parser.parse_args(argv)
    listed, current = load_surface(), current_surface()
    if args.add:
        SURFACE_FILE.write_text(json.dumps(add_new(listed, current), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        gone = [message for message in compare(listed, current) if ": gone: " in message]
        for message in gone:
            print(message)
        print(f"added; {len(gone)} listed entries are gone and were kept in the list")
        return 1 if gone else 0
    messages = compare(listed, current)
    for message in messages:
        print(message)
    return 1 if messages else 0


if __name__ == "__main__":
    sys.exit(main())
