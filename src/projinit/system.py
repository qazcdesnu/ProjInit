"""What differs between operating systems: stream encoding, the shell, and ending a process tree.

@doc: knowledge/semantic/design/Package.md#10-운영체제
"""

import os
import shutil
import signal
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

_COMMAND_ENV = "PROJINIT_SHELL_COMMAND"
# The command travels in the environment because sh on Windows undoes the backslashes and quotes of its command line.
_RUN_COMMAND = f'projinit_command=${_COMMAND_ENV}; unset {_COMMAND_ENV}; eval "$projinit_command"'


def is_windows() -> bool:
    """Return whether this is native Windows.

    @doc: knowledge/semantic/design/Package.md#10-운영체제
    """
    return sys.platform == "win32"


def use_utf8_streams() -> None:
    """Switch the standard streams to UTF-8 whatever the system encoding is, keeping how each treats bad characters.

    @doc: knowledge/semantic/design/Package.md#10-운영체제
    """
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        # Streams replaced by a caller (a test's StringIO) have no encoding to change.
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors=stream.errors)


def utf8_env(env: Mapping[str, str]) -> dict[str, str]:
    """Return an environment that makes a Python child process use UTF-8 for its standard streams.

    @doc: knowledge/semantic/design/Package.md#10-운영체제
    """
    return {**env, "PYTHONIOENCODING": "utf-8"}


def find_sh() -> str | None:
    """Return the sh to run commands with: on Windows the one on PATH, else the one in the git installation, else None.

    @doc: knowledge/semantic/design/Package.md#10-운영체제
    """
    if not is_windows():
        return "sh"
    found = shutil.which("sh")
    if found is not None:
        return found
    try:
        shown = subprocess.run(["git", "--exec-path"], capture_output=True, encoding="utf-8", errors="replace")
    except OSError:
        return None
    if shown.returncode != 0 or not shown.stdout.strip():
        return None
    for folder in Path(shown.stdout.strip()).parents:
        # bin/sh.exe comes first because it also puts the tools next to it (grep, sed) on PATH.
        for relative in ("bin/sh.exe", "usr/bin/sh.exe"):
            if (folder / relative).is_file():
                return str(folder / relative)
    return None


def shell_arguments(command: str, env: Mapping[str, str] | None = None) -> dict[str, object]:
    """Return the subprocess arguments (args, shell, env) that run a shell command with sh.

    Without an sh on Windows the system shell runs it.

    @doc: knowledge/semantic/design/Package.md#10-운영체제
    """
    sh = find_sh() if is_windows() else None
    if sh is None:
        return {"args": command, "shell": True, "env": env}
    base = os.environ if env is None else env
    return {"args": [sh, "-c", _RUN_COMMAND], "shell": False, "env": {**base, _COMMAND_ENV: command}}


def end_process_tree(process: subprocess.Popen[bytes]) -> None:
    """End a process started in its own session together with its children, and wait for it.

    @doc: knowledge/semantic/design/Package.md#10-운영체제
    """
    try:
        if is_windows():
            done = subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True)
            ended = done.returncode == 0
        else:
            os.killpg(process.pid, signal.SIGKILL)
            ended = True
    except OSError:
        ended = False
    if not ended:
        process.kill()
    process.wait()
