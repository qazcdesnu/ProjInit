"""Small JSON files ProjInit keeps in the git folder: never committed, and apart for each worktree.

@doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
"""

import json
import os
import subprocess
from pathlib import Path

from projinit.managed import git_env


def state_file(root: Path, name: str) -> Path | None:
    """Return the path of a state file in the git folder of this worktree, or None outside git.

    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    @doc: knowledge/semantic/design/LongRun.md#83-구현
    """
    try:
        found = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--git-dir"], capture_output=True, encoding="utf-8", env=git_env()
        )
    except (OSError, ValueError):
        return None
    folder = found.stdout.strip()
    return root / folder / "projinit" / name if found.returncode == 0 and folder else None


def read_state(path: Path) -> dict[str, object]:
    """Return the object a state file holds; a missing, unreadable or malformed file is empty.

    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    @doc: knowledge/semantic/design/LongRun.md#83-구현
    """
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return {}
    return state if isinstance(state, dict) else {}


def write_state(path: Path, state: dict[str, object]) -> bool:
    """Replace a state file in one step and say whether it worked.

    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    @doc: knowledge/semantic/design/LongRun.md#83-구현
    """
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8", newline="\n")
        temporary.replace(path)
    except (OSError, ValueError):
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        return False
    return True
