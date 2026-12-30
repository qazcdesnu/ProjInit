"""The projinit help command: one set of help topics, read from the package and shown as markdown.

@doc: knowledge/semantic/design/Guide.md#2-도움말-원본
@doc: knowledge/semantic/design/Guide.md#31-projinit-help
"""

import argparse
import re
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

from projinit import lang
from projinit.check_hooks import projinit_command
from projinit.config import CONFIG_FILE, Config, ConfigError, load_config
from projinit.system import use_utf8_streams
from projinit.lang import MessageTable, t

# @doc: knowledge/semantic/design/Guide.md#21-위치와-주제
HELP_DIR = Path(__file__).resolve().parent / "help"
# @doc: knowledge/semantic/design/Guide.md#22-주제-파일의-형식
COMMAND_MARK = "<projinit>"
# @doc: knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류
HUMAN = "human"
# @doc: knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류
RECORD = "record"
# @doc: knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류
HOOK = "hook"

# Topic key -> the settings keys the topic guides; the order is the order of the topic list.
# @doc: knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결
TOPICS: dict[str, tuple[str, ...]] = {
    "start": (),
    "setup": ("workflow.pr_unit", "workflow.questions", "team.enabled", "feedback.mode", "projinit.agents", "projinit.language"),
    "workflow": ("workflow.pr_unit", "workflow.questions", "workflow.upgrade_pr", "workflow.stop_limit", "workflow.host_branches"),
    "materials": ("paths.reference", "paths.legacy", "paths.private", "paths.data"),
    "team": ("team.enabled", "team.roles", "team.slots", "team.isolation", "team.evaluator_model", "team.lead_paths", "team.shared_read"),
    "agents": ("projinit.agents",),
    "upgrade": ("projinit.version", "workflow.upgrade_pr"),
    "feedback": ("feedback.mode",),
    "rules": ("rules.check_paths",),
    "memory": (),
    "checks": ("check.commands", "check.reuse_passed", "paths.code_roots"),
    "terms": (),
}

# Settings keys no topic guides, each with the reason.
def _unguided_reasons() -> dict[str, str]:
    return {
        "projinit.source": t("초기화가 적는 ProjInit의 출처라 사람이 바꾸지 않는다"),
        "projinit.command": t("ProjInit 저장소처럼 작업 트리의 코드로 돌릴 때만 쓰는 실행 명령이다"),
        "paths.knowledge": t("지식 저장소의 위치는 초기화가 정하고 갱신이 옮긴다"),
        "paths.entry": t("진입 문서의 이름은 초기화가 정한다"),
        "check.commit_baseline": t("커밋 검사의 기준 커밋은 초기화나 갱신이 적는다"),
        "integrations.orca.enabled": t("Orca 연동은 따로 쓰는 실험 기능이라 README의 Orca 절이 안내한다"),
    }


# @doc: knowledge/semantic/design/Guide.md#7-빠진-도움말-검사
UNGUIDED: Mapping[str, str] = MessageTable(_unguided_reasons)


@dataclass(frozen=True)
class Command:
    """One projinit subcommand in the help: who uses it, what it does, and the topic that guides it.

    @doc: knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결
    """

    name: str
    kind: str
    topic: str

    @property
    def summary(self) -> str:
        """The one-line summary of the command in the current language."""
        return _command_summaries()[self.name]


# @doc: knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결
COMMANDS: tuple[Command, ...] = (
    Command("init", HUMAN, "start"),
    Command("upgrade", HUMAN, "upgrade"),
    Command("help", HUMAN, "start"),
    Command("status", HUMAN, "start"),
    Command("workflow", HUMAN, "workflow"),
    Command("team", HUMAN, "team"),
    Command("check", HUMAN, "checks"),
    Command("memory", HUMAN, "memory"),
    Command("rules", HUMAN, "rules"),
    Command("feedback", HUMAN, "feedback"),
    Command("tasks", HUMAN, "workflow"),
    Command("trace", HUMAN, "checks"),
    Command("task", RECORD, "memory"),
    Command("issue", RECORD, "memory"),
    Command("event", RECORD, "memory"),
    Command("fact", RECORD, "memory"),
    Command("run", RECORD, "workflow"),
    Command("handoff", RECORD, "workflow"),
    Command("worktree", RECORD, "team"),
    Command("commit-msg", HOOK, "checks"),
    Command("commits", HOOK, "checks"),
    Command("pr-order", HOOK, "checks"),
    Command("context", HOOK, "materials"),
    Command("team-board", HOOK, "team"),
    Command("team-guard", HOOK, "team"),
    Command("team-report", HOOK, "team"),
)


def _command_summaries() -> dict[str, str]:
    return {
        "init": t("폴더를 초기화하거나 공통 파일을 다시 만든다"),
        "upgrade": t("초기화한 프로젝트를 새 ProjInit 버전으로 올린다"),
        "help": t("주제별 도움말을 보여 준다"),
        "status": t("지금 설정과 할 일을 한 화면에 보여 준다"),
        "workflow": t("작업 방식(PR 단위, 질문 시점, 갱신 PR)을 보거나 바꾼다"),
        "team": t("팀을 켜고 끄고, 역할과 작업자 칸을 보거나 바꾼다"),
        "check": t("모든 검사와 프로젝트의 테스트를 한 번에 돌린다"),
        "memory": t("지난 결정과 사건, 작업 기록을 찾는다"),
        "rules": t("규칙의 쓰임을 세고 규칙 후보를 고른다"),
        "feedback": t("개선 보고 모드를 바꾸고 초안을 다루고 보낸다"),
        "tasks": t("작업의 상태와 지금 시작할 수 있는 작업을 보여 준다"),
        "trace": t("문서 절과 코드를 잇는 포인터를 묻는다"),
        "task": t("작업의 시작, 진행, 완료를 기록한다"),
        "issue": t("이슈를 등록하고 닫는다"),
        "event": t("사건 기록에 사건을 적는다"),
        "fact": t("사실·결정 목록에 항목을 올리거나 대체한다"),
        "run": t("자율 실행의 시작, 멈춤, 끝을 기록한다"),
        "handoff": t("새 세션이 이어받을 작업 상태를 보여 준다"),
        "worktree": t("git worktree에서 일할 준비를 점검한다"),
        "commit-msg": t("커밋 메시지를 검사한다"),
        "commits": t("커밋 제목과 PR 제목, 브랜치 이름을 검사한다"),
        "pr-order": t("PR의 순서를 검사한다"),
        "context": t("세션을 시작할 때의 안내를 만든다"),
        "team-board": t("작업자에게 blackboard를 넣어 준다"),
        "team-guard": t("작업자의 범위 밖 읽기와 쓰기를 막는다"),
        "team-report": t("작업자의 보고를 검사한다"),
    }

_TEAM_VALUES: dict[str, Callable[[Config], object]] = {
    "team.enabled": lambda config: config.team.enabled,
    "team.roles": lambda config: tuple(role.name for role in config.team.roles),
    "team.slots": lambda config: config.team.slots,
    "team.isolation": lambda config: config.team.isolation,
    "team.evaluator_model": lambda config: config.team.evaluator_model,
    "team.lead_paths": lambda config: config.team.lead_paths,
    "team.shared_read": lambda config: config.team.shared_read,
}
# Settings key -> how to read its value now. The Config field names differ from the keys, so each is spelled out.
_VALUES: dict[str, Callable[[Config], object]] = {
    "projinit.version": lambda config: config.version,
    "projinit.agents": lambda config: config.agents,
    "projinit.language": lambda config: config.language,
    "paths.code_roots": lambda config: config.code_roots,
    "paths.reference": lambda config: config.reference,
    "paths.legacy": lambda config: config.legacy,
    "paths.private": lambda config: config.private,
    "paths.data": lambda config: config.data,
    "check.commands": lambda config: config.check_commands,
    "check.reuse_passed": lambda config: config.reuse_passed,
    "workflow.pr_unit": lambda config: config.pr_unit,
    "workflow.questions": lambda config: config.questions,
    "workflow.upgrade_pr": lambda config: config.upgrade_pr,
    "workflow.stop_limit": lambda config: config.stop_limit,
    "workflow.host_branches": lambda config: config.host_branches,
    "rules.check_paths": lambda config: config.rule_check_paths,
    "feedback.mode": lambda config: config.feedback,
    **_TEAM_VALUES,
}
_LIST_LIMIT = 8
_REGION_OPEN_RE = re.compile(r"<!-- projinit:help (\S+) -->")
_REGION_CLOSE = "<!-- /projinit:help -->"


def help_dir() -> Path:
    """Return the topic folder of the current language, or the Korean one while that language has no topics.

    @doc: knowledge/semantic/design/Language.md#9-구현
    @doc: knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2
    """
    folder = HELP_DIR / lang.current()
    return folder if folder.is_dir() else HELP_DIR / lang.DEFAULT


def topic_path(key: str) -> Path:
    """Return the file of a topic in the package.

    @doc: knowledge/semantic/design/Guide.md#21-위치와-주제
    """
    return help_dir() / f"{key}.md"


def read_topic(key: str) -> str:
    """Return the text of a topic as written, with the command mark still in it.

    @doc: knowledge/semantic/design/Guide.md#22-주제-파일의-형식
    """
    return topic_path(key).read_text(encoding="utf-8")


def topic_heading(key: str) -> tuple[str, str]:
    """Return the title and the one-line summary of a topic: its first line and the paragraph after it.

    @doc: knowledge/semantic/design/Guide.md#22-주제-파일의-형식
    """
    lines = [line.strip() for line in read_topic(key).splitlines() if line.strip()]
    return lines[0].removeprefix("# "), lines[1]


def find_topic(name: str) -> str | None:
    """Return the topic behind a name: the topic key itself, or the topic of the command with that name.

    @doc: knowledge/semantic/design/Guide.md#31-projinit-help
    """
    if name in TOPICS:
        return name
    return next((command.topic for command in COMMANDS if command.name == name), None)


def setting_value(config: Config, key: str) -> str:
    """Return the value a guided settings key has now, as the text the help shows.

    @doc: knowledge/semantic/design/Guide.md#31-projinit-help
    """
    value = _VALUES[key](config)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, tuple):
        # A long list (the lead's write scope) would bury the other values; the settings file has it.
        return t("{count}개", count=len(value)) if len(value) > _LIST_LIMIT else ", ".join(value) or t("(비어 있음)")
    return str(value) or t("(비어 있음)")


def run_command(config: Config | None) -> str:
    """Return the command that runs projinit: the one of the project, or plain projinit outside a project.

    @doc: knowledge/semantic/design/Guide.md#22-주제-파일의-형식
    """
    return (projinit_command(config) if config is not None else None) or "projinit"


def _topic_table() -> list[str]:
    lines = [t("| 주제 | 제목 | 설명 |"), "| --- | --- | --- |"]
    for key in TOPICS:
        title, summary = topic_heading(key)
        lines.append(f"| `{key}` | {title} | {summary} |")
    return lines


def render_topic_list(config: Config | None = None) -> str:
    """Return the topic list: key, title and one-line summary of each topic, and where to go next.

    @doc: knowledge/semantic/design/Guide.md#31-projinit-help
    """
    lines = [t("# ProjInit 도움말"), "", *_topic_table()]
    lines += ["", t("`{command} help <주제>`로 자세히, `{command} status`로 지금 설정을 본다.", command=COMMAND_MARK)]
    return "\n".join(lines).replace(COMMAND_MARK, run_command(config)) + "\n"


def render_topic(key: str, config: Config | None = None) -> str:
    """Return the text of a topic with the run command filled in and, inside a project, the values now.

    @doc: knowledge/semantic/design/Guide.md#31-projinit-help
    """
    text = read_topic(key).rstrip("\n").replace(COMMAND_MARK, run_command(config)) + "\n"
    if config is None or not TOPICS[key]:
        return text
    values = [f"- `{setting}`: `{setting_value(config, setting)}`" for setting in TOPICS[key]]
    return text + "\n" + "\n".join([lang.words().help_values_heading, "", *values]) + "\n"


def _command_lines(kind: str) -> list[str]:
    commands = [command for command in COMMANDS if command.kind == kind]
    width = max(len(command.name) for command in commands)
    return [f"  {command.name.ljust(width)}  {command.summary}" for command in commands]


def _next_help() -> str:
    return t("명령마다의 옵션은 `projinit <명령> --help`로, 주제별 도움말은 `projinit help`로 본다.")


def usage() -> str:
    """Return the text of projinit --help: the commands people use, the ones agents use, then the hook ones.

    @doc: knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류
    """
    hooks = ", ".join(command.name for command in COMMANDS if command.kind == HOOK)
    lines = [
        t("ProjInit: 프로젝트에 문서와 코드의 규칙을 깔고, 에이전트가 그 규칙대로 일하게 한다."),
        "",
        t("쓰는 법: projinit <명령> [옵션]"),
        "",
        t("사람이 쓰는 명령"),
        *_command_lines(HUMAN),
        "",
        t("에이전트가 쓰는 명령"),
        *_command_lines(RECORD),
        "",
        t("hook과 CI가 부르는 명령"),
        f"  {hooks}",
        "",
        _next_help(),
    ]
    return "\n".join(lines) + "\n"


def unknown_command(name: str) -> str:
    """Return what to write to standard error for a command projinit does not have.

    @doc: knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류
    """
    return "\n".join([t("모르는 명령: {name}", name=name), "", t("사람이 쓰는 명령"), *_command_lines(HUMAN), "", _next_help()]) + "\n"


def _project_config(root: Path) -> Config | None:
    # A folder without a readable settings file is shown the plain text, like outside a project.
    if not (root / CONFIG_FILE).is_file():
        return None
    try:
        return load_config(root)
    except (ConfigError, OSError, UnicodeDecodeError):
        return None


def main(argv: list[str] | None = None) -> int:
    """Show the topic list, or the topic behind a topic key or a command name; return the exit code.

    @doc: knowledge/semantic/design/Guide.md#31-projinit-help
    """
    use_utf8_streams()
    parser = argparse.ArgumentParser(prog="projinit help", description=t("주제별 도움말을 보여 준다"))
    parser.add_argument("name", nargs="?", help=t("주제 열쇠나 명령 이름. 없으면 주제 목록"))
    parser.add_argument("--root", default=".", help=t("프로젝트 폴더(기본: 지금 폴더)"))
    args = parser.parse_args(argv)
    config = _project_config(Path(args.root).resolve())
    if args.name is None:
        print(render_topic_list(config), end="")
        return 0
    key = find_topic(args.name)
    if key is None:
        print(t("모르는 주제나 명령: {name}", name=args.name) + "\n", file=sys.stderr)
        print(render_topic_list(config), end="", file=sys.stderr)
        return 1
    print(render_topic(key, config), end="")
    return 0


class ReadmeError(Exception):
    """Help regions of a README that cannot be rewritten: an unknown region name or a region left open.

    @doc: knowledge/semantic/design/Guide.md#83-readme의-도움말-구역
    """


def _commands_region() -> list[str]:
    rows = [f"| `projinit {command.name}` | {command.summary} |" for command in COMMANDS if command.kind == HUMAN]
    return [t("| 명령 | 하는 일 |"), "| --- | --- |", *rows]


def _setup_region() -> list[str]:
    section = read_topic("setup").split(f"\n{lang.words().help_settings_heading}\n", 1)[1].split("\n## ", 1)[0]
    return [line for line in section.splitlines() if line.startswith("|")]


# Region name -> the lines the help source gives for it.
# @doc: knowledge/semantic/design/Guide.md#83-readme의-도움말-구역
README_REGIONS: dict[str, Callable[[], list[str]]] = {
    "commands": _commands_region,
    "topics": _topic_table,
    "setup": _setup_region,
}


def readme_region(name: str, language: str | None = None) -> str:
    """Return the text of one help region of the README in a language (the current one if None), with plain projinit as the run command.

    @doc: knowledge/semantic/design/Guide.md#83-readme의-도움말-구역
    @doc: knowledge/semantic/design/Language.md#54-도움말과-readme
    """
    if name not in README_REGIONS:
        raise ReadmeError(t("모르는 구역: {name} ({regions} 중 하나여야 함)", name=name, regions=", ".join(README_REGIONS)))
    with lang.using(language or lang.current()):
        lines = README_REGIONS[name]()
    # A README is read outside any project, so the command mark becomes the plain command.
    return "\n".join(lines).replace(COMMAND_MARK, "projinit") + "\n"


def rewrite_readme(text: str, language: str | None = None) -> tuple[str, list[str]]:
    """Return a README with every help region rewritten from the source of a language, and the names of the regions that differed.

    The language is the current one if None.

    @doc: knowledge/semantic/design/Guide.md#83-readme의-도움말-구역
    @doc: knowledge/semantic/design/Language.md#54-도움말과-readme
    """
    written: list[str] = []
    changed: list[str] = []
    region: str | None = None
    old: list[str] = []
    for line in text.splitlines(keepends=True):
        opened = _REGION_OPEN_RE.fullmatch(line.rstrip("\r\n"))
        if region is None:
            written.append(line)
            if opened:
                region, old = opened.group(1), []
        elif opened:
            raise ReadmeError(t("구역 {region}을 닫는 표시({mark})가 없음", region=region, mark=_REGION_CLOSE))
        elif line.rstrip("\r\n") == _REGION_CLOSE:
            new = readme_region(region, language)
            # Git on Windows checks the README out with CRLF; the same text with other line ends is not a difference.
            if "".join(old).replace("\r\n", "\n") == new:
                written += [*old, line]
            else:
                changed.append(region)
                written += [new, line]
            region = None
        else:
            old.append(line)
    if region is not None:
        raise ReadmeError(t("구역 {region}을 닫는 표시({mark})가 없음", region=region, mark=_REGION_CLOSE))
    return "".join(written), changed


def readme_main(argv: list[str] | None = None) -> int:
    """Rewrite the help regions of a README from the source of --language, or with --check only tell which differ.

    Returns the exit code.

    @doc: knowledge/semantic/design/Guide.md#83-readme의-도움말-구역
    @doc: knowledge/semantic/design/Language.md#54-도움말과-readme
    """
    use_utf8_streams()
    parser = argparse.ArgumentParser(prog="python -m projinit.help", description=t("README의 도움말 구역을 원본에서 다시 쓴다"))
    parser.add_argument("--readme", required=True, type=Path, help=t("도움말 구역이 있는 파일"))
    parser.add_argument("--check", action="store_true", help=t("쓰지 않고, 원본과 다른 구역이 있으면 종료 코드 1"))
    parser.add_argument("--language", choices=lang.LANGUAGES, default=lang.DEFAULT, help=t("구역을 만들 도움말 원본의 언어(기본: ko)"))
    args = parser.parse_args(argv)
    try:
        # newline="" keeps the line ends as they are, so the text outside the regions is not touched.
        with args.readme.open(encoding="utf-8", newline="") as file:
            text = file.read()
        new, changed = rewrite_readme(text, args.language)
    except (OSError, UnicodeDecodeError, ReadmeError) as error:
        print(f"{args.readme}: {error}", file=sys.stderr)
        return 1
    if not changed:
        print(t("{readme}: 도움말 구역이 원본과 같음", readme=args.readme))
        return 0
    if args.check:
        print(t("{readme}: 원본과 다른 도움말 구역: {changed}", readme=args.readme, changed=", ".join(changed)), file=sys.stderr)
        return 1
    args.readme.write_text(new, encoding="utf-8", newline="\n")
    print(t("{readme}: 도움말 구역을 다시 씀: {changed}", readme=args.readme, changed=", ".join(changed)))
    return 0


if __name__ == "__main__":
    # The README tool is for developing ProjInit itself, so only this entry takes --readme; projinit help does not.
    arguments = sys.argv[1:]
    sys.exit(readme_main(arguments) if any(argument.startswith("--readme") for argument in arguments) else main(arguments))
