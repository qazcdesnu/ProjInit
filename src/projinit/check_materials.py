"""Verify the material folders: legacy files listed and left as they were, private and data files kept out of git.

@doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
"""

import argparse
import fnmatch
import subprocess
import sys
from pathlib import Path

from projinit.config import ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem, display_path, extract_links, is_external, resolve_link, problem_count
from projinit.lang import t

# @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
REFERENCE_DOC = "Reference.md"
# @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
LEGACY_DOC = "Legacy.md"
# File name globs that look like secrets, matched without case against the name alone.
# @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
# @doc: knowledge/semantic/design/Materials.md#3-폴더의-뜻과-비밀값의-자리
SECRET_PATTERNS = (".env", ".env.*", "*.pem", "*.key", "*.p12", "id_rsa*", "*credential*", "*secret*", "*token*", "*.session", "session*.json", "*cookie*")
# @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
SECRET_NOTE_LIMIT = 5


def material_files(folder: Path) -> list[Path]:
    """Return the files under a material folder, outside .git, sorted.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    if not folder.is_dir():
        return []
    return sorted(path for path in folder.rglob("*") if path.is_file() and ".git" not in path.relative_to(folder).parts)


def unlisted_files(folder: Path, list_doc: Path) -> list[Path]:
    """Return the files of a material folder that the list document does not link.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    files = material_files(folder)
    if not list_doc.is_file():
        return files
    linked = {
        resolve_link(link)[0]
        for link in extract_links(list_doc.resolve(), list_doc.read_text(encoding="utf-8"))
        if not is_external(link.target)
    }
    top = folder.resolve()
    return [
        path
        for path in files
        if not any(candidate in linked for candidate in (path.resolve(), *path.resolve().parents) if candidate.is_relative_to(top))
    ]


def check_listed(project: Project) -> list[Problem]:
    """Report legacy files that the legacy list document does not link.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    files = material_files(project.legacy_dir)
    if not files:
        return []
    list_doc = project.doc_path(LEGACY_DOC)
    shown = display_path(list_doc, project.root)
    if not list_doc.is_file():
        return [Problem(files[0], 1, t("목록 문서 없음: {shown}", shown=shown))]
    return [
        Problem(path, 1, t("목록 문서에 없는 자료: {shown}에 링크 필요", shown=shown))
        for path in unlisted_files(project.legacy_dir, list_doc)
    ]


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, encoding="utf-8")


def check_legacy_frozen(project: Project) -> list[Problem]:
    """Report changes inside legacy projects already committed to HEAD.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    root = project.root
    legacy = project.config.legacy.strip("/")
    listed = _git(root, "ls-tree", "--name-only", "HEAD", f"{legacy}/")
    if listed.returncode != 0:
        return []
    committed = {line for line in listed.stdout.splitlines() if line}
    if not committed:
        return []
    status = _git(root, "-c", "core.quotePath=false", "status", "--porcelain", "--untracked-files=all", "--", f"{legacy}/")
    problems = []
    for line in status.stdout.splitlines():
        for relative in line[3:].split(" -> "):
            if any(relative == folder or relative.startswith(f"{folder}/") for folder in committed):
                problems.append(Problem(root / relative, 1, t("커밋된 기존 프로젝트를 바꿈: 기존 프로젝트는 고치지 않는다")))
    return problems


def _kept_out(project: Project, folder: Path, name: str, tracked_message: str, unignored_message: str) -> list[Problem]:
    root = project.root
    files = material_files(folder)
    if not files or _git(root, "rev-parse", "--is-inside-work-tree").returncode != 0:
        return []
    tracked = _git(root, "-c", "core.quotePath=false", "ls-files", "--", f"{name}/").stdout.splitlines()
    problems = [Problem(root / path, 1, tracked_message) for path in tracked if path]
    relative = [path.relative_to(root).as_posix() for path in files]
    ignored = subprocess.run(
        ["git", "-C", str(root), "check-ignore", "--no-index", "-z", "--stdin"],
        # Bytes, because text input turns line ends into \r\n on Windows and git then sees other names.
        input="\0".join(relative).encode("utf-8"),
        capture_output=True,
    ).stdout.decode("utf-8").split("\0")
    if set(relative) - set(ignored):
        problems.append(Problem(folder, 1, unignored_message))
    return problems


def check_private(project: Project) -> list[Problem]:
    """Report private files that git does not ignore or already tracks.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    private = project.config.private.strip("/")
    return _kept_out(
        project,
        project.private_dir,
        private,
        t("로컬 자료가 git에 추적됨: git rm --cached로 빼고 커밋하지 않는다"),
        t("로컬 자료가 git에서 빠지지 않음: .gitignore에 /{private}/를 더한다", private=private),
    )


def check_data(project: Project) -> list[Problem]:
    """Report data folder files that git does not ignore or already tracks.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    data = project.config.data.strip("/")
    if project.data_dir is None:
        return []
    return _kept_out(
        project,
        project.data_dir,
        data,
        t("데이터가 git에 추적됨: git rm --cached로 빼고 커밋하지 않는다"),
        t("데이터 폴더가 git에서 빠지지 않음: .gitignore에 /{data}/를 더한다", data=data),
    )


def secret_like_files(project: Project) -> list[Path]:
    """Return the files of the private and data folders whose names look like secrets, without reading them.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    found: set[Path] = set()
    for folder in (project.private_dir, project.data_dir):
        if folder is None:
            continue
        for path in material_files(folder):
            name = path.name.lower()
            if any(fnmatch.fnmatchcase(name, pattern) for pattern in SECRET_PATTERNS):
                found.add(path)
    return sorted(found)


def secret_notes(project: Project) -> list[str]:
    """Return the lines that ask to move secret-looking files out of the repository, or an empty list.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    files = secret_like_files(project)
    if not files:
        return []
    lines = [t("비밀값처럼 보이는 파일 {count}개: 에이전트가 읽으면 모델로 전송된다. 저장소 밖(사용자 설정 폴더나 비밀 보관소)으로 옮긴다.", count=len(files))]
    lines += [f"- {display_path(path, project.root)}" for path in files[:SECRET_NOTE_LIMIT]]
    if len(files) > SECRET_NOTE_LIMIT:
        lines.append(t("- … 외 {count}개", count=len(files) - SECRET_NOTE_LIMIT))
    return lines


def check_nested_git(project: Project) -> list[Problem]:
    """Report .git entries under the legacy folder.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    if not project.legacy_dir.is_dir():
        return []
    return [Problem(path, 1, t("기존 프로젝트 안의 .git: 빼고 넣는다")) for path in sorted(project.legacy_dir.rglob(".git"))]


def main(argv: list[str] | None = None) -> int:
    """Run every material folder check and print problems; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    root = parser.parse_args(argv).root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    problems = check_listed(project) + check_legacy_frozen(project) + check_private(project) + check_data(project) + check_nested_git(project)
    for problem in problems:
        print(problem.format(root))
    # Notes only: a name can look like a secret without being one, so they never change the exit code.
    for line in secret_notes(project):
        print(line)
    if problems:
        print(problem_count("check_materials", len(problems)))
        return 1
    counts = (len(material_files(project.reference_dir)), len(material_files(project.legacy_dir)))
    print(t("check_materials: 통과 (참고 자료 {reference}개, 기존 프로젝트 파일 {legacy}개)", reference=counts[0], legacy=counts[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
