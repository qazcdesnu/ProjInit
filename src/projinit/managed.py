"""Managed files: their base copies, user modifications and the upgrade questions.

@doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
"""

from dataclasses import dataclass
from pathlib import Path

from projinit.config import Project

# @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
# @stub: M14-T2
BASE_DIR = ".projinit/base"
# @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
# @stub: M14-T2
QUESTIONS_DOC = ".projinit/questions.md"
# @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
# @stub: M14-T2
FIXED_FILES = (".githooks/pre-commit", ".githooks/commit-msg", ".github/workflows/verify.yml")


def is_fixed(relative: str) -> bool:
    """Return whether a managed file is fixed (users may not change it).

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @stub: M14-T2
    """
    raise NotImplementedError


def managed_texts(project: Project) -> dict[str, str]:
    """Return the new text of every managed file.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
    @stub: M14-T2
    """
    raise NotImplementedError


def read_base(root: Path, relative: str) -> str | None:
    """Return the base copy of a managed file, or None.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @stub: M14-T2
    """
    raise NotImplementedError


def write_base(root: Path, relative: str, text: str) -> None:
    """Write the base copy of a managed file.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @stub: M14-T2
    """
    raise NotImplementedError


def remove_base(root: Path, relative: str) -> None:
    """Remove the base copy of a file that is no longer managed.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @stub: M14-T2
    """
    raise NotImplementedError


def written_by_projinit(root: Path, relative: str, strict: bool) -> bool:
    """Return whether a managed file without a base copy can be taken as written by ProjInit.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @stub: M14-T2
    """
    raise NotImplementedError


def has_conflict_markers(text: str) -> bool:
    """Return whether a text holds git conflict markers.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @stub: M14-T4
    """
    raise NotImplementedError


def merge_texts(user: str, base: str, new: str, relative: str) -> tuple[str, bool]:
    """Merge the user's changes onto the new text; return the result and whether it conflicts.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @stub: M14-T4
    """
    raise NotImplementedError


@dataclass(frozen=True)
class Question:
    """One upgrade question about a user modification.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @stub: M14-T2
    """

    path: str
    kind: str
    choices: str


def read_questions(root: Path) -> list[tuple[int, Question]]:
    """Return the open questions with their line numbers.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
    @stub: M14-T2
    """
    raise NotImplementedError


def add_questions(root: Path, questions: list[Question]) -> None:
    """Add questions to the question document, replacing older ones for the same path.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @stub: M14-T2
    """
    raise NotImplementedError
