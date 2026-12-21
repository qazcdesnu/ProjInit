"""Managed files: their base copies, user modifications and the upgrade questions.

@doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
"""

import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from projinit.config import CONFIG_FILE, Project
from projinit.template import AGENTS_DIR, common_files, render_common, render_values, team_agent_files

# @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
BASE_DIR = ".projinit/base"
# @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
QUESTIONS_DOC = ".projinit/questions.md"
# @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
FIXED_FILES = (".githooks/.gitattributes", ".githooks/pre-commit", ".githooks/commit-msg", ".github/workflows/verify.yml", ".github/workflows/projinit-upgrade.yml")

_CONFLICT_RE = re.compile(r"^(<{7} |={7}$|>{7} )", re.MULTILINE)
_QUESTION_RE = re.compile(r"^- `([^`]+)`: ([^.]+)\. (.+)$")
_QUESTIONS_HEAD = (
    "# 갱신 질문\n\n"
    "ProjInit 갱신이 사용자 수정을 다시 고치거나 지우기 전에 묻는 것이다. "
    "질문마다 사용자에게 묻고, 답을 사건 기록에 `사용자 결정`으로 적고, 답대로 파일을 고친 뒤 그 질문 줄을 지운다. "
    "새 템플릿은 `.projinit/base/<경로>`에 있다. 질문이 남아 있으면 검사가 막는다.\n\n"
)


def git_env() -> dict[str, str]:
    """Return the environment without the variables a git hook sets for its own repository.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """
    return {key: value for key, value in os.environ.items() if key not in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")}


def is_fixed(relative: str) -> bool:
    """Return whether a managed file is fixed (users may not change it).

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """
    return relative in FIXED_FILES or relative.startswith(f"{AGENTS_DIR}/")


def managed_texts(project: Project) -> dict[str, str]:
    """Return the new text of every managed file.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
    """
    values = render_values(project.config)
    texts = {relative: render_common(relative, project.config, values) for relative in common_files(project.config)}
    texts.update(team_agent_files(project))
    return texts


def read_base(root: Path, relative: str) -> str | None:
    """Return the base copy of a managed file, or None.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """
    path = root / BASE_DIR / relative
    return path.read_text(encoding="utf-8") if path.is_file() else None


def write_base(root: Path, relative: str, text: str) -> None:
    """Write the base copy of a managed file.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """
    path = root / BASE_DIR / relative
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def remove_base(root: Path, relative: str) -> None:
    """Remove the base copy of a file that is no longer managed.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """
    path = root / BASE_DIR / relative
    if path.is_file():
        path.unlink()


def _lf(data: bytes) -> bytes:
    # A checkout on Windows may hold CRLF where the commit holds LF.
    return data.replace(b"\r\n", b"\n")


def written_by_projinit(root: Path, relative: str, strict: bool) -> bool:
    """Return whether a managed file without a base copy can be taken as written by ProjInit.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """
    path = root / relative
    shown = subprocess.run(["git", "-C", str(root), "show", f"HEAD:{relative}"], capture_output=True, env=git_env())
    if shown.returncode != 0 or not path.is_file() or _lf(path.read_bytes()) != _lf(shown.stdout):
        return False
    if not strict:
        return True
    last = subprocess.run(
        ["git", "-C", str(root), "log", "-1", "--format=%H", "--", relative], capture_output=True, env=git_env(), encoding="utf-8"
    ).stdout.strip()
    if not last:
        return False
    touched = subprocess.run(
        ["git", "-C", str(root), "show", "--name-only", "--format=", last], capture_output=True, env=git_env(), encoding="utf-8"
    ).stdout.splitlines()
    return CONFIG_FILE in touched


def has_conflict_markers(text: str) -> bool:
    """Return whether a text holds git conflict markers.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """
    return bool(_CONFLICT_RE.search(text))


def merge_texts(user: str, base: str, new: str, relative: str) -> tuple[str, bool]:
    """Merge the user's changes onto the new text; return the result and whether it conflicts.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @doc: knowledge/semantic/design/Upgrade.md#7-3-way-병합과-충돌
    """
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, text in (("user", user), ("base", base), ("new", new)):
            path = Path(folder) / name
            path.write_text(text, encoding="utf-8", newline="\n")
            paths.append(str(path))
        merged = subprocess.run(
            ["git", "merge-file", "-p", "-L", "프로젝트", "-L", "기준본", "-L", "새 템플릿", *paths],
            capture_output=True,
            encoding="utf-8",
        )
    if merged.returncode < 0 or merged.returncode > 127:
        raise RuntimeError(f"git merge-file 실패: {merged.stderr.strip()}")
    result, conflict = merged.stdout, merged.returncode > 0
    if not conflict and relative.endswith(".json"):
        try:
            json.loads(result)
        except ValueError:
            conflict = True
    return result, conflict


@dataclass(frozen=True)
class Question:
    """One upgrade question about a user modification.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """

    path: str
    kind: str
    choices: str


def read_questions(root: Path) -> list[tuple[int, Question]]:
    """Return the open questions with their line numbers.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
    """
    path = root / QUESTIONS_DOC
    if not path.is_file():
        return []
    found = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        match = _QUESTION_RE.match(line.rstrip())
        if match:
            found.append((number, Question(*match.groups())))
    return found


def add_questions(root: Path, questions: list[Question]) -> None:
    """Add questions to the question document, replacing older ones for the same path.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """
    if not questions:
        return
    kept = {question.path: question for _, question in read_questions(root)}
    for question in questions:
        kept[question.path] = question
    lines = [f"- `{question.path}`: {question.kind}. {question.choices}" for question in kept.values()]
    path = root / QUESTIONS_DOC
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_QUESTIONS_HEAD + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
