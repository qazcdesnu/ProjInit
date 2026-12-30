"""The projinit upgrade command: move an initialized project to the running ProjInit version.

@doc: knowledge/semantic/design/Templates.md#10-갱신-명령
"""

import argparse
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from projinit.check_materials import secret_notes
from projinit.config import CONFIG_FILE, ConfigError, Project, load_project, report_config_error
from projinit.init import MIGRATE, WRITE, codex_approval_notes, codex_commands, data_off_notes, question_notes, FileAction, InitError, in_scratch_copy, note_refresh, package_version, refresh_actions
from projinit.migrations import pending_migrations
from projinit.doclib import extract_links, is_external, resolve_link
from projinit.template import TemplateError, render, render_values
from projinit.lang import t

# @doc: knowledge/semantic/design/Templates.md#10-갱신-명령
# @doc: knowledge/semantic/design/Language.md#98-메시지-표
def next_step() -> str:
    """Return what to do after an upgrade: have the agent register it as a task and commit it."""
    return t('바뀐 파일은 아직 커밋하지 않았습니다. 코딩 에이전트에서 "ProjInit 업데이트를 작업으로 등록해 커밋해 줘"라고 맡기세요(작업 관리 규칙 4.9절).')


INDEX_TEMPLATE = "knowledge/index.md"

_VERSION_LINE_RE = re.compile(r'^version\s*=\s*"[^"]*"\s*$', re.MULTILINE)
_TABLE_RE = re.compile(r"^\[(.+)\]\s*$")


# @doc: knowledge/semantic/design/Templates.md#10-갱신-명령
# @doc: knowledge/semantic/design/Language.md#98-메시지-표
def dry_run_note() -> str:
    """Return the line that ends a preview: nothing was changed."""
    return t("미리 보기만 했다. 아무것도 바꾸지 않았다. --dry-run 없이 실행하면 위대로 바뀐다.")


@dataclass(frozen=True)
class UpgradeReport:
    """The result of an upgrade or its preview.

    @doc: knowledge/semantic/design/Templates.md#10-갱신-명령
    """

    old: str | None
    new: str
    migrations: list[tuple[str, list[str]]]
    files: list[FileAction]
    notes: list[str]


class UpgradeError(Exception):
    """A project that cannot be upgraded.

    @doc: knowledge/semantic/design/Templates.md#10-갱신-명령
    """


def set_version(text: str, version: str) -> str:
    """Return the settings text with the projinit version replaced.

    @doc: knowledge/semantic/design/Templates.md#10-갱신-명령
    """
    lines = text.splitlines(keepends=True)
    table = None
    header = None
    for number, line in enumerate(lines):
        match = _TABLE_RE.match(line.strip())
        if match:
            table = match.group(1).strip()
            if table == "projinit":
                header = number
            continue
        if table == "projinit" and _VERSION_LINE_RE.match(line.rstrip("\n")):
            lines[number] = f'version = "{version}"\n'
            return "".join(lines)
    if header is None:
        return f'[projinit]\nversion = "{version}"\n\n' + text
    lines.insert(header + 1, f'version = "{version}"\n')
    return "".join(lines)


def missing_index_lines(project: Project) -> list[str]:
    """Return the template index rows whose documents the project's index does not link.

    @doc: knowledge/semantic/design/Templates.md#10-갱신-명령
    """
    index = project.index_doc
    if not index.is_file():
        return []
    try:
        text = render(INDEX_TEMPLATE, render_values(project.config))
    except TemplateError:
        return []
    linked = {resolve_link(link)[0] for link in extract_links(index, index.read_text(encoding="utf-8"))}
    rows: dict[int, list[Path]] = {}
    for link in extract_links(index, text):
        if not is_external(link.target):
            rows.setdefault(link.line, []).append(resolve_link(link)[0])
    lines = text.splitlines()
    return [
        lines[number - 1]
        for number, targets in rows.items()
        if lines[number - 1].startswith(("|", "- ")) and any(target not in linked for target in targets)
    ]


def upgrade_project(root: Path, dry_run: bool = False) -> UpgradeReport:
    """Move a project to the running version, or only preview it, and return the report.

    Structural migrations newer than the configured version run first.

    @doc: knowledge/semantic/design/Templates.md#10-갱신-명령
    @doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
    """
    root = root.resolve()
    settings = root / CONFIG_FILE
    raw = tomllib.loads(settings.read_text(encoding="utf-8")) if settings.is_file() else {}
    if raw.get("projinit", {}).get("command"):
        raise UpgradeError(t("설정에 실행 명령(projinit.command)이 있어 버전을 고정하지 않는 프로젝트다. init --refresh-common을 쓴다."))
    if dry_run:
        return in_scratch_copy(root, _upgrade)
    status = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, encoding="utf-8")
    if status.returncode == 0 and status.stdout.strip():
        raise UpgradeError(
            t("커밋하지 않은 변경이 있다. 진행 중인 작업과 섞이지 않도록 먼저 커밋하거나 정리한다. 검사 때문에 커밋할 수 없으면 git stash -u로 치워 두고 갱신한 뒤, 갱신을 커밋하고 git stash pop으로 되돌린다.")
        )
    return _upgrade(root)


def _upgrade(root: Path) -> UpgradeReport:
    settings = root / CONFIG_FILE
    raw = tomllib.loads(settings.read_text(encoding="utf-8")) if settings.is_file() else {}
    old = raw.get("projinit", {}).get("version") or None
    migrations: list[tuple[str, list[str]]] = []
    files: list[FileAction] = []
    notes: list[str] = []
    codex_before = codex_commands(root)
    for migration in pending_migrations(root, old):
        migrations.append((migration.id, migration.describe(root)))
        moved, found = migration.apply(root)
        files += [FileAction(MIGRATE, relative) for relative in moved]
        notes += found
    project = load_project(root)
    new = package_version()
    path = project.root / CONFIG_FILE
    path.write_text(set_version(path.read_text(encoding="utf-8"), new), encoding="utf-8", newline="\n")
    files.append(FileAction(WRITE, CONFIG_FILE))
    refreshed = load_project(project.root)
    # Files a migration just moved were written by ProjInit, though HEAD holds them elsewhere.
    moved = frozenset(action.path for action in files if action.action == MIGRATE)
    files += refresh_actions(refreshed, strict_origin=True, trusted=moved)
    rows = missing_index_lines(refreshed)
    if rows:
        index = refreshed.index_doc.relative_to(refreshed.root).as_posix()
        notes += [t("{index}에 링크가 없는 문서가 있다. 고치지 않았다. 필요한 줄을 알맞은 표에 붙인다:", index=index), *rows]
    notes += data_off_notes(files) + question_notes(files) + codex_approval_notes(root, codex_before)
    notes += secret_notes(refreshed)
    unique: dict[str, FileAction] = {}
    for action in files:
        unique.setdefault(action.path, action)
    return UpgradeReport(old, new, migrations, list(unique.values()), notes)


def upgrade_pr_notes(root: Path) -> list[str]:
    """Return what keeps the upgrade PR of the project from running, one line each; empty when off or not known.

    @doc: knowledge/semantic/design/LongRun.md#74-갱신-pr-진단-i75
    """
    from projinit.workflow import upgrade_pr_problems

    try:
        enabled = load_project(root).config.upgrade_pr
    except ConfigError:
        return []
    return (upgrade_pr_problems(root) or []) if enabled else []


def main(argv: list[str] | None = None) -> int:
    """Upgrade a project, or preview it, and print what changes; return the exit code.

    @doc: knowledge/semantic/design/Templates.md#10-갱신-명령
    @doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
    """
    parser = argparse.ArgumentParser(prog="projinit upgrade", description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--dry-run", action="store_true", help=t("바뀔 것만 보여 주고 아무것도 바꾸지 않는다"))
    args = parser.parse_args(argv)
    try:
        report = upgrade_project(args.root, args.dry_run)
    except ConfigError as error:
        return report_config_error(error)
    except (UpgradeError, InitError, TemplateError) as error:
        print(f"upgrade: {error}")
        return 1
    if not args.dry_run:
        note_refresh(args.root.resolve(), report.files)
    old = report.old or t("(없음)")
    print(t("upgrade: {old} → {new} (미리 보기)", old=old, new=report.new) if args.dry_run else f"upgrade: {old} → {report.new}")
    for name, lines in report.migrations:
        print(t("이전: {name}", name=name))
        for line in lines:
            print(f"  {line}")
    for action in report.files:
        print(f"{action.label}: {action.path}")
    for note in report.notes:
        print(note)
    for problem in upgrade_pr_notes(args.root.resolve()):
        print(problem)
    print(dry_run_note() if args.dry_run else next_step())
    return 0


if __name__ == "__main__":
    sys.exit(main())
