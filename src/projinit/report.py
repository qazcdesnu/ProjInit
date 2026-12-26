"""The team-report hook: check worker reports and evaluations, and track the agents at work.

@doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
"""

import json
import os
import posixpath
import re
import subprocess
import sys
import time
from pathlib import Path

from projinit.board import BOARD_DOC, parse_board, team_state_dir
from projinit.config import ConfigError, Project, Role, load_project, role_of, slot_names
from projinit.guard import agent_worktree, locate
from projinit.lang import t, words
from projinit.signals import report_signals
from projinit.tasks import CriterionResult, run_criteria
from projinit.team import EVALUATOR, matches

_FIELD_RE = re.compile(r"^\s*- ([^:]+):\s*(.*)$")
_CODE_PATH_RE = re.compile(r"`([^`]+)`")
_STALE_SECONDS = 3600
# @doc: knowledge/semantic/design/Team.md#163-자동-반려
AUTO_REJECT_LIMIT = 3


def parse_section(text: str, title: str) -> dict[str, str] | None:
    """Return the fields of the last section with this title, or None.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line.strip() == f"## {title}"]
    if not starts:
        return None
    fields: dict[str, str] = {}
    for line in lines[starts[-1] + 1 :]:
        if line.startswith("#"):
            break
        match = _FIELD_RE.match(line)
        if match:
            fields[match.group(1).strip()] = match.group(2).strip()
    return fields


def _missing(fields: dict[str, str], names: tuple[str, ...]) -> list[str]:
    absent = [name for name in names if not fields.get(name)]
    return [t("필드 없음: {absent}", absent=", ".join(absent))] if absent else []


def check_worker_report(project: Project, role: Role, text: str, worktree: Path | None = None) -> list[str]:
    """Return the problems of a worker report; paths and changes are read in the worker's worktree when given.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @doc: knowledge/semantic/design/Team.md#164-구현
    """
    table = words()
    fields = parse_section(text, table.section_report)
    if fields is None:
        return [t("마지막 응답을 '## {section}' 절로 끝내야 함 (팀 규칙 4. {section})", section=table.section_report)]
    problems = _missing(
        fields,
        (table.field_task, table.field_result, table.field_changed, table.field_checks, table.field_basis, table.field_blockers),
    )
    result = fields.get(table.field_result, "")
    results = (table.done, table.blocked)
    if result and result not in results:
        problems.append(t("{field}는 {results}여야 함: {result}", field=table.field_result, results=t(" 또는 ").join(results), result=result))
    work = fields.get(table.field_task, "")
    board = project.doc_path(BOARD_DOC)
    assigned = {(item.id, item.role) for item in parse_board(board)[0]} if board.is_file() else set()
    if work and (work, role.name) not in assigned:
        problems.append(t("blackboard에 {work} → {name}로 맡긴 일이 없음", work=work, name=role.name))
    changed_text = fields.get(table.field_changed, "")
    if changed_text and changed_text != table.none:
        changed = _changed_files(worktree or project.root)
        for path in _CODE_PATH_RE.findall(changed_text) or [part.strip() for part in changed_text.split(",")]:
            path = report_path(project, path, worktree)
            if not matches(path, role.paths):
                problems.append(t("바꾼 파일이 범위 밖: {path}", path=path))
            elif changed is not None and path not in changed:
                problems.append(t("바꾼 파일이 git에서 바뀌지 않음: {path}", path=path))
    if result == table.done and fields.get(table.field_checks, "") in ("", table.none):
        problems.append(t("{result}가 {done}면 {checks}에 실행한 명령과 결과를 적어야 함", result=table.field_result, done=table.done, checks=table.field_checks))
    return problems


def report_path(project: Project, raw: str, worktree: Path | None = None) -> str:
    """Return a path from a report relative to the project root, or to the worker's worktree when given.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @doc: knowledge/semantic/design/Team.md#164-구현
    """
    text = raw.strip()
    path = Path(text)
    if path.is_absolute():
        found = locate(project, Path(os.path.normpath(path)))
        if found is not None:
            return found[1]
        roots = (project.root, project.root.resolve())
        for candidate in (Path(os.path.normpath(path)), path.resolve()):
            for root in roots:
                if candidate.is_relative_to(root):
                    return candidate.relative_to(root).as_posix() or "."
    inner = text.replace("\\", "/").strip("/")
    return posixpath.normpath(inner) if inner else text


def _changed_files(root: Path) -> set[str] | None:
    listed = subprocess.run(
        ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=all"],
        capture_output=True,
        encoding="utf-8",
    )
    if listed.returncode != 0:
        return None
    changed = set()
    for line in listed.stdout.splitlines():
        path = line[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        changed.add(path.strip().strip('"'))
    return changed


def auto_reject(project: Project, role: Role, fields: dict[str, str], worktree: Path | None = None) -> str | None:
    """Return why a finished worker goes back without the lead, or None; count the times per role and work item.

    Runs the done criteria of the reported work item (in the worker's worktree when given) and, in a
    worktree, checks that every changed file lies in the role's paths. After AUTO_REJECT_LIMIT times the
    report passes, once it carries the field that tells the lead.

    @doc: knowledge/semantic/design/Team.md#163-자동-반려
    @doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
    """
    table = words()
    work = fields.get(table.field_task, "")
    if fields.get(table.field_result) != table.done or not work:
        return None
    failed = _criteria_failures(project, work, worktree)
    failures = [result.describe() for result in failed]
    signals = [("auto-reject", f"{role.name}: {result.command}", result.describe().splitlines()[0]) for result in failed]
    if worktree is not None:
        changed = _changed_files(worktree) or set()
        outside = [t("역할 범위 밖 파일이 worktree에서 바뀜: {path}", path=path) for path in sorted(changed) if not matches(path, role.paths)]
        failures += outside
        signals += [("auto-reject", t("{name}: 역할 범위 밖 파일", name=role.name), outside[0])] if outside else []
    state = _reject_state(project, role.name, work)
    if not failures:
        state.unlink(missing_ok=True)
        return None
    count, asked = _read_state(state)
    who = t("team-report: {name}의 {work}", name=role.name, work=work)
    summary = "\n".join(f"- {failure}" for failure in failures)
    if count < AUTO_REJECT_LIMIT:
        _write_state(state, count + 1, False)
        notice = report_signals(project, signals)
        return (
            t("{who} 완료 조건이 채워지지 않아 되돌린다 (자동 반려 {count}/{auto_reject_limit}). 고친 뒤 다시 보고한다. 자기 범위 밖 때문이면 {result}를 {blocked}으로 보고한다.\n{summary}", result=table.field_result, blocked=table.blocked, who=who, count=count + 1, auto_reject_limit=AUTO_REJECT_LIMIT, summary=summary)
        ) + (f"\n{notice}" if notice else "")
    if fields.get(table.field_auto_reject) or asked:
        state.unlink(missing_ok=True)
        return None
    _write_state(state, count, True)
    return (
        t("{who} 자동 반려가 {auto_reject_limit}번을 넘었다. 더 고치지 말고 보고에 '- {field_auto_reject}: <남은 실패 요약>' 줄을 더해 다시 끝낸다. 리드가 이 줄을 본다.\n{summary}", who=who, auto_reject_limit=AUTO_REJECT_LIMIT, field_auto_reject=table.field_auto_reject, summary=summary)
    )


def _criteria_failures(project: Project, work: str, worktree: Path | None) -> list[CriterionResult]:
    target = Project(worktree, project.config) if worktree is not None else project
    try:
        results = run_criteria(target, work)
    except ValueError:
        return []
    return [result for result in results if not result.passed]


def _reject_state(project: Project, role: str, work: str) -> Path:
    return team_state_dir(project) / "rejects" / re.sub(r"[^A-Za-z0-9_.-]", "_", f"{role}--{work}")


def _read_state(path: Path) -> tuple[int, bool]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return int(data.get("count", 0)), bool(data.get("asked", False))
    except (OSError, ValueError, AttributeError):
        return 0, False


def _write_state(path: Path, count: int, asked: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"count": count, "asked": asked}) + "\n", encoding="utf-8", newline="\n")


def check_evaluation(project: Project, text: str) -> list[str]:
    """Return the problems of an evaluation.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    table = words()
    fields = parse_section(text, table.evaluation)
    if fields is None:
        return [t("마지막 응답을 '## {section}' 절로 끝내야 함 (팀 규칙 5. {section})", section=table.evaluation)]
    problems = _missing(
        fields,
        (table.field_task, table.field_worker, table.field_verdict, table.field_reject_reason, table.field_to_fix, table.field_checked),
    )
    verdict = fields.get(table.field_verdict, "")
    verdicts = (table.verdict_accept, table.verdict_reject)
    if verdict and verdict not in verdicts:
        problems.append(t("{field}은 {verdicts}여야 함: {verdict}", field=table.field_verdict, verdicts=t(" 또는 ").join(verdicts), verdict=verdict))
    worker = fields.get(table.field_worker, "")
    if worker and worker not in {role.name for role in project.config.team.roles}:
        problems.append(t("{field}가 설정의 역할이 아님: {worker}", field=table.field_worker, worker=worker))
    if verdict == table.verdict_reject:
        criteria = [part.strip() for part in fields.get(table.field_reject_reason, "").split(",") if part.strip()]
        if not criteria or any(criterion not in table.reject_criteria for criterion in criteria):
            problems.append(t("{reject}면 {field}을 {criteria} 가운데서 적어야 함", reject=table.verdict_reject, field=table.field_reject_reason, criteria=", ".join(table.reject_criteria)))
        if fields.get(table.field_to_fix, "") in ("", table.none):
            problems.append(t("{reject}면 {field}을 적어야 함", reject=table.verdict_reject, field=table.field_to_fix))
    return problems


def last_message(event: dict) -> str:
    """Return the last answer of the agent that is stopping.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    message = event.get("last_assistant_message")
    if isinstance(message, str) and message.strip():
        return message
    transcript = event.get("agent_transcript_path")
    if not transcript or not Path(transcript).is_file():
        return ""
    last = ""
    for line in Path(transcript).read_text(encoding="utf-8").splitlines():
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        payload = entry.get("message") if isinstance(entry, dict) else None
        if not isinstance(payload, dict) or payload.get("role") != "assistant":
            continue
        content = payload.get("content")
        texts = [content] if isinstance(content, str) else [
            part.get("text", "") for part in content or [] if isinstance(part, dict) and part.get("type") == "text"
        ]
        joined = "\n".join(text for text in texts if text)
        if joined.strip():
            last = joined
    return last


def _running_dir(project: Project) -> Path:
    return team_state_dir(project) / "running"


def _marker(project: Project, agent_id: str) -> Path:
    return _running_dir(project) / re.sub(r"[^A-Za-z0-9_.-]", "_", agent_id)


def running_agents(project: Project) -> list[str]:
    """Return the IDs of the team agents at work.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    folder = _running_dir(project)
    if not folder.is_dir():
        return []
    now = time.time()
    return sorted(path.name for path in folder.iterdir() if path.is_file() and now - path.stat().st_mtime < _STALE_SECONDS)


def team_report_main(argv: list[str] | None = None) -> int:
    """Run the team-report hook on the JSON from stdin; return 2 to send the agent back.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    @doc: knowledge/semantic/design/Team.md#163-자동-반려
    """
    try:
        event = json.loads(sys.stdin.read() or "{}")
        project = load_project(Path(argv[0] if argv else event.get("cwd") or "."))
    except (ConfigError, OSError, ValueError):
        return 0
    team = project.config.team
    agent_type = event.get("agent_type") or ""
    agent_id = event.get("agent_id") or ""
    if not team.enabled or not agent_id or (agent_type not in slot_names(team) and agent_type != EVALUATOR):
        return 0
    marker = _marker(project, agent_id)
    if event.get("hook_event_name") == "SubagentStart":
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(agent_type + "\n", encoding="utf-8", newline="\n")
        return 0
    text = last_message(event)
    role = role_of(team, agent_type)
    worktree = agent_worktree(project, event) if role else None
    if agent_type == EVALUATOR:
        problems = check_evaluation(project, text)
    else:
        problems = check_worker_report(project, role, text, worktree) if role else []
    who = f"{role.name}({agent_type})" if role else agent_type
    if problems and not event.get("stop_hook_active"):
        print(t("team-report: {who}의 마지막 응답을 고쳐 다시 끝낸다.", who=who), file=sys.stderr)
        for problem in problems:
            print(f"- {problem}", file=sys.stderr)
        return 2
    if role and not problems:
        reason = auto_reject(project, role, parse_section(text, words().section_report) or {}, worktree)
        if reason:
            print(reason, file=sys.stderr)
            return 2
    marker.unlink(missing_ok=True)
    return 0
