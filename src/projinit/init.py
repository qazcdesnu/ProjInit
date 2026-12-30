"""The projinit init command: create the rule system in a folder, or rewrite its common documents.

@doc: knowledge/semantic/design/Templates.md#9-초기화-명령
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from typing import TypeVar

from projinit import lang, system
from projinit.agents import ADAPTERS
from projinit.check_hooks import CODEX_HOOKS, HOOK_EVENTS, HOOK_SPECS
from projinit.config import AGENTS, CONFIG_FILE, FEEDBACK_MODES, Config, ConfigError, Project, load_project, report_config_error
from projinit.signals import note_upgrade
from projinit.managed import Question, git_env, add_questions, is_fixed, managed_texts, merge_texts, read_base, remove_base, write_base, written_by_projinit
from projinit.template import (
    AGENTS_DIR,
    EXECUTABLE_FILES,
    INITIAL_FILES,
    TemplateError,
    common_files,
    RETIRED_FILES,
    TEAM_FILES,
    ORCA_FILES,
    UPGRADE_FILES,
    render,
    render_common,
    render_values,
    team_agent_files,
    template_dir,
)
from projinit.lang import t

# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
DEFAULT_SOURCE = "git+https://github.com/qazcdesnu/ProjInit"
# @doc: knowledge/semantic/design/Language.md#22-초기화할-때-고르기
def language_note(language: str) -> str:
    """Return the line init prints about the language it chose and how to choose another."""
    return t("init: 언어는 {name}({language})다. 다른 언어로 하려면 만든 것을 지우고 --language로 다시 초기화한다", name=lang.NAMES[language], language=language)


# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
# @doc: knowledge/semantic/design/Language.md#98-메시지-표
def start_hint() -> str:
    """Return how to start the first task in Claude Code, printed after init."""
    return t("이 폴더에서 Claude Code를 열고 /start를 입력하면 첫 작업을 시작합니다.")


def _codex_approval() -> str:
    return t("'Hooks need review' 화면이 나오면 'Trust all and continue'를 고릅니다(ProjInit의 hook은 {count}개입니다. 화면을 지나쳤으면 /hooks를 입력하고 t). 승인하지 않으면 hook이 돌지 않습니다.", count=len(HOOK_SPECS))


# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
# @doc: knowledge/semantic/design/Language.md#98-메시지-표
def codex_start_hint() -> str:
    """Return how to start the first task in Codex, printed after init."""
    return t("Codex에서는 이 폴더를 열어 프로젝트를 신뢰하고, {approval} 그다음 $start를 입력하면 첫 작업을 시작합니다.", approval=_codex_approval())


# @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
def antigravity_start_hint() -> str:
    """Return how to start the first task in Antigravity, printed after init."""
    return t("Antigravity에서는 이 폴더를 열고 폴더를 신뢰한 뒤(신뢰해야 hook이 돈다) /start를 입력하면 첫 작업을 시작합니다.")

T = TypeVar("T")


class InitError(Exception):
    """A folder that cannot be initialized.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """


def package_version() -> str:
    """Return the version of the running projinit package.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    return version("projinit")


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, encoding="utf-8", env=git_env())


def repository_url(root: Path, given: str | None) -> str:
    """Return the remote repository address for the templates.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    if given:
        return given
    if root.is_dir():
        origin = _git(root, "remote", "get-url", "origin")
        if origin.returncode == 0 and origin.stdout.strip():
            return origin.stdout.strip()
    return lang.words().not_yet


def init_project(root: Path, repository: str | None, agents: tuple[str, ...] = ("claude",), language: str | None = None) -> list[str]:
    """Write the common and initial files into a folder in a language and return their relative paths.

    Without a language the computer's is used. The language becomes the current one.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    @doc: knowledge/semantic/design/Language.md#22-초기화할-때-고르기
    """
    root = root.resolve()
    agents = tuple(agent for agent in AGENTS if agent in agents)
    language = language or lang.detect()
    if language not in lang.LANGUAGES:
        raise InitError(t("모르는 언어: {language} ({choices} 중에서 고른다)", language=language, choices=", ".join(lang.LANGUAGES)))
    if not template_dir(language).is_dir():
        raise InitError(t("{name}({language}) 템플릿이 이 버전에 없어 초기화하지 않음. 없는 폴더: templates/{language}", name=lang.NAMES[language], language=language))
    lang.use(language)
    settings = {"version": package_version(), "source": DEFAULT_SOURCE, "repository": repository_url(root, repository), "language": language}
    config = Config(
        version=settings["version"],
        source=settings["source"],
        agents=agents,
        language=language,
        template=(("repository", settings["repository"]),),
    )
    targets = common_files(config) + INITIAL_FILES
    existing = [relative for relative in targets if (root / relative).exists()]
    if existing:
        raise InitError(t("이미 있는 파일이 있어 초기화하지 않음: {existing}", existing=', '.join(existing)))
    values = {**render_values(config), **settings, "agents": json.dumps(list(agents))}
    # Render everything first so that a template error leaves the folder untouched.
    rendered = {relative: render_common(relative, config, values) for relative in targets}
    for relative, text in rendered.items():
        _write(root / relative, text, relative in EXECUTABLE_FILES)
        if relative not in INITIAL_FILES:
            write_base(root, relative, text)
    if _git(root, "rev-parse", "--is-inside-work-tree").returncode != 0:
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "config", "core.hooksPath", ".githooks"], cwd=root, check=True)
    ignored = ensure_ignored(Project(root, config))
    return list(targets) + ([GITIGNORE] if ignored else [])


# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
GITIGNORE = ".gitignore"


def tracked_data(project: Project) -> list[str]:
    """Return the files git already tracks in the data folder, or an empty list when it is off or there is no git.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    name = project.config.data.strip("/")
    if not name:
        return []
    listed = _git(project.root, "-c", "core.quotePath=false", "ls-files", "--", f"{name}/")
    return [line for line in listed.stdout.splitlines() if line] if listed.returncode == 0 else []


def settle_data_folder(project: Project) -> bool:
    """Turn the data folder off in the settings when git already tracks files in it and the user left the key unset; return whether it did.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    path = project.root / CONFIG_FILE
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    if "data" in tomllib.loads(text).get("paths", {}) or not tracked_data(project):
        return False
    from projinit.workflow import set_table_value

    path.write_text(set_table_value(text, "paths", "data", ""), encoding="utf-8", newline="\n")
    return True


def ensure_ignored(project: Project) -> bool:
    """Make the root .gitignore ignore the private and data folders; return whether the file changed.

    The data folder line is left out while git tracks files in it, so they are not silently dropped.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    path = project.root / GITIGNORE
    original = path.read_text(encoding="utf-8") if path.is_file() else ""
    text = original
    folders = [project.config.private] + ([project.config.data] if not tracked_data(project) else [])
    for folder in folders:
        name = folder.strip("/")
        if not name or {f"/{name}/", f"{name}/", f"/{name}", name} & {line.strip() for line in text.splitlines()}:
            continue
        if text and not text.endswith("\n"):
            text += "\n"
        text += f"/{name}/\n"
    if text == original:
        return False
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


def _write(path: Path, text: str, executable: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    if executable:
        path.chmod(0o755)


# @doc: knowledge/semantic/design/Templates.md#102-미리-보기
WRITE = "write"
# @doc: knowledge/semantic/design/Templates.md#102-미리-보기
MERGE = "merge"
# @doc: knowledge/semantic/design/Templates.md#102-미리-보기
QUESTION = "question"

# @doc: knowledge/semantic/design/Templates.md#102-미리-보기
DELETE = "delete"
# @doc: knowledge/semantic/design/Templates.md#102-미리-보기
MIGRATE = "migrate"
# @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
DATA_OFF = "data_off"


@dataclass(frozen=True)
class FileAction:
    """What the refresh or upgrade does to one file.

    @doc: knowledge/semantic/design/Templates.md#102-미리-보기
    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    """

    action: str
    path: str

    @property
    def label(self) -> str:
        """Return the name of the action in the current language, as the preview shows it."""
        labels = {WRITE: t("쓰기"), MERGE: t("병합"), QUESTION: t("질문"), DELETE: t("지움"), MIGRATE: t("이전"), DATA_OFF: t("데이터 폴더 끔")}
        return labels[self.action]


def refresh_actions(project: Project, strict_origin: bool = False, trusted: frozenset[str] = frozenset()) -> list[FileAction]:
    """Rewrite the managed files from the templates, keeping user changes, and return what was done to each changed one.

    @doc: knowledge/semantic/design/Templates.md#102-미리-보기
    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    @doc: knowledge/semantic/design/LongRun.md#71-cli
    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    questions: list[Question] = []
    texts = managed_texts(project)
    actions = [
        action
        for relative, text in texts.items()
        if not relative.startswith(f"{AGENTS_DIR}/")
        if (action := _apply_file(project.root, relative, text, strict_origin, questions, relative in trusted))
    ]
    retired = RETIRED_FILES + (() if project.config.team.enabled else TEAM_FILES) + (() if project.config.upgrade_pr else UPGRADE_FILES) + (() if project.config.orca else ORCA_FILES)
    for relative in retired:
        if action := _retire_file(project.root, relative, questions, strict_origin):
            actions.append(action)
    actions += _write_agents(project, texts, strict_origin, questions)
    add_questions(project.root, questions)
    if settle_data_folder(project):
        actions.append(FileAction(DATA_OFF, CONFIG_FILE))
        project = load_project(project.root)
    if ensure_ignored(project):
        actions.append(FileAction(WRITE, GITIGNORE))
    return actions


def data_off_notes(actions: list[FileAction]) -> list[str]:
    """Return the note that tells the data folder was turned off because git already tracks files in it.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    """
    if not any(action.action == DATA_OFF for action in actions):
        return []
    return [t('데이터 폴더({data}/)에 이미 커밋된 파일이 있어 데이터 폴더를 껐다(projinit.toml의 [paths] data = ""). 쓰려면 paths.data에 다른 이름을 적는다.', data=Config().data)]


def question_notes(actions: list[FileAction]) -> list[str]:
    """Return the note that tells what to do with the questions the actions left.

    @doc: knowledge/semantic/design/Templates.md#103-관리-파일과-기준본
    """
    count = sum(action.action == QUESTION for action in actions)
    if not count:
        return []
    return [
        t("사용자 수정에 대한 질문 {count}개를 .projinit/questions.md에 남겼다. 질문이 남아 있으면 검사가 막는다. 질문마다 사용자에게 묻고, 답을 사건 기록에 적고, 답대로 파일을 고친 뒤 질문을 지운다(작업 관리 규칙 4.9절).", count=count)
    ]


def codex_commands(root: Path) -> list[object]:
    """Return the hook commands Codex runs on this computer for a project; empty when it has none that can be read.

    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    """
    try:
        settings = json.loads((root / CODEX_HOOKS).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    windows = system.is_windows()
    return [command for event in HOOK_EVENTS.values() for command in ADAPTERS["codex"].extract_hook_commands(settings, event, windows)]


def codex_approval_notes(root: Path, before: list[object]) -> list[str]:
    """Return the note to approve the Codex hooks when their commands are no longer the ones from before.

    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    """
    if codex_commands(root) in ([], before):
        return []
    return [t("Codex의 hook이 새로 생기거나 바뀌어 승인해야 합니다. Codex에서 이 폴더를 열고, {approval}", approval=_codex_approval())]


def _refresh_with_notes(root: Path) -> tuple[list[FileAction], list[str]]:
    before = codex_commands(root)
    actions = refresh_actions(load_project(root))
    return actions, data_off_notes(actions) + question_notes(actions) + codex_approval_notes(root, before)


def _apply_file(
    root: Path, relative: str, new: str, strict: bool, questions: list[Question], trusted: bool = False
) -> FileAction | None:
    """Bring one managed file to its new text as the safe upgrade table says, and record its base copy."""
    path = root / relative
    executable = relative in EXECUTABLE_FILES
    current = path.read_text(encoding="utf-8") if path.is_file() else None
    base = read_base(root, relative)
    write_base(root, relative, new)
    if current is None:
        _write(path, new, executable)
        return FileAction(WRITE, relative)
    if current == new:
        if executable:
            path.chmod(0o755)
        return None
    if base is None:
        if not trusted and not written_by_projinit(root, relative, strict):
            questions.append(Question(relative, lang.words().question_unknown, lang.words().question_unknown_text))
            return FileAction(QUESTION, relative)
        base = current
    if current == base:
        _write(path, new, executable)
        return FileAction(WRITE, relative)
    if base == new and not is_fixed(relative):
        return None  # a user change on an unchanged template stays as it is
    if is_fixed(relative):
        questions.append(Question(relative, lang.words().question_fixed_changed, lang.words().question_fixed_changed_text))
        return FileAction(QUESTION, relative)
    merged, conflict = merge_texts(current, base, new, relative)
    _write(path, merged, executable)
    if conflict:
        questions.append(Question(relative, lang.words().question_conflict, lang.words().question_conflict_text))
        return FileAction(QUESTION, relative)
    return FileAction(MERGE, relative)


def _retire_file(root: Path, relative: str, questions: list[Question], strict: bool = False) -> FileAction | None:
    """Delete a file that is no longer managed unless the user changed it (or it cannot be told)."""
    path = root / relative
    base = read_base(root, relative)
    remove_base(root, relative)
    if not path.is_file():
        return None
    if base is None:
        changed = not written_by_projinit(root, relative, strict)
    else:
        changed = path.read_text(encoding="utf-8") != base
    if changed:
        questions.append(Question(relative, lang.words().question_retired_changed, lang.words().question_retired_changed_text))
        return FileAction(QUESTION, relative)
    path.unlink()
    parent = path.parent
    while parent != root and parent.is_dir() and not any(parent.iterdir()):
        parent.rmdir()
        parent = parent.parent
    return FileAction(DELETE, relative)


def in_scratch_copy(root: Path, run: Callable[[Path], T]) -> T:
    """Run a function on a temporary copy of the project's tracked and unignored files and return its result.

    @doc: knowledge/semantic/design/Templates.md#102-미리-보기
    """
    root = root.resolve()
    listed = _git(root, "-c", "core.quotePath=false", "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if listed.returncode != 0:
        raise InitError(t("git 저장소가 아니라 미리 볼 수 없다"))
    names = list(dict.fromkeys(name for name in listed.stdout.split("\0") if name))
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder).resolve() / root.name
        # A worktree at HEAD keeps the history that origin checks read; the working files are laid over it.
        added = _git(root, "worktree", "add", "--detach", "-q", str(copy), "HEAD").returncode == 0
        try:
            if not added:
                copy.mkdir()
                subprocess.run(["git", "init", "-q"], cwd=copy, check=True, env=git_env())
            for relative in names:
                source, target = root / relative, copy / relative
                if source.is_file() and not source.is_symlink():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, target)
                elif not source.exists() and target.is_file():
                    target.unlink()
            return run(copy)
        finally:
            if added:
                _git(root, "worktree", "remove", "--force", str(copy))


def refresh_common(project: Project) -> list[str]:
    """Rewrite the common files from the templates and return the ones that changed.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    """
    actions = refresh_actions(project)
    note_refresh(project.root, actions)
    return [action.path for action in actions]


def set_agents(root: Path, agents: tuple[str, ...]) -> tuple[str, ...]:
    """Write the coding agents of an initialized project into its settings and return them in the fixed order.

    The refresh that follows adds the files of a newly chosen agent. Nothing is written when the team is on and Claude Code is left out.

    @doc: knowledge/semantic/design/Guide.md#52-절차
    """
    chosen = tuple(agent for agent in AGENTS if agent in agents)
    project = load_project(root)
    team = project.config.team
    if team is not None and team.enabled and not any(ADAPTERS[agent].supports_team for agent in chosen):
        raise InitError(t("팀은 Claude Code에서만 쓴다: 팀을 끄거나 --agent claude를 함께 준다"))
    path = project.root / CONFIG_FILE
    lines = path.read_text(encoding="utf-8").splitlines()
    entry = f"agents = {json.dumps(list(chosen))}"
    start = next((index for index, line in enumerate(lines) if line.strip() == "[projinit]"), None)
    if start is None:
        raise InitError(t("{config}에 [projinit] 표가 없다", config=CONFIG_FILE))
    end = next((index for index in range(start + 1, len(lines)) if lines[index].lstrip().startswith("[")), len(lines))
    at = next((index for index in range(start + 1, end) if re.match(r"\s*agents\s*=", lines[index])), None)
    if at is None:
        lines.insert(start + 1, entry)
    else:
        lines[at] = entry
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return chosen


def note_refresh(root: Path, actions: list[FileAction]) -> None:
    """Record the common files a refresh wrote or removed, so the rule change gate leaves exactly that content out of its commit.

    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    """
    note_upgrade(root, [action.path for action in actions if action.action in (WRITE, MERGE, DELETE, DATA_OFF)])


def write_team_agents(project: Project) -> list[FileAction]:
    """Write the role definitions of the team, remove the generated ones of roles no longer configured, and return what was done to each changed file.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    """
    questions: list[Question] = []
    actions = _write_agents(project, team_agent_files(project), False, questions)
    add_questions(project.root, questions)
    return actions


def _write_agents(project: Project, texts: dict[str, str], strict: bool, questions: list[Question]) -> list[FileAction]:
    agents = {relative: text for relative, text in texts.items() if relative.startswith(f"{AGENTS_DIR}/")}
    actions = [
        action for relative, text in agents.items() if (action := _apply_file(project.root, relative, text, strict, questions))
    ]
    agents_dir = project.root / AGENTS_DIR
    for path in sorted(agents_dir.glob("*.md")) if agents_dir.is_dir() else []:
        relative = path.relative_to(project.root).as_posix()
        if relative not in agents and lang.words().agent_mark in path.read_text(encoding="utf-8"):
            if action := _retire_file(project.root, relative, questions):
                actions.append(action)
    return actions


def main(argv: list[str] | None = None) -> int:
    """Initialize a folder or refresh its common documents; return the exit code.

    @doc: knowledge/semantic/design/Templates.md#9-초기화-명령
    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    @doc: knowledge/semantic/design/Learning.md#141-설정과-명령
    """
    parser = argparse.ArgumentParser(prog="projinit init", description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--repository")
    parser.add_argument("--agent", action="append", choices=AGENTS, dest="agents")
    parser.add_argument("--language", choices=lang.LANGUAGES, help=t("프로젝트의 언어. 주지 않으면 컴퓨터의 언어 설정을 따른다"))
    parser.add_argument("--refresh-common", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help=t("--refresh-common이 바꿀 것만 보여 준다"))
    parser.add_argument("--team", action="store_true", help=t("리드·작업자 팀을 켜고 초기화한다(Claude Code만)"))
    parser.add_argument("--feedback", choices=FEEDBACK_MODES, help=t("개선 보고 모드를 정해 초기화한다(기본 off)"))
    args = parser.parse_args(argv)
    try:
        if args.feedback and args.refresh_common:
            raise InitError(t("--feedback은 새로 초기화할 때 쓴다. 바꾸려면 projinit feedback --mode <값>"))
        if args.language and args.refresh_common:
            raise InitError(t("--language는 새로 초기화할 때 쓴다. 만든 뒤에 언어를 바꾸는 것은 지원하지 않는다"))
        if args.refresh_common and args.agents:
            if args.dry_run:
                raise InitError(t("--agent는 --dry-run과 함께 쓰지 않는다"))
            set_agents(args.root, tuple(args.agents))
        if args.refresh_common and args.dry_run:
            actions, notes = in_scratch_copy(args.root, _refresh_with_notes)
            for action in actions:
                print(f"{action.label}: {action.path}")
            for note in notes:
                print(note)
            print(t("init: 공통 문서 {count}개가 바뀐다 (미리 보기, 아무것도 바꾸지 않았다)", count=len(actions)))
        elif args.refresh_common:
            changed, notes = _refresh_with_notes(args.root)
            note_refresh(args.root.resolve(), changed)
            for action in changed:
                print(f"{action.label}: {action.path}")
            for note in notes:
                print(note)
            print(t("init: 공통 문서 {count}개를 다시 씀", count=len(changed)))
        elif args.dry_run:
            raise InitError(t("--dry-run은 --refresh-common과 함께 쓴다"))
        else:
            agents = tuple(args.agents or ("claude",))
            if args.team and not any(ADAPTERS[agent].supports_team for agent in agents):
                raise InitError(t("팀은 Claude Code에서만 쓴다: --agent claude가 있어야 함"))
            language = args.language or lang.detect()
            created = init_project(args.root, args.repository, agents, language)
            if args.team:
                from projinit.team import set_team_enabled

                created += [relative for relative in set_team_enabled(load_project(args.root), True) if relative not in created]
            if args.feedback:
                from projinit.feedback import set_feedback_mode

                set_feedback_mode(args.root.resolve(), args.feedback)
            for relative in created:
                print(t("만듦: {relative}", relative=relative))
            print(t("init: 파일 {count}개를 만듦", count=len(created)))
            print(language_note(language))
            from projinit.workflow import upgrade_pr_hint

            print(upgrade_pr_hint())
            hints = {"claude": start_hint, "codex": codex_start_hint, "antigravity": antigravity_start_hint}
            for agent in [agent for agent in ADAPTERS if agent in agents] or ["claude"]:
                if agent in hints:
                    print(hints[agent]())
    except ConfigError as error:
        return report_config_error(error)
    except (InitError, TemplateError) as error:
        print(f"init: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
