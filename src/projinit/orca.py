"""Everything that knows Orca: the two files Orca reads from a repository, and the adapter that looks for its CLI.

@doc: knowledge/semantic/design/Orca.md#2-orca가-읽는-파일
@doc: knowledge/semantic/design/Orca.md#5-실행기-어댑터
"""

import re
import shutil
import subprocess
import sys
from dataclasses import dataclass

from projinit.lang import words

# @doc: knowledge/semantic/design/Orca.md#21-orcayaml
ORCA_YAML = "orca.yaml"
# @doc: knowledge/semantic/design/Orca.md#22-worktreeinclude
WORKTREE_INCLUDE = ".worktreeinclude"

_VERSION_RE = re.compile(r"v?(\d+\.\d+\.\d+\S*)")
_TIMEOUT_SECONDS = 10


def orca_yaml(command: str) -> str:
    """Return the text of orca.yaml for a project whose projinit runs with the given command.

    @doc: knowledge/semantic/design/Orca.md#21-orcayaml
    """
    return (
        f"{words().orca_yaml_text}\n"
        "scripts:\n"
        "  setup: |\n"
        f"    {command} worktree setup\n"
        "  archive: |\n"
        f"    {command} worktree archive || true\n"
        "setupAgentStartupPolicy: wait-for-setup\n"
    )


def worktree_include() -> str:
    """Return the text of .worktreeinclude: instructions only, so nothing is copied until the user adds a path.

    @doc: knowledge/semantic/design/Orca.md#22-worktreeinclude
    """
    return words().orca_include_text


@dataclass(frozen=True)
class OrcaStatus:
    """Whether the Orca CLI is installed, and its version when it could be read.

    @doc: knowledge/semantic/design/Orca.md#5-실행기-어댑터
    """

    installed: bool
    version: str = ""


def orca_executable(platform: str = sys.platform) -> str:
    """Return the name of the Orca CLI on a platform.

    @doc: knowledge/semantic/design/Orca.md#5-실행기-어댑터
    """
    return "orca-ide" if platform.startswith("linux") else "orca"


def orca_status() -> OrcaStatus:
    """Look for the Orca CLI and read its version; a missing or failing CLI is not an error.

    @doc: knowledge/semantic/design/Orca.md#5-실행기-어댑터
    """
    path = shutil.which(orca_executable())
    if path is None:
        return OrcaStatus(False)
    try:
        shown = subprocess.run(
            [path, "--version"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.TimeoutExpired):
        return OrcaStatus(True)
    match = _VERSION_RE.fullmatch(shown.stdout.strip()) if shown.returncode == 0 else None
    return OrcaStatus(True, match.group(1) if match else "")
