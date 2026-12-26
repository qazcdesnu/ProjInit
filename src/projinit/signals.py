"""Signals: the problems a project runs into, kept in a local file inside the git folder.

@doc: knowledge/semantic/design/Learning.md#101-신호-기록
@doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
"""

import json
import os
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from projinit.config import Project
from projinit.lang import t

# @doc: knowledge/semantic/design/Learning.md#101-신호-기록
SIGNAL_KINDS = ("check-fail", "stop-limit", "upgrade-fix", "auto-reject")
# @doc: knowledge/semantic/design/Learning.md#101-신호-기록
REPEAT = 3
# @doc: knowledge/semantic/design/Learning.md#101-신호-기록
KEEP_DAYS = 90

_SIGNALS_NAME = "signals.jsonl"
_UPGRADE_NAME = "upgrade.json"
_SKIPPED_UPGRADE_FILES = {"projinit.toml"}
_QUOTED_RE = re.compile(r"'[^'\n]*'|\"[^\"\n]*\"|`[^`\n]*`|‘[^’\n]*’|“[^”\n]*”")
_EXTENSIONS = "md|py|toml|json|jsonl|ya?ml|txt|sh|js|mjs|cjs|jsx|ts|tsx|rs|go|java|c|cc|cpp|h|hpp|lock|cfg|ini"
_PATH_RE = re.compile(
    rf"(?<![A-Za-z0-9_.<>/\\-])(?:[\w.~@-]*[/\\][\w.~@#/\\-]*|[\w.-]+\.(?:{_EXTENSIONS})(?:#[\w.-]*)?)(?![A-Za-z0-9_])"
)
_ID_RE = re.compile(r"(?<![A-Za-z0-9_-])(?:M\d+-T\d+|M\d+|[IHERSF]\d+)(?![A-Za-z0-9_-])")
_NUMBER_RE = re.compile(r"\d+")
_LOCATION_RE = re.compile(r"^(?P<where>.+?):(?P<line>\d+): (?P<message>.+)$")
_NOW_MODE = "now"


@dataclass(frozen=True)
class Signal:
    """One line of the signal file.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    """

    time: str
    kind: str
    key: str
    detail: str
    version: str

    @property
    def day(self) -> str:
        return self.time[:10]


def _git_folder(root: Path) -> Path | None:
    try:
        found = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--git-common-dir"], capture_output=True, encoding="utf-8"
        )
    except OSError:
        return None
    if found.returncode != 0 or not found.stdout.strip():
        return None
    folder = Path(found.stdout.strip())
    return folder if folder.is_absolute() else root / folder


def local_folder(root: Path) -> Path | None:
    """Return the clone's local ProjInit folder inside the common git folder, or None outside a git repository.

    @doc: knowledge/semantic/design/Learning.md#143-초안-파일
    """
    folder = _git_folder(root)
    return folder / "projinit" if folder is not None else None


def signals_file(root: Path) -> Path | None:
    """Return the signal file of the clone, or None outside a git repository.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    """
    folder = local_folder(root)
    return folder / _SIGNALS_NAME if folder is not None else None


def normalize(text: str) -> str:
    """Turn a problem sentence into a key with placeholders for values, paths, IDs and numbers.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    """
    text = _QUOTED_RE.sub(t("<값>"), text)
    text = _PATH_RE.sub(t("<경로>"), text)
    text = _ID_RE.sub("<ID>", text)
    text = _NUMBER_RE.sub("<n>", text)
    return " ".join(text.replace("`", "'").split())


def _parse(line: str) -> Signal | None:
    try:
        data = json.loads(line)
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    values = [data.get(name) for name in ("time", "kind", "key", "detail", "version")]
    if not all(isinstance(value, str) for value in values) or _parse_time(values[0]) is None:
        return None
    return Signal(*values)


def _parse_time(text: str) -> datetime | None:
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def read_signals(root: Path) -> list[Signal]:
    """Return the signals of the clone, skipping lines that do not parse.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    """
    path = signals_file(root)
    try:
        lines = path.read_text(encoding="utf-8").splitlines() if path is not None and path.is_file() else []
    except (OSError, UnicodeDecodeError):
        return []
    return [signal for line in lines if (signal := _parse(line)) is not None]


def _package_version() -> str:
    try:
        return version("projinit")
    except PackageNotFoundError:
        return ""


def record_signals(root: Path, entries: list[tuple[str, str, str]], now: datetime | None = None) -> list[tuple[str, str, int]]:
    """Append signals, drop the ones older than KEEP_DAYS, and return the keys that reached REPEAT just now.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    """
    path = signals_file(root)
    if path is None or not entries:
        return []
    moment = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    oldest = moment - timedelta(days=KEEP_DAYS)
    kept = [signal for signal in read_signals(root) if (_parse_time(signal.time) or moment) >= oldest]
    before: dict[tuple[str, str], int] = {}
    for signal in kept:
        before[(signal.kind, signal.key)] = before.get((signal.kind, signal.key), 0) + 1
    stamp, release = moment.isoformat(timespec="seconds"), _package_version()
    added = [Signal(stamp, kind, key, detail, release) for kind, key, detail in entries]
    lines = [json.dumps(signal.__dict__, ensure_ascii=False) for signal in kept + added]
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        temporary.replace(path)
    except OSError:
        temporary.unlink(missing_ok=True)
        return []
    after = dict(before)
    for signal in added:
        after[(signal.kind, signal.key)] = after.get((signal.kind, signal.key), 0) + 1
    return [
        (kind, key, count)
        for (kind, key), count in after.items()
        if count >= REPEAT and before.get((kind, key), 0) < REPEAT
    ]


def check_fail_entries(name: str, output: str) -> list[tuple[str, str, str]]:
    """Return one check-fail entry per problem line of a checker's output.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    """
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    entries = []
    for line in lines:
        match = _LOCATION_RE.match(line)
        if match:
            entries.append(("check-fail", f"{name}: {normalize(match.group('message'))}", line))
    if not entries and lines:
        entries.append(("check-fail", f"{name}: {normalize(lines[0])}", lines[0]))
    return entries


def repeat_notice(project: Project, reached: list[tuple[str, str, int]]) -> str:
    """Return the line that points at the rule candidates, or an empty string when nothing reached REPEAT or questions wait.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    """
    if not reached or project.config.questions != _NOW_MODE:
        return ""
    found = "; ".join(t("{kind} '{key}' {count}번", kind=kind, key=key, count=count) for kind, key, count in reached)
    return t("되풀이 신호: {found}. `projinit rules candidates`로 규칙 후보를 보고 사용자에게 알리세요.", found=found)


def report_signals(project: Project, entries: list[tuple[str, str, str]]) -> str:
    """Record signals and return the notices for the hook output (rule candidates, improvement report drafts); never raises.

    @doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
    @doc: knowledge/semantic/design/Learning.md#144-되풀이-신호에서-초안-만들기
    """
    try:
        reached = record_signals(project.root, entries)
        # Imported here because the feedback module builds on this one.
        from projinit.feedback import feedback_notice

        return " ".join(notice for notice in (repeat_notice(project, reached), feedback_notice(project, reached)) if notice)
    except Exception:  # Recording is a side channel; it must never change a check or hook result.
        return ""


def _upgrade_file(root: Path) -> Path | None:
    folder = local_folder(root)
    return folder / _UPGRADE_NAME if folder is not None else None


def _head(root: Path) -> str:
    try:
        done = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "-q", "HEAD"], capture_output=True, encoding="utf-8")
    except OSError:
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def _blob_hashes(root: Path, files: list[str]) -> dict[str, str]:
    """Hash each file as git would stage it; a file that is gone gets an empty hash."""
    present = [name for name in files if (root / name).is_file()]
    hashes = {name: "" for name in files}
    if not present:
        return hashes
    try:
        done = subprocess.run(["git", "-C", str(root), "hash-object", "--", *present], capture_output=True, encoding="utf-8")
    except OSError:
        done = None
    lines = done.stdout.split() if done is not None and done.returncode == 0 else []
    if len(lines) != len(present):
        # Without hashes the gate cannot tell the written content from later edits, so it leaves nothing out.
        return {}
    hashes.update(zip(present, lines))
    return hashes


def note_upgrade(root: Path, paths: list[str]) -> None:
    """Remember the common files an upgrade or refresh wrote, their content hashes and the commit it started from.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    """
    path = _upgrade_file(root)
    files = sorted({name for name in paths if name not in _SKIPPED_UPGRADE_FILES})
    if path is None or not files:
        return
    head = _head(root)
    data = _upgrade_note(path)
    hashes: dict[str, str] = {}
    if data is not None and data.get("head", "") == head:
        # Refreshing again on the same commit adds to the record instead of replacing it.
        files = sorted(set(files) | {name for name in data["files"] if isinstance(name, str)})
        kept = data.get("hashes")
        if isinstance(kept, dict):
            hashes = {name: value for name, value in kept.items() if isinstance(name, str) and isinstance(value, str)}
    hashes.update(_blob_hashes(root, sorted({name for name in paths if name not in _SKIPPED_UPGRADE_FILES})))
    record = {"head": head, "files": files, "hashes": {name: hashes[name] for name in files if name in hashes}}
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    except OSError:
        pass


def _upgrade_note(path: Path | None) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path is not None and path.is_file() else None
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("files"), list) else None


def upgrade_commit_blobs(root: Path) -> dict[str, str]:
    """Return path -> content hash of what the last upgrade or refresh wrote, while its commit is the one being made.

    An empty hash stands for a file the upgrade removed. Outside that commit, or without hashes, it is empty.

    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    """
    data = _upgrade_note(_upgrade_file(root))
    if data is None or data.get("head", "") != _head(root) or not isinstance(data.get("hashes"), dict):
        return {}
    return {name: value for name, value in data["hashes"].items() if isinstance(name, str) and isinstance(value, str)}


def upgrade_fix_entries(root: Path) -> list[tuple[str, str, str]]:
    """Return an upgrade-fix entry per staged file that the last upgrade wrote, once the upgrade is committed.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    """
    path = _upgrade_file(root)
    data = _upgrade_note(path)
    if data is None or path is None:
        return []
    if data.get("head", "") == _head(root):
        return []
    try:
        staged = subprocess.run(["git", "-C", str(root), "diff", "--cached", "--name-only"], capture_output=True, encoding="utf-8")
    except OSError:
        return []
    path.unlink(missing_ok=True)
    changed = set(staged.stdout.splitlines()) if staged.returncode == 0 else set()
    names = [name for name in data["files"] if isinstance(name, str) and name in changed]
    written = data.get("hashes") if isinstance(data.get("hashes"), dict) else {}
    staged_now = staged_blobs(root, [name for name in names if isinstance(written.get(name), str)])
    # Committing later exactly what the upgrade wrote is no fix; an old record without hashes cannot tell, so it counts.
    return [
        ("upgrade-fix", name, t("projinit upgrade가 쓴 {name}을(를) 다음 커밋이 다시 고침", name=name))
        for name in names
        if not isinstance(written.get(name), str) or staged_now.get(name, "") != written[name]
    ]


def staged_blobs(root: Path, names: list[str]) -> dict[str, str]:
    """Return path -> blob hash of the staged files among the names; a file missing from the index is left out.

    @doc: knowledge/semantic/design/Learning.md#101-신호-기록
    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    if not names:
        return {}
    try:
        listed = subprocess.run(
            ["git", "-C", str(root), "-c", "core.quotePath=false", "ls-files", "-s", "-z", "--", *names], capture_output=True
        )
    except OSError:
        return {}
    hashes = {}
    for entry in listed.stdout.decode("utf-8", errors="replace").split("\0"):
        meta, _, name = entry.partition("\t")
        fields = meta.split()
        if len(fields) == 3 and fields[2] == "0":
            hashes[name] = fields[1]
    return hashes
