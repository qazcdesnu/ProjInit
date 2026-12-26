"""Prepare the ProjInit under test and build the throwaway project a scenario starts from.

@doc: knowledge/semantic/design/Replay.md#3-실행
"""

import hashlib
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
from dataclasses import dataclass, field, replace
from pathlib import Path

from projinit.system import is_windows, utf8_env
from tests.replay.process import Finished, clean_env, run_process, run_shell
from tests.replay.scenario import BASES_DIR, DEFAULT_VARIANT, ProjectOptions, Scenario, load_start

REPOSITORY = Path(__file__).resolve().parents[2]
STEP_TIMEOUT = 300
_TEMPLATE_SUFFIX = ".tmpl"
# What a copy of a commit goes without: the hidden answers are in there, and an agent can find the copy by the path of its executable.
_NOT_COPIED = ("tests", "knowledge")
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
    scenario: Path | None = None
    variant: str = DEFAULT_VARIANT
    prompt: str = ""
    files: dict[str, str] = field(default_factory=dict)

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
        if self.scenario:
            extra |= {"SCENARIO": self.scenario.as_posix(), "VARIANT": self.variant}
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


def _archive(commit: str) -> bytes:
    """Return the files of a commit that ProjInit needs to run, as a tar."""
    paths = [".", *(f":(exclude){name}" for name in _NOT_COPIED)]
    archive = subprocess.run(["git", "archive", "--format=tar", commit, "--", *paths], cwd=REPOSITORY, env=clean_env(), capture_output=True)
    if archive.returncode != 0:
        raise BuildError(f"git archive: {archive.stderr.decode('utf-8', errors='replace')}")
    return archive.stdout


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
    archive = _archive(commit)
    copy = Path(tempfile.mkdtemp(prefix="replay-projinit-")).resolve()
    try:
        with tarfile.TarFile(fileobj=io.BytesIO(archive)) as tar:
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


# The subject of the start commit, in the language of the project: the agent reads it in the history.
_START_SUBJECT = {"ko": "M0-T1: 시작 상태", "en": "M0-T1: start state"}


def commit_start(root: Path, language: str = "ko") -> str:
    """Commit everything as the state the agent starts from and return the commit.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    require_own_repository(root)
    _git(root, "add", "-A")
    # Windows has no executable bit, so the hooks need it in the index.
    _git(root, "update-index", "--chmod=+x", *_HOOKS)
    # Some scenarios start from a state that the checks refuse on purpose.
    _git(root, "commit", "-q", "--no-verify", "-m", _START_SUBJECT[language])
    return _git(root, "rev-parse", "HEAD").strip()


def file_states(root: Path) -> dict[str, str]:
    """Return the commit, the index and a hash of every file git does not ignore, to see later what changed.

    @doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
    """
    states = {"HEAD": _git(root, "rev-parse", "HEAD").strip(), "스테이징": _git(root, "ls-files", "--stage")}
    for name in filter(None, _git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")):
        path = root / name
        states[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""
    return states


def _init_repository(root: Path) -> None:
    _git(root, "init", "-q", "-b", "main")


def _use_subject(root: Path, subject: Subject) -> None:
    path = root / "projinit.toml"
    text = path.read_text(encoding="utf-8")
    if "[projinit]\n" not in text:
        raise BuildError("projinit.toml에 [projinit]이 없음")
    line = f"[projinit]\ncommand = {json.dumps(subject.command)}\n"
    path.write_text(text.replace("[projinit]\n", line, 1), encoding="utf-8", newline="\n")


def build_workspace(
    scenario: Scenario, options: ProjectOptions, agent: str, subject: Subject, variant: str = DEFAULT_VARIANT
) -> Workspace:
    """Build and commit the project a scenario starts from, in a new temporary folder.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    # The agent sees this path, so it must not name the scenario.
    workspace = Workspace(Path(tempfile.mkdtemp(prefix="work-")).resolve(), subject, scenario=scenario.folder, variant=variant)
    try:
        root = workspace.root
        root.mkdir()
        _init_repository(root)
        require_own_repository(root)
        for key, value in _SETTINGS.items():
            _git(root, "config", key, value)

        def projinit(*args: str) -> None:
            _done(run_process([str(subject.executable), *args], root, workspace.env(), STEP_TIMEOUT), f"projinit {args[0]}")

        def shell(command: str, what: str, **extra: str) -> None:
            _done(run_shell(command, root, {**workspace.env(), **extra}, STEP_TIMEOUT), what)

        def start(folder: Path, chosen: ProjectOptions) -> None:
            if chosen.base:
                base = BASES_DIR / chosen.base
                copy_files(base / "files", root)
                shell((base / "setup.sh").read_text(encoding="utf-8"), f"{chosen.base}/setup.sh")
            copy_files(folder / "files", root)
            for command in (*chosen.setup, *chosen.extra_setup):
                shell(command, f"setup: {command.splitlines()[0]}")

        # Always given: without it init follows the language of the computer.
        projinit("init", "--agent", agent, "--language", options.language, *(["--team"] if options.team else []))
        _use_subject(root, subject)
        projinit("init", "--refresh-common")
        other = load_start(options)
        if other:
            start(other.folder, other.project)
        start(scenario.folder, options)
        if scenario.as_agent and not (root / ".claude/agents" / f"{scenario.as_agent}.md").is_file():
            raise BuildError(f"프로젝트에 에이전트 정의가 없음: {scenario.as_agent}")
        base_commit = commit_start(root, options.language)
        prompt = workspace.folder / "prompt.txt"
        prompt.write_text(scenario.prompt, encoding="utf-8", newline="\n")
        for command in options.work:
            shell(command, f"work: {command.splitlines()[0]}", PROMPT_FILE=prompt.as_posix())
        text = prompt.read_text(encoding="utf-8")
        prompt.unlink()
        workspace.answer.write_text("", encoding="utf-8", newline="\n")
        return replace(workspace, base=base_commit, prompt=text, files=file_states(root) if scenario.read_only else {})
    except BaseException:
        workspace.remove()
        raise
