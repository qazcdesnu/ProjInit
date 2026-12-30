"""Gate commits that change rule documents: their size, what they keep, protected sections, and check settings.

@doc: knowledge/semantic/design/Learning.md#5-규칙-변경-관문
@doc: knowledge/semantic/design/Learning.md#121-관문-검사기
"""

import argparse
import os
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from projinit.agents import hook_files, skill_dirs
from projinit.check_tasks import REVIEW_DOC, parse_reviews
from projinit.config import CLAUDE_ENTRY, CONFIG_FILE, ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem, display_path, extract_links, is_external, iter_prose_lines, resolve_link, problem_count
from projinit.lang import t, words
from projinit.managed import BASE_DIR
from projinit.rule_ids import numbered_headings
from projinit.signals import check_fail_entries, report_signals, staged_blobs, upgrade_commit_blobs
from projinit.team import matches
from projinit.template import common_files

# @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
SIZE_RATIO = 1.5
# @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
COMMIT_GROWTH = 4000
# @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
CHECK_CONFIG_GLOBS = (".githooks/**", ".github/workflows/**", *hook_files())
# @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
SOURCE_ENV = "PROJINIT_SOURCE_ROOT"

_RULE_FOLDERS = (*(f"{folder}/" for folder in skill_dirs()), ".claude/commands/")
_CHECK_TABLES = ("check", "rules")
_CODE_SPAN_RE = re.compile(r"(`+)(.+?)\1")
_COMMAND_RE = re.compile(r"(?:<projinit>|(?<![\w<./-])projinit)((?: [a-z][a-z0-9-]*){1,2})")
_PATH_END_RE = re.compile(r"\.[A-Za-z]+$")
_HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+\S")


def is_rule_doc(project: Project, relative: str) -> bool:
    """Say whether a root-relative path is a rule document: procedural knowledge, an entry document, a skill or a command.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    relative = relative.strip("/")
    if relative in (project.config.entry, CLAUDE_ENTRY):
        return True
    return relative.startswith((f"{project.config.knowledge.strip('/')}/procedural/", *_RULE_FOLDERS))


def is_check_config(project: Project, relative: str) -> bool:
    """Say whether a root-relative path holds check settings, by default or by the rules.check_paths setting.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    return matches(relative, CHECK_CONFIG_GLOBS + project.config.rule_check_paths)


@dataclass(frozen=True)
class RuleChange:
    """What the commit being made changes: rule documents (old and new bytes), check settings, and upgrade files left out.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """

    docs: dict[str, tuple[bytes | None, bytes | None]]
    check_configs: tuple[str, ...]
    skipped: tuple[str, ...]
    head_total: int


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    # The hook's GIT_INDEX_FILE stays, so the index being committed is the one read.
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True)


def _blob(root: Path, spec: str) -> bytes | None:
    shown = _git(root, "cat-file", "blob", spec)
    return shown.stdout if shown.returncode == 0 else None


def _text(data: bytes | None) -> str:
    return data.decode("utf-8", errors="replace") if data is not None else ""


def _check_tables(data: bytes | None) -> tuple[object, ...] | None:
    try:
        parsed = tomllib.loads(_text(data))
    except tomllib.TOMLDecodeError:
        return None
    return tuple(parsed.get(table) for table in _CHECK_TABLES)


def _check_settings_changed(root: Path) -> bool:
    old, new = _blob(root, f"HEAD:{CONFIG_FILE}"), _blob(root, f":{CONFIG_FILE}")
    if old == new:
        return False
    old_tables, new_tables = _check_tables(old), _check_tables(new)
    return old_tables is None or new_tables is None or old_tables != new_tables


def _head_total(project: Project) -> int:
    listed = _git(project.root, "ls-tree", "-r", "-l", "-z", "HEAD")
    total = 0
    for entry in listed.stdout.decode("utf-8", errors="replace").split("\0"):
        meta, _, name = entry.partition("\t")
        fields = meta.split()
        if len(fields) == 4 and fields[1] == "blob" and fields[3].isdigit() and is_rule_doc(project, name):
            total += int(fields[3])
    return total


def staged_change(project: Project) -> RuleChange | None:
    """Compare the staged content with HEAD, or return None outside git, before the first commit, or in a merge.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    root = project.root
    if _git(root, "rev-parse", "--verify", "-q", "HEAD").returncode != 0:
        return None
    # MERGE_HEAD belongs to one worktree, so a staged snapshot asks the worktree it was taken from.
    source = Path(os.environ.get(SOURCE_ENV) or root)
    if _git(source, "rev-parse", "--verify", "-q", "MERGE_HEAD").returncode == 0:
        return None
    diff = _git(root, "-c", "core.quotePath=false", "diff", "--cached", "--name-only", "--no-renames", "-z", "HEAD")
    if diff.returncode != 0:
        return None
    names = [name for name in diff.stdout.decode("utf-8", errors="replace").split("\0") if name]
    written = upgrade_commit_blobs(root)
    staged = staged_blobs(root, [name for name in names if name in written])
    skipped = tuple(name for name in names if name in written and staged.get(name, "") == written[name])
    upgraded = set(skipped)
    names = [name for name in names if name not in upgraded]
    docs = {name: (_blob(root, f"HEAD:{name}"), _blob(root, f":{name}")) for name in names if is_rule_doc(project, name)}
    configs = tuple(
        name for name in names if is_check_config(project, name) or (name == CONFIG_FILE and _check_settings_changed(root))
    )
    return RuleChange(docs, configs, skipped, _head_total(project) if docs else 0)


def base_total(project: Project) -> int:
    """Return the bytes of the base copies of the common rule documents the templates make, or 0 without any.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    folder = project.root / BASE_DIR
    paths = [folder / relative for relative in common_files(project.config) if is_rule_doc(project, relative)]
    return sum(path.stat().st_size for path in paths if path.is_file())


def size_problems(project: Project, change: RuleChange, base: int) -> list[Problem]:
    """Report a commit that grows the rule documents too much, or grows them past the limit over the base copies.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    growths = {name: len(new or b"") - len(old or b"") for name, (old, new) in change.docs.items()}
    if not growths:
        return []
    growth = sum(growths.values())
    where = project.root / max(growths, key=lambda name: growths[name])
    problems = []
    if growth > COMMIT_GROWTH:
        problems.append(Problem(where, 1, t("규칙 문서를 한 커밋에 {growth}바이트 늘림: {commit_growth}바이트까지", growth=growth, commit_growth=COMMIT_GROWTH)))
    total = change.head_total + growth
    if base > 0 and growth > 0 and total > base * SIZE_RATIO:
        problems.append(Problem(where, 1, t("규칙 문서 전체 {total}바이트가 기준본 {base}바이트의 {size_ratio}배를 넘는데 더 늘림", total=total, base=base, size_ratio=SIZE_RATIO)))
    return problems


def separation_problems(project: Project, change: RuleChange) -> list[Problem]:
    """Report check settings changed in the same commit as rule documents.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    if not change.docs:
        return []
    return [
        Problem(project.root / name, 1, t("규칙 문서와 검사 설정을 한 커밋에서 함께 바꿈: 따로 커밋한다"))
        for name in change.check_configs
    ]


def _is_path(span: str) -> bool:
    span = span.strip()
    if not span or any(char.isspace() for char in span) or span.startswith(("http:", "https:", "-")):
        return False
    return "/" in span or _PATH_END_RE.search(span) is not None


def rule_tokens(project: Project, relative: str, text: str) -> dict[tuple[str, str], int]:
    """Collect what a rule document says that must be kept: commands, file paths, document links and section numbers.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    tokens: dict[tuple[str, str], int] = {}
    prose = dict(iter_prose_lines(text))
    for number, line in enumerate(text.splitlines(), start=1):
        spans = [match.group(2) for match in _CODE_SPAN_RE.finditer(line)] if number in prose else [line]
        for span in spans:
            for match in _COMMAND_RE.finditer(span):
                tokens.setdefault((t("명령"), f"projinit{match.group(1)}"), number)
            if number in prose and _is_path(span):
                tokens.setdefault((t("파일 경로"), span.strip()), number)
    root = project.root.resolve()
    for link in extract_links(root / relative, text):
        if is_external(link.target):
            continue
        path, anchor = resolve_link(link)
        target = display_path(path, root) + (f"#{anchor}" if anchor else "")
        tokens.setdefault((t("문서 링크"), target), link.line)
    for line, number, _ in numbered_headings(text):
        tokens.setdefault((t("절 번호"), f"{relative}#{number}"), line)
    return tokens


def _unchanged_rule_docs(project: Project, change: RuleChange) -> list[str]:
    listed = _git(project.root, "-c", "core.quotePath=false", "ls-files", "-z")
    names = listed.stdout.decode("utf-8", errors="replace").split("\0")
    return [name for name in names if name and is_rule_doc(project, name) and name not in change.docs]


def preservation_problems(project: Project, change: RuleChange) -> list[Problem]:
    """Report commands, file paths, links and section numbers that the old rule text had and no rule document keeps.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    old: dict[tuple[str, str], tuple[str, int]] = {}
    kept: set[tuple[str, str]] = set()
    for name, (before, after) in sorted(change.docs.items()):
        if before is not None:
            for token, line in rule_tokens(project, name, _text(before)).items():
                old.setdefault(token, (name, line))
        if after is not None:
            kept |= set(rule_tokens(project, name, _text(after)))
    missing = {token: where for token, where in old.items() if token not in kept}
    if missing:
        for name in _unchanged_rule_docs(project, change):
            kept |= set(rule_tokens(project, name, _text(_blob(project.root, f":{name}"))))
    return [
        Problem(project.root / name, line, t("규칙 문서에서 사라진 {kind}: '{value}'", kind=kind, value=value))
        for (kind, value), (name, line) in sorted(missing.items(), key=lambda item: item[1])
        if (kind, value) not in kept
    ]


def candidate_re() -> re.Pattern[str]:
    """Return the pattern of the commit message line that names decided rule candidates, in the current language.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    return re.compile(rf"^{re.escape(words().rule_candidate)}:\s*(R\d+(?:\s*,\s*R\d+)*)\s*$", re.MULTILINE)


def _decided_re() -> re.Pattern[str]:
    table = words()
    return re.compile(rf"^\d{{4}}-\d{{2}}-\d{{2}} (?:{re.escape(table.review_changed)}, (\S+)|{re.escape(table.decision)})$")


def _consumed_candidates(root: Path) -> set[str]:
    """Return rule candidate IDs already used by completed commits in git history."""
    logged = _git(root, "log", "--format=%s%x1f%b%x1e")
    if logged.returncode != 0:
        return set()
    pattern = candidate_re()
    in_progress = words().in_progress_mark
    consumed: set[str] = set()
    for record in logged.stdout.decode("utf-8", errors="replace").split("\x1e"):
        subject, sep, body = record.strip("\r\n").partition("\x1f")
        if not sep or in_progress in subject:
            continue
        for match in pattern.finditer(body):
            for part in match.group(1).split(","):
                consumed.add(part.strip())
    return consumed


def _mentions_work_id(subject: str, work_id: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9-]){re.escape(work_id)}(?![A-Za-z0-9-])", subject) is not None


def _sections(text: str) -> dict[str, tuple[int, str, bool]]:
    lines = text.splitlines()
    headings = []
    for number, line in iter_prose_lines(text):
        match = _HEADING_RE.match(line)
        if match:
            headings.append((number, len(match.group(1)), line.strip()))
    sections: dict[str, tuple[int, str, bool]] = {}
    for index, (number, level, title) in enumerate(headings):
        end = next((other for other, depth, _ in headings[index + 1 :] if depth <= level), len(lines) + 1)
        body = lines[number - 1 : end - 1]
        first = next((line.strip() for line in body[1:] if line.strip()), "")
        sections.setdefault(title, (number, "\n".join(line.rstrip() for line in body).rstrip(), first == words().protect_mark))
    return sections


def protected_sections(text: str) -> dict[str, tuple[int, str]]:
    """Return the protected sections of a text by heading line: (line number, section text).

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    return {title: (line, body) for title, (line, body, protected) in _sections(text).items() if protected}


def protection_problems(project: Project, change: RuleChange) -> list[Problem]:
    """Report protected sections of the old rule text that the new text changes or drops.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    problems = []
    for name, (before, after) in sorted(change.docs.items()):
        if before is None:
            continue
        new = _sections(_text(after)) if after is not None else {}
        for title, (line, body) in protected_sections(_text(before)).items():
            if title not in new or new[title][1] != body:
                problems.append(Problem(project.root / name, line, t("보호된 절이 바뀜: '{detail}'", detail=title.lstrip('#').strip())))
    return problems


def approved_candidates(project: Project, message: str) -> tuple[list[str], list[str]]:
    """Return the rule candidates of a commit message that the user decided, and a problem for each other one.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    body = "\n".join(line for line in message.splitlines() if not line.startswith("#"))
    ids = [part.strip() for match in candidate_re().finditer(body) for part in match.group(1).split(",")]
    if not ids:
        return [], []
    path = project.doc_path(REVIEW_DOC)
    staged = _blob(project.root, f":{path.relative_to(project.root).as_posix()}")
    if staged is not None:
        text = _text(staged)
    else:
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
    items = {item.id: item for item in parse_reviews(path, text)[0]}
    subject = next((line.strip() for line in body.splitlines() if line.strip()), "")
    consumed = _consumed_candidates(project.root)
    approved, problems = [], []
    decided = _decided_re()
    for candidate in dict.fromkeys(ids):
        item = items.get(candidate)
        if item is None:
            problems.append(t("규칙 후보 {candidate}가 검토 대기 목록에 없음", candidate=candidate))
            continue
        matched = decided.match(item.fields.get(words().field_review, ""))
        if item.status != "x" or not matched:
            problems.append(t("규칙 후보 {candidate}가 사용자가 결정한 검토 항목이 아님: [x]이고 {review}가 '{changed}'이나 '{decision}'이어야 함", candidate=candidate, review=words().field_review, changed=words().review_changed, decision=words().decision))
            continue
        if candidate in consumed:
            problems.append(t("규칙 후보 {candidate}는 이미 지난 커밋에서 썼음", candidate=candidate))
            continue
        work_id = matched.group(1)
        if work_id and not _mentions_work_id(subject, work_id):
            problems.append(t("규칙 후보 {candidate}는 {work_id}에서 고치기로 정한 항목이라 커밋 제목에 {work_id}가 있어야 함", candidate=candidate, work_id=work_id))
            continue
        approved.append(candidate)
    return approved, problems


def main(argv: list[str] | None = None) -> int:
    """Check the commit being made: size and separation before it, what it keeps and protects at commit-msg.

    @doc: knowledge/semantic/design/Learning.md#121-관문-검사기
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--message-file", type=Path)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    change = staged_change(project)
    if change is None or not change.docs:
        print(t("check_rules: 통과 (규칙 문서 변경 없음)"))
        return 0
    hint = False
    if args.message_file is None:
        problems = size_problems(project, change, base_total(project)) + separation_problems(project, change)
    else:
        problems = preservation_problems(project, change) + protection_problems(project, change)
        if problems:
            approved, wrong = approved_candidates(project, args.message_file.read_text(encoding="utf-8"))
            problems = [] if approved else problems
            problems += [Problem(args.message_file, 1, text) for text in wrong]
            hint = not approved
    lines = [problem.format(root) for problem in problems]
    if not problems:
        print(t("check_rules: 통과 (규칙 문서 {count}개 바뀜)", count=len(change.docs)))
        return 0
    print("\n".join(lines))
    if hint:
        print(t("규칙을 지우거나 보호된 절을 바꾸려면 검토 대기 목록에서 사용자가 결정한 규칙 후보를 커밋 메시지에 '{rule_candidate}: R<n>' 줄로 적는다", rule_candidate=words().rule_candidate))
    print(problem_count("check_rules", len(problems)))
    if args.message_file is not None:
        notice = report_signals(project, check_fail_entries("check_rules", "\n".join(lines)))
        if notice:
            print(notice)
    return 1


if __name__ == "__main__":
    sys.exit(main())
