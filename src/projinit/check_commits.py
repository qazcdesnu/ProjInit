"""Verify commit messages, work branch names and pull request titles against the work-ID conventions.

@doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
"""

import argparse
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

from projinit.check_tasks import read_work_items
from projinit.config import ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem, problem_count
from projinit.lang import t, words
from projinit.signals import normalize, report_signals

# @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
SUBJECT_MAX_LENGTH = 72
# @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
GIT_SUBJECT_PREFIXES = ("Merge ", "Revert ", "fixup! ", "squash! ")

_ID = r"M\d+-T\d+|[IH]\d+"
_BRANCH_RE = re.compile(r"^(m\d+-t\d+|[ih]\d+)((?:-[a-z0-9]+)+)$")
_MILESTONE_BRANCH_RE = re.compile(r"^(m\d+)((?:-[a-z0-9]+)+)$")
_MILESTONE_TITLE_RE = re.compile(r"^(M\d+): (\S.*)$")
# Field and record separators that cannot appear in commit messages.
_FIELD_SEP, _RECORD_SEP = "\x1f", "\x1e"


def work_statuses(project: Project) -> dict[str, str]:
    """Map every roadmap task and issue ID to its status mark, a record fragment counting as its status.

    @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
    @doc: knowledge/semantic/design/Records.md#92-검사기가-보는-상태
    """
    return {item.id: item.status for item in read_work_items(project)}


def parse_subject(subject: str) -> tuple[list[str], bool, str] | None:
    """Split a subject line into its work IDs, in-progress mark and summary, or return None if malformed.

    @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
    """
    mark = re.escape(words().in_progress_mark)
    match = re.match(rf"^((?:{_ID})(?:, (?:{_ID}))*)({mark})?: (\S.*)$", subject)
    if not match:
        return None
    return match.group(1).split(", "), match.group(2) is not None, match.group(3)


def check_message(
    message: str, statuses: dict[str, str], require_started: bool, is_pr_title: bool = False
) -> list[str]:
    """Return the convention violations of one commit message or pull request title.

    @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
    """
    lines = [line.rstrip() for line in message.splitlines() if not line.startswith("#")]
    while lines and not lines[-1]:
        lines.pop()
    while lines and not lines[0]:
        lines.pop(0)
    if not lines:
        return [t("빈 커밋 메시지")]
    subject = lines[0]
    if subject.startswith(GIT_SUBJECT_PREFIXES):
        return []
    problems = []
    if len(subject) > SUBJECT_MAX_LENGTH:
        problems.append(t("제목 줄이 {subject_max_length}자를 넘음 ({count}자)", subject_max_length=SUBJECT_MAX_LENGTH, count=len(subject)))
    if len(lines) > 1 and lines[1]:
        problems.append(t("제목 다음 줄은 비어 있어야 함"))
    parsed = parse_subject(subject)
    if parsed is None:
        problems.append(t("제목 형식 오류: '<작업 ID>[, <작업 ID>…][{in_progress_mark}]: <요약>'이어야 함", in_progress_mark=words().in_progress_mark))
        return problems
    ids, in_progress, summary = parsed
    if in_progress and is_pr_title:
        problems.append(t("PR 제목에는 {in_progress_mark}을 붙이지 않음", in_progress_mark=words().in_progress_mark))
    if summary.endswith("."):
        problems.append(t("요약은 마침표로 끝내지 않음"))
    for work_id in sorted({work_id for work_id in ids if ids.count(work_id) > 1}):
        problems.append(t("제목에 같은 작업 ID가 반복됨: {work_id}", work_id=work_id))
    for work_id in dict.fromkeys(ids):
        status = statuses.get(work_id)
        if status is None:
            problems.append(t("로드맵·이슈에 없는 작업 ID: {work_id}", work_id=work_id))
        elif require_started and status == " ":
            problems.append(t("시작하지 않은 작업([ ])의 ID: {work_id}", work_id=work_id))
    return problems


def _milestone_of_branch(name: str) -> str | None:
    """Return the milestone ID of a milestone branch name, or None for any other name."""
    if _BRANCH_RE.match(name):
        return None
    match = _MILESTONE_BRANCH_RE.match(name)
    return match.group(1).upper() if match else None


def is_host_branch(name: str, patterns: tuple[str, ...]) -> bool:
    """Tell whether a branch was named by the environment, by the configured host branch patterns.

    @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
    """
    return any(fnmatch.fnmatchcase(name, pattern) for pattern in patterns)


def check_branch(name: str, statuses: dict[str, str], pr_unit: str = "task", host_branches: tuple[str, ...] = ()) -> list[str]:
    """Return the convention violations of a work branch name under the PR unit.

    @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
    """
    if is_host_branch(name, host_branches):
        return []
    milestone = _milestone_of_branch(name)
    if milestone is not None:
        if pr_unit != "milestone":
            return [t("PR 단위가 {pr_unit}이면 마일스톤 브랜치를 쓰지 않음: {name}", pr_unit=pr_unit, name=name)]
        if not any(work_id.startswith(f"{milestone}-T") for work_id in statuses):
            return [t("로드맵에 없는 마일스톤의 브랜치: {milestone}", milestone=milestone)]
        return []
    match = _BRANCH_RE.match(name)
    if not match:
        expected = t("<마일스톤 ID 소문자>-<설명>' 또는 '<이슈 ID 소문자>-<설명>") if pr_unit == "milestone" else t("<작업 ID 소문자>-<설명>")
        return [t("브랜치 이름 형식 오류: '{expected}'이어야 함: {name}", expected=expected, name=name)]
    work_id = match.group(1).upper()
    if work_id not in statuses:
        return [t("로드맵·이슈에 없는 작업 ID의 브랜치: {work_id}", work_id=work_id)]
    if pr_unit == "milestone" and work_id.startswith("M") and not _is_midway(work_id, statuses):
        return [t("PR 단위가 milestone이면 태스크 브랜치 대신 마일스톤 브랜치를 씀: {name}", name=name)]
    return []


def _is_midway(task_id: str, statuses: dict[str, str]) -> bool:
    """Tell whether an earlier task of the same milestone is done, so a task branch may carry on the milestone."""
    milestone, number = task_id.split("-T")
    return any(
        status == "x" and work_id.startswith(f"{milestone}-T") and int(work_id.split("-T")[1]) < int(number)
        for work_id, status in statuses.items()
    )


def _branch_milestone(name: str, statuses: dict[str, str]) -> str | None:
    """Return the milestone a branch stands for under the milestone unit: its own, or that of a carried-on task branch."""
    milestone = _milestone_of_branch(name)
    if milestone is not None:
        return milestone
    match = _BRANCH_RE.match(name)
    if match and match.group(1).upper().startswith("M") and _is_midway(match.group(1).upper(), statuses):
        return match.group(1).upper().split("-T")[0]
    return None


def check_pr_title(
    subject: str, branch: str | None, statuses: dict[str, str], pr_unit: str, host_branches: tuple[str, ...] = ()
) -> list[str]:
    """Return the convention violations of a pull request title, given its branch and the PR unit.

    @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
    """
    milestone = _branch_milestone(branch, statuses) if branch is not None and pr_unit == "milestone" else None
    if branch is not None and pr_unit == "milestone" and is_host_branch(branch, host_branches):
        titled = _MILESTONE_TITLE_RE.match(subject.strip())
        milestone = titled.group(1) if titled else None
        if milestone is not None and not any(work_id.startswith(f"{milestone}-T") for work_id in statuses):
            return [t("로드맵에 없는 마일스톤의 PR 제목: {milestone}", milestone=milestone)]
    if milestone is None:
        return check_message(subject, statuses, True, is_pr_title=True)
    subject = subject.strip()
    problems = []
    if len(subject) > SUBJECT_MAX_LENGTH:
        problems.append(t("제목 줄이 {subject_max_length}자를 넘음 ({count}자)", subject_max_length=SUBJECT_MAX_LENGTH, count=len(subject)))
    match = _MILESTONE_TITLE_RE.match(subject)
    if not match:
        problems.append(t("마일스톤 브랜치의 PR 제목 형식 오류: '{milestone}: <요약>'이어야 함", milestone=milestone))
        return problems
    if match.group(1) != milestone:
        problems.append(t("PR 제목의 마일스톤({title_milestone})이 브랜치의 마일스톤({milestone})과 다름", title_milestone=match.group(1), milestone=milestone))
    if match.group(2).endswith("."):
        problems.append(t("요약은 마침표로 끝내지 않음"))
    return problems


def commit_messages(root: Path, revision_range: str) -> list[tuple[str, str]]:
    """Return (short hash, message) of the non-merge commits in a revision range.

    @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
    """
    output = subprocess.run(
        ["git", "log", "--no-merges", f"--format=%h{_FIELD_SEP}%B{_RECORD_SEP}", revision_range],
        cwd=root,
        capture_output=True,
        encoding="utf-8",
        check=True,
    ).stdout
    commits = []
    for record in output.split(_RECORD_SEP):
        if _FIELD_SEP in record:
            short_hash, message = record.split(_FIELD_SEP, 1)
            commits.append((short_hash.strip(), message))
    return commits


def main(argv: list[str] | None = None) -> int:
    """Check one message file, a pull request title and branch, or the history; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기
    @doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--message-file", type=Path)
    parser.add_argument("--subject")
    parser.add_argument("--branch")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    statuses = work_statuses(project)
    problems = []
    if args.subject is not None or args.branch is not None:
        texts = []
        if args.subject is not None:
            pr_title = check_pr_title(args.subject, args.branch, statuses, project.config.pr_unit, project.config.host_branches)
            texts += [t("PR 제목: {text}", text=text) for text in pr_title]
        if args.branch is not None:
            texts += check_branch(args.branch, statuses, project.config.pr_unit, project.config.host_branches)
        problems = [Problem(Path("PR"), 1, text) for text in texts]
        checked = 1
    elif args.message_file is not None:
        message = args.message_file.read_text(encoding="utf-8")
        problems = [Problem(args.message_file, 1, text) for text in check_message(message, statuses, True)]
        checked = 1
    else:
        baseline = project.config.commit_baseline
        has_commits = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=root, capture_output=True)
        try:
            commits = commit_messages(root, f"{baseline}..HEAD" if baseline else "HEAD") if has_commits.returncode == 0 else []
        except subprocess.CalledProcessError as error:
            commits = []
            problems.append(Problem(root, 1, t("git log 실패: {detail}", detail=error.stderr.strip())))
        for short_hash, message in commits:
            problems += [
                Problem(Path(f"commit {short_hash}"), 1, text) for text in check_message(message, statuses, False)
            ]
        checked = len(commits)
    for problem in problems:
        print(problem.format(root))
    if problems:
        print(problem_count("check_commits", len(problems)))
        if args.message_file is not None and args.subject is None and args.branch is None:
            entries = [("check-fail", f"check_commits: {normalize(problem.message)}", problem.message) for problem in problems]
            notice = report_signals(project, entries)
            if notice:
                print(notice)
        return 1
    print(t("check_commits: 통과 (커밋 {checked}개)", checked=checked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
