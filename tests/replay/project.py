"""Prepare the ProjInit under test and build the throwaway project a scenario starts from.

@doc: knowledge/semantic/design/Replay.md#3-실행
"""

import io
import json
import os
import shlex
import shutil
import stat
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from projinit.system import is_windows, utf8_env
from tests.replay.process import Finished, clean_env, run_process, run_shell
from tests.replay.scenario import BASES_DIR, ProjectOptions, Scenario

REPOSITORY = Path(__file__).resolve().parents[2]
STEP_TIMEOUT = 300
_TEMPLATE_SUFFIX = ".tmpl"
_HOOKS = (".githooks/pre-commit", ".githooks/commit-msg")
_SETTINGS = {
    "user.name": "replay",
    "user.email": "replay@example.invalid",
    "commit.gpgsign": "false",
    "core.autocrlf": "false",
}


def _make_writable(function: Callable[[str], object], path: str, error: BaseException) -> None:
    try:
        os.chmod(path, stat.S_IRWXU)
        function(path)
    except OSError:
        # A temporary folder left behind must not change the outcome of a run.
        pass


def remove_tree(folder: Path) -> None:
    """Remove a temporary folder; git makes its objects read-only, which Windows refuses to delete.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    shutil.rmtree(folder, onexc=_make_writable)


class BuildError(Exception):
    """The ProjInit under test or a project could not be made.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """


@dataclass(frozen=True)
class Subject:
    """The ProjInit under test: its executable and the commit it comes from.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    executable: Path
    commit: str
    dirty: bool = False
    copy: Path | None = None

    @property
    def command(self) -> str:
        """The executable as a word of a shell command."""
        return shlex.quote(self.executable.as_posix())


@dataclass(frozen=True)
class Workspace:
    """A folder outside the repository with the project, the answer and, after the run, the hidden files.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    folder: Path
    subject: Subject
    base: str = ""

    @property
    def root(self) -> Path:
        return self.folder / "project"

    @property
    def answer(self) -> Path:
        return self.folder / "answer.txt"

    @property
    def hidden(self) -> Path:
        return self.folder / "hidden"

    def env(self) -> dict[str, str]:
        """Return the environment of setup, solutions and checks. An agent never gets it."""
        extra = {"PROJINIT": self.subject.executable.as_posix(), "PYTHON": Path(sys.executable).as_posix()}
        if self.base:
            extra |= {"BASE": self.base, "HIDDEN": self.hidden.as_posix(), "ANSWER": self.answer.as_posix()}
        return utf8_env(clean_env(extra))

    def remove(self) -> None:
        remove_tree(self.folder)


def _done(finished: Finished, what: str) -> str:
    if finished.returncode != 0:
        reason = "시간 초과" if finished.returncode is None else f"종료 코드 {finished.returncode}"
        raise BuildError(f"{what}: {reason}\n{finished.stdout}{finished.stderr}".rstrip())
    return finished.stdout


def _git(root: Path, *args: str) -> str:
    return _done(run_process(["git", *args], root, clean_env(), STEP_TIMEOUT), f"git {args[0]}")


def _executable(environment: Path) -> Path:
    return environment / "projinit.exe" if is_windows() else environment / "projinit"


def prepare_subject(ref: str | None = None) -> Subject:
    """Return the ProjInit of the working tree, or of a copy of the given commit with its own environment.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    if ref is None:
        executable = _executable(Path(sysconfig.get_path("scripts")))
        if not executable.is_file():
            raise BuildError(f"실행 파일 없음: {executable} (uv run으로 부른다)")
        dirty = bool(_git(REPOSITORY, "status", "--porcelain", "--", "src", "pyproject.toml", "uv.lock").strip())
        return Subject(executable, _git(REPOSITORY, "rev-parse", "HEAD").strip(), dirty)
    commit = _git(REPOSITORY, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").strip()
    archive = subprocess.run(["git", "archive", "--format=tar", commit], cwd=REPOSITORY, env=clean_env(), capture_output=True)
    if archive.returncode != 0:
        raise BuildError(f"git archive: {archive.stderr.decode('utf-8', errors='replace')}")
    copy = Path(tempfile.mkdtemp(prefix="replay-projinit-")).resolve()
    try:
        with tarfile.TarFile(fileobj=io.BytesIO(archive.stdout)) as tar:
            tar.extractall(copy, filter="data")
        _done(run_process(["uv", "sync", "--frozen", "--no-dev", "--quiet"], copy, clean_env(), STEP_TIMEOUT), "uv sync")
        executable = _executable(copy / ".venv" / ("Scripts" if is_windows() else "bin"))
        if not executable.is_file():
            raise BuildError(f"실행 파일 없음: {executable}")
    except BaseException:
        remove_tree(copy)
        raise
    return Subject(executable, commit, copy=copy)


def copy_files(source: Path, target: Path) -> None:
    """Copy a folder of text files with LF line ends, dropping the .tmpl suffix that hides code from our checkers.

    @doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
    """
    for path in sorted(source.rglob("*")) if source.is_dir() else []:
        if path.is_file() and path.name != ".DS_Store":
            goal = target / path.relative_to(source)
            goal = goal.with_name(goal.name.removesuffix(_TEMPLATE_SUFFIX))
            goal.parent.mkdir(parents=True, exist_ok=True)
            goal.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))


def require_own_repository(root: Path) -> None:
    """Raise BuildError unless the folder is the root of its own git repository, outside this one.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    if root.resolve().is_relative_to(REPOSITORY):
        raise BuildError(f"ProjInit 저장소 안이라 멈춘다: {root}")
    if (root / ".git").is_symlink():
        raise BuildError(f".git이 심볼릭 링크라 커밋하지 않고 멈춘다: {root}")
    top = Path(_git(root, "rev-parse", "--show-toplevel").strip())
    git_dir = Path(_git(root, "rev-parse", "--absolute-git-dir").strip())
    if not (top.is_dir() and top.samefile(root) and (root / ".git").is_dir() and git_dir.samefile(root / ".git")):
        raise BuildError(f"저장소의 루트가 아니라 커밋하지 않고 멈춘다: {root} (git이 보는 루트: {top})")


def commit_start(root: Path) -> str:
    """Commit everything as the state the agent starts from and return the commit.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    require_own_repository(root)
    _git(root, "add", "-A")
    # Windows has no executable bit, so the hooks need it in the index.
    _git(root, "update-index", "--chmod=+x", *_HOOKS)
    # Some scenarios start from a state that the checks refuse on purpose.
    _git(root, "commit", "-q", "--no-verify", "-m", "M0-T1: 시작 상태")
    return _git(root, "rev-parse", "HEAD").strip()


def _init_repository(root: Path) -> None:
    _git(root, "init", "-q", "-b", "main")


def _use_subject(root: Path, subject: Subject) -> None:
    path = root / "projinit.toml"
    text = path.read_text(encoding="utf-8")
    if "[projinit]\n" not in text:
        raise BuildError("projinit.toml에 [projinit]이 없음")
    line = f"[projinit]\ncommand = {json.dumps(subject.command)}\n"
    path.write_text(text.replace("[projinit]\n", line, 1), encoding="utf-8", newline="\n")


def build_workspace(scenario: Scenario, options: ProjectOptions, agent: str, subject: Subject) -> Workspace:
    """Build and commit the project a scenario starts from, in a new temporary folder.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    # The agent sees this path, so it must not name the scenario.
    workspace = Workspace(Path(tempfile.mkdtemp(prefix="work-")).resolve(), subject)
    try:
        root = workspace.root
        root.mkdir()
        _init_repository(root)
        require_own_repository(root)
        for key, value in _SETTINGS.items():
            _git(root, "config", key, value)

        def projinit(*args: str) -> None:
            _done(run_process([str(subject.executable), *args], root, workspace.env(), STEP_TIMEOUT), f"projinit {args[0]}")

        def shell(command: str, what: str) -> None:
            _done(run_shell(command, root, workspace.env(), STEP_TIMEOUT), what)

        projinit("init", "--agent", agent, *(["--team"] if options.team else []))
        _use_subject(root, subject)
        projinit("init", "--refresh-common")
        if options.base:
            base = BASES_DIR / options.base
            copy_files(base / "files", root)
            shell((base / "setup.sh").read_text(encoding="utf-8"), f"{options.base}/setup.sh")
        copy_files(scenario.folder / "files", root)
        for command in options.setup:
            shell(command, f"setup: {command.splitlines()[0]}")
        base_commit = commit_start(root)
        workspace.answer.write_text("", encoding="utf-8", newline="\n")
        return Workspace(workspace.folder, subject, base_commit)
    except BaseException:
        workspace.remove()
        raise
