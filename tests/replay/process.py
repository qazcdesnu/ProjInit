"""Child processes of a replay: which environment they see, their time limit, and ending them.

@doc: knowledge/semantic/design/Replay.md#3-실행
"""

import os
import subprocess
import tempfile
import threading
import time
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from projinit.system import end_process_tree, shell_arguments

# A git hook, an agent session or a CI check that started the runner leaves these behind; API keys would be billed.
_DROPPED_PREFIXES = ("GIT_", "CLAUDE", "CODEX_", "ANTIGRAVITY_", "ANTHROPIC_", "PROJINIT")
_DROPPED = {
    "AI_AGENT", "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY", "VIRTUAL_ENV",
    "BASE", "HIDDEN", "ANSWER", "SCENARIO", "VARIANT", "PROMPT_FILE",
}
_KEPT = {"CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_GIT_BASH_PATH", "CODEX_HOME"}

_running: set[subprocess.Popen[bytes]] = set()
_lock = threading.Lock()
_stopping = threading.Event()


@dataclass(frozen=True)
class Finished:
    """How a process ended; the exit code is None when the time limit ended it.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    returncode: int | None
    stdout: str
    stderr: str
    seconds: float


def clean_env(extra: Mapping[str, str] | None = None) -> dict[str, str]:
    """Return the environment without outer git, agent session and API key variables, plus the extra ones.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    kept = {
        key: value
        for key, value in os.environ.items()
        if key in _KEPT or not (key in _DROPPED or key.startswith(_DROPPED_PREFIXES))
    }
    # Judging runs the project's code, and its bytecode would look like files the agent left.
    return {**kept, "PYTHONDONTWRITEBYTECODE": "1", **(extra or {})}


def _run(arguments: dict[str, object], cwd: Path, timeout: float, stdin: str) -> Finished:
    with tempfile.TemporaryFile() as source, tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        source.write(stdin.encode("utf-8"))
        source.seek(0)
        started = time.monotonic()
        with _lock:
            if _stopping.is_set():
                raise KeyboardInterrupt
            process = subprocess.Popen(**arguments, cwd=cwd, stdin=source, stdout=out, stderr=err, start_new_session=True)
            _running.add(process)
        try:
            returncode = process.wait(timeout)
        except subprocess.TimeoutExpired:
            end_process_tree(process)
            returncode = None
        except BaseException:
            # The process has its own session, so Ctrl-C does not reach it.
            end_process_tree(process)
            raise
        finally:
            with _lock:
                _running.discard(process)
        seconds = time.monotonic() - started
        texts = []
        for stream in (out, err):
            stream.seek(0)
            texts.append(stream.read().decode("utf-8", errors="replace").replace("\r\n", "\n"))
        return Finished(returncode, texts[0], texts[1], seconds)


def run_process(command: list[str], cwd: Path, env: Mapping[str, str], timeout: float, stdin: str = "") -> Finished:
    """Run a program with a time limit that also ends its children.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    return _run({"args": command, "env": dict(env)}, cwd, timeout, stdin)


def run_shell(command: str, cwd: Path, env: Mapping[str, str], timeout: float) -> Finished:
    """Run a shell command with sh and a time limit that also ends its children.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    return _run(shell_arguments(command, env), cwd, timeout, "")


def stop_all() -> None:
    """End every running process and refuse new ones, for a run the user interrupted.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    with _lock:
        _stopping.set()
        running = list(_running)
    for process in running:
        end_process_tree(process)
