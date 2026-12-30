"""The projinit status command: the settings and the work of a project now, on one screen.

@doc: knowledge/semantic/design/Guide.md#33-projinit-status
@doc: knowledge/semantic/design/Guide.md#34-새-버전-여부
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from projinit.check_materials import material_files
from projinit.check_tasks import REVIEW_DOC, parse_reviews
from projinit.config import CONFIG_FILE, ConfigError, Project, load_project, report_config_error
from projinit.feedback import list_drafts
from projinit.handoff import current_run, ongoing_records
from projinit.help import run_command
from projinit.init import DEFAULT_SOURCE, package_version
from projinit.lang import t, words
from projinit.signals import local_folder
from projinit.system import use_utf8_streams
from projinit.workflow import upgrade_pr_problems

# @doc: knowledge/semantic/design/Guide.md#34-새-버전-여부
REMOTE_TIMEOUT = 3
# @doc: knowledge/semantic/design/Guide.md#33-projinit-status
# @doc: knowledge/semantic/design/Language.md#98-메시지-표
def unknown() -> str:
    """Return what a status line shows when it cannot be read."""
    return t("확인하지 못함")


_TAG_RE = re.compile(r"refs/tags/v(\d+)\.(\d+)\.(\d+)(?:\^\{\})?$")
_VERSION_RE = re.compile(r"(\d+)\.(\d+)\.(\d+)")
_SOURCE_PREFIX = "git+"


@dataclass(frozen=True)
class StatusLine:
    """One line of the status: its name, what it shows as text and as data, and the help topic behind it.

    @doc: knowledge/semantic/design/Guide.md#33-projinit-status
    """

    key: str
    label: str
    text: str
    data: object
    topic: str


def remote_tags(url: str) -> str | None:
    """Return what git ls-remote --tags prints for a repository, or None when it fails or takes too long.

    @doc: knowledge/semantic/design/Guide.md#34-새-버전-여부
    """
    # Nothing of the project is sent: the call names only the ProjInit repository, and never waits for a password.
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    try:
        done = subprocess.run(
            ["git", "ls-remote", "--tags", url], capture_output=True, encoding="utf-8", timeout=REMOTE_TIMEOUT, env=env
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout if done.returncode == 0 else None


def latest_version(tags: str) -> str | None:
    """Return the highest v<x.y.z> tag in the output of git ls-remote as x.y.z, or None when there is none.

    @doc: knowledge/semantic/design/Guide.md#34-새-버전-여부
    """
    found = [tuple(int(part) for part in match.groups()) for line in tags.splitlines() if (match := _TAG_RE.search(line.strip()))]
    return ".".join(str(part) for part in max(found)) if found else None


def _version(project: Project, offline: bool) -> tuple[str, object]:
    config = project.config
    # A project that runs the tree's own code pins no version; the running package is the version it uses.
    version = config.version or package_version()
    data: dict[str, object] = {"project": version, "latest": None, "newer": None}
    if offline:
        return t("{version} (새 버전은 묻지 않음)", version=version), data
    tags = remote_tags((config.source or DEFAULT_SOURCE).removeprefix(_SOURCE_PREFIX))
    latest = latest_version(tags) if tags is not None else None
    current = _VERSION_RE.fullmatch(version)
    if latest is None or current is None:
        return t("{version} (새 버전 확인하지 못함)", version=version), data
    newer = tuple(int(part) for part in latest.split(".")) > tuple(int(part) for part in current.groups())
    data.update(latest=latest, newer=newer)
    return (t("{version} (새 버전 {latest}이 있음)", version=version, latest=latest) if newer else t("{version} (최신)", version=version)), data


def _agents(project: Project, offline: bool) -> tuple[str, object]:
    agents = list(project.config.agents)
    return ", ".join(agents) or t("없음"), agents


def _current_agent(project: Project, offline: bool) -> tuple[str, object]:
    from projinit.agent_env import AGENT_NAMES, current_agent, unlisted_agent_note

    agent = current_agent()
    if agent is None:
        return t("모름(에이전트 밖에서 실행)"), {"name": None, "listed": None}
    listed = agent in project.config.agents
    data = {"name": agent, "listed": listed}
    return (AGENT_NAMES[agent] if listed else unlisted_agent_note(project.config) or AGENT_NAMES[agent]), data


def _workflow(project: Project, offline: bool) -> tuple[str, object]:
    config = project.config
    # With the upgrade PR on, ask GitHub whether it can run (E333); None when not asked or nothing could be asked.
    problems = upgrade_pr_problems(project.root) if config.upgrade_pr and not offline else None
    data = {"pr_unit": config.pr_unit, "questions": config.questions, "upgrade_pr": config.upgrade_pr, "upgrade_pr_problems": problems}
    text = t("PR 단위 {pr_unit}, 질문 시점 {questions}, 갱신 PR {upgrade_pr}", pr_unit=config.pr_unit, questions=config.questions, upgrade_pr=t("켬") if config.upgrade_pr else t("끔"))
    return " ".join([text + ("." if problems else ""), *(problems or ())]), data


def _team(project: Project, offline: bool) -> tuple[str, object]:
    team = project.config.team
    data = {"enabled": team.enabled, "roles": len(team.roles), "slots": team.slots}
    if not team.enabled:
        return t("끔"), data
    return t("켬, 역할 {count}개, 작업자 칸 {slots}개", count=len(team.roles), slots=team.slots), data


def _materials(project: Project, offline: bool) -> tuple[str, object]:
    config = project.config
    folders = ((config.reference, project.reference_dir), (config.legacy, project.legacy_dir), (config.private, project.private_dir))
    data = {name.strip("/"): len(material_files(folder)) for name, folder in folders}
    return ", ".join(t("{name}/ {count}개", name=name, count=count) for name, count in data.items()), data


def _feedback(project: Project, offline: bool) -> tuple[str, object]:
    mode = project.config.feedback
    # Outside a git repository there is no place for drafts, so there are none to send.
    drafts = sum(1 for draft in list_drafts(project.root) if draft.open) if local_folder(project.root) is not None else 0
    return t("모드 {mode}, 보내지 않은 초안 {drafts}개", mode=mode, drafts=drafts), {"mode": mode, "drafts": drafts}


def _reviews(project: Project, offline: bool) -> tuple[str, object]:
    path = project.doc_path(REVIEW_DOC)
    left = sum(1 for item in parse_reviews(path)[0] if item.status != "x") if path.is_file() else 0
    return t("남은 항목 {left}개", left=left), left


def _ongoing(project: Project, offline: bool) -> tuple[str, object]:
    works = []
    for record in ongoing_records(project):
        title = record.lines[0][1].removeprefix("## ").removeprefix(record.id).strip() if record.lines else ""
        works.append({"id": record.id, "title": title})
    run = current_run(project)
    state = run.fields.get(words().field_state, "") if run is not None else None
    text = ", ".join(f"{work['id']} {work['title']}".strip() for work in works) or t("없음")
    text += t(", 자율 실행 {value}({start} ~ {end})", value=state or unknown(), start=run.start, end=run.end) if run is not None else t(", 자율 실행 아님")
    return text, {"works": works, "run": state}


_LINES: tuple[tuple[str, str, Callable[[Project, bool], tuple[str, object]]], ...] = (
    ("version", "upgrade", _version),
    ("agents", "agents", _agents),
    ("current_agent", "agents", _current_agent),
    ("workflow", "workflow", _workflow),
    ("team", "team", _team),
    ("materials", "materials", _materials),
    ("feedback", "feedback", _feedback),
    ("reviews", "workflow", _reviews),
    ("ongoing", "workflow", _ongoing),
)


def _labels() -> dict[str, str]:
    return {
        "version": t("버전"),
        "agents": t("에이전트"),
        "current_agent": t("지금 에이전트"),
        "workflow": t("작업 방식"),
        "team": t("팀"),
        "materials": t("자료 폴더"),
        "feedback": t("개선 보고"),
        "reviews": t("검토 대기"),
        "ongoing": t("진행 중"),
    }


def read_status(project: Project, offline: bool = False) -> list[StatusLine]:
    """Return the nine lines of the status; a line that cannot be read says so and the others stay.

    @doc: knowledge/semantic/design/Guide.md#33-projinit-status
    """
    lines = []
    labels = _labels()
    for key, topic, read in _LINES:
        try:
            text, data = read(project, offline)
        except Exception:  # noqa: BLE001 - whatever breaks one line, the status still shows the other lines
            text, data = unknown(), None
        lines.append(StatusLine(key, labels[key], text, data, topic))
    return lines


def render_status(lines: list[StatusLine], command: str = "projinit") -> str:
    """Return the status as markdown, each line ending with the help topic to read about it.

    @doc: knowledge/semantic/design/Guide.md#33-projinit-status
    """
    body = [f"- {line.label}: {line.text} (`{command} help {line.topic}`)" for line in lines]
    return "\n".join([t("# ProjInit 상태"), "", *body]) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Show the status of the project at the root as text or JSON; return the exit code. Writes nothing.

    @doc: knowledge/semantic/design/Guide.md#33-projinit-status
    """
    use_utf8_streams()
    parser = argparse.ArgumentParser(prog="projinit status", description=t("지금 설정과 할 일을 한 화면에 보여 준다"))
    parser.add_argument("--root", default=".", help=t("프로젝트 폴더(기본: 지금 폴더)"))
    parser.add_argument("--json", action="store_true", help=t("기계가 읽는 JSON으로 출력"))
    parser.add_argument("--offline", action="store_true", help=t("새 버전과 갱신 PR 상태를 묻지 않는다"))
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if not (root / CONFIG_FILE).is_file():
        print(t("초기화하지 않은 폴더다: {root}\n`projinit help start`로 시작하는 법을 본다.", root=root), file=sys.stderr)
        return 1
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    lines = read_status(project, args.offline)
    if args.json:
        print(json.dumps({line.key: line.data for line in lines}, ensure_ascii=False, indent=2))
    else:
        print(render_status(lines, run_command(project.config)), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
