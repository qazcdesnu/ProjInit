"""Remember which project commands passed on which content, so that the Stop hook need not run them again.

@doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
"""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from collections.abc import Mapping
from datetime import date
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from projinit.local_state import read_state, state_file, write_state
from projinit.managed import git_env

_PASSED_FILE = "passed.json"
# Hooks, the file system monitor and shared index files would write in, or trust what is kept in, the user's git folder.
_GIT_OPTIONS = (
    "-c", "core.hooksPath=/dev/null",
    "-c", "core.fsmonitor=false",
    "-c", "core.untrackedCache=false",
    "-c", "core.splitIndex=false",
)  # fmt: skip
_ALTERNATES = "GIT_ALTERNATE_OBJECT_DIRECTORIES"
_GITLINK = "160000"
_UNMEASURED = ""


class _Unknown(Exception):
    """The content cannot be seen in full."""


def _git(folder: Path, env: Mapping[str, str], *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(folder), *_GIT_OPTIONS, *args], capture_output=True, encoding="utf-8", errors="replace", env=env
    )
    if done.returncode != 0:
        raise _Unknown(args[0])
    return done.stdout


def _tree(top: Path, index: Path, objects: Path, env: Mapping[str, str]) -> str:
    """Return the tree of the whole working tree, writing only in a temporary folder."""
    with tempfile.TemporaryDirectory(prefix="projinit-tree-", ignore_cleanup_errors=True) as name:
        folder = Path(name)
        (folder / "objects").mkdir()
        # The copy keeps the time of the index: git reads a file again when it is not older than its index.
        shutil.copy2(index, folder / "index")
        alternates = os.pathsep.join(filter(None, (str(objects), env.get(_ALTERNATES))))
        env = {**env, "GIT_INDEX_FILE": str(folder / "index"), "GIT_OBJECT_DIRECTORY": str(folder / "objects"), _ALTERNATES: alternates}
        # As the user has it set, so that the ignore rules hide only what git hides.
        _git(top, env, "add", "-A")
        # With core.ignoreCase on (macOS, Windows) git misses a rename that changes only the case. Off, such a file is in the
        # tree under both names until it is staged, which is enough to tell the content apart.
        _git(top, env, "-c", "core.ignoreCase=false", "add", "-A")
        for line in _git(top, env, "ls-files", "-v", "-s").split("\n")[:-1]:
            tag, mode, _ = line.split(" ", 2)
            # S is skip-worktree and a small letter assume-unchanged: git does not look at such a file.
            if tag == "S" or tag.islower() or mode == _GITLINK:
                raise _Unknown(line)
        return _git(top, env, "write-tree").strip()


def content_state(root: Path) -> str | None:
    """Return what the checked content is now (tree, HEAD, folder, ProjInit version), or None when it cannot be seen in full.

    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    """
    env = git_env()
    try:
        head = _git(root, env, "rev-parse", "--verify", "-q", "HEAD^{commit}").strip()
        # The folder tells apart two projects in one repository that run the same command.
        found = _git(root, env, "rev-parse", "--show-toplevel", "--git-path", "index", "--git-path", "objects", "--show-prefix")
        top, index, objects, folder = found.removesuffix("\n").split("\n")
        tree = _tree(Path(top), root / index, (root / objects).resolve(), env)
        return json.dumps([tree, head, folder, version("projinit")])
    except (_Unknown, OSError, ValueError, shutil.Error, PackageNotFoundError):
        return None


def content_key(root: Path, command: str, state: str | None = _UNMEASURED) -> str | None:
    """Return the key of a command on the content now, or None when there is none.

    A caller with several commands measures the state once and gives it.

    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    """
    if state == _UNMEASURED:
        state = content_state(root)
    return None if state is None else hashlib.sha256(json.dumps([state, command]).encode()).hexdigest()


def passed(root: Path, command: str, key: str | None) -> bool:
    """Return whether the command last passed on the content of this key.

    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    """
    path = state_file(root, _PASSED_FILE) if key is not None else None
    entry = read_state(path).get(command) if path is not None else None
    return isinstance(entry, dict) and entry.get("key") == key


def remember(root: Path, command: str, key: str, seconds: float) -> None:
    """Write that the command passed on the content of this key; failing to write changes nothing else.

    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    """
    path = state_file(root, _PASSED_FILE)
    if path is not None:
        entry = {"key": key, "date": date.today().isoformat(), "seconds": round(seconds, 1)}
        write_state(path, {**read_state(path), command: entry})


def forget(root: Path, command: str) -> None:
    """Drop what is written of a command that failed.

    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    """
    path = state_file(root, _PASSED_FILE)
    if path is None:
        return
    entries = read_state(path)
    if entries.pop(command, None) is not None:
        write_state(path, entries)
