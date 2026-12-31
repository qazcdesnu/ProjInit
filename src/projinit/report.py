"""The team-report hook: check worker reports and evaluations, and track the agents at work.

@doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
"""

import json
import os
import posixpath
import re
from pathlib import Path

from projinit.agents import get_adapter
from projinit.board import BOARD_DOC, parse_board
from projinit.config import Project, Role, load_project, role_of
from projinit.guard import agent_worktree, locate
from projinit.lang import t, words
from projinit.signals import report_signals
from projinit.tasks import CriterionResult, run_criteria
from projinit.team import EVALUATOR, matches
from projinit.team_events import TeamCall, hold_back, let_through, run_team_hook
from projinit.team_state import (
    REPORTED,
    SENT_BACK,
    add_note,
    changed_files,
    finish_working,
    has_note,
    is_member,
    mark_working,
    outside_changes,
    running_agents as running_agents,
    team_state_dir,
)

_FIELD_RE = re.compile(r"^(\s*)[-*] ([^:]+):\s*(.*)$")
_CODE_PATH_RE = re.compile(r"`([^`]+)`")
_GLOB_RE = re.compile(r"[*?]+")
# @doc: knowledge/semantic/design/Team.md#163-자동-반려
AUTO_REJECT_LIMIT = 3


def parse_section(text: str, title: str) -> dict[str, str] | None:
    """Return the fields of the last section with this title, or None.

    A value goes on over the indented lines below its field. Bold marks around a name or a value are dropped.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @doc: knowledge/semantic/design/Team.md#19-보고가-리드에게-오지-않은-까닭-m28-t4
    """
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines) if line.strip() == f"## {title}"]
    if not starts:
        return None
    fields: dict[str, list[str]] = {}
    value: list[str] | None = None
    level = None
    for line in lines[starts[-1] + 1 :]:
        if line.startswith("#"):
            break
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        match = _FIELD_RE.match(line)
        if match and (level is None or indent <= level):
            level = indent
            name, first = _bold_name(match.group(2).strip(), match.group(3).strip())
            value = fields[name] = [first] if first else []
        elif value is not None and level is not None and indent > level:
            value.append(line.strip())
        else:
            value = None
    return {name: _plain("\n".join(found)) for name, found in fields.items()}


def _bold_name(name: str, value: str) -> tuple[str, str]:
    """Return a field's name and value without the bold marks around the name, wherever the colon stands."""
    if not name.startswith("**"):
        return name, value
    name = name[2:]
    if name.endswith("**"):
        return name[:-2].strip(), value
    return name.strip(), value.removeprefix("**").strip()


def _plain(value: str) -> str:
    """Return a value without its empty items, the list mark of a single item and the bold marks around the whole of it."""
    value = "\n".join(line for line in value.split("\n") if line.strip("-* "))
    if "\n" not in value and value.startswith(("- ", "* ")):
        value = value[2:].strip()
    if len(value) > 4 and value.startswith("**") and value.endswith("**") and "**" not in value[2:-2]:
        value = value[2:-2].strip()
    return value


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
        problems += _changed_file_problems(project, role, changed_text, worktree)
    if result == table.done and fields.get(table.field_checks, "") in ("", table.none):
        problems.append(t("{result}가 {done}면 {checks}에 실행한 명령과 결과를 적어야 함", result=table.field_result, done=table.done, checks=table.field_checks))
    return problems


def _changed_file_problems(project: Project, role: Role, text: str, worktree: Path | None) -> list[str]:
    root = worktree or project.root
    changed = changed_files(root)
    paths = _reported_paths(project, text, worktree, changed or set())
    if not paths:
        return [
            t("{field}에서 경로를 읽지 못함: 프로젝트 루트 기준 경로를 백틱 안에 적는다. 바꾼 파일이 없으면 '{none}'", field=words().field_changed, none=words().none)
        ]
    problems = []
    for path in paths:
        files = _files_under(path, changed or set())
        # What a folder or a glob would hold tells its scope when nothing inside it changed.
        example = _GLOB_RE.sub("x", path) if _GLOB_RE.search(path) else f"{path}/x" if (root / path).is_dir() else path
        if not any(matches(file, role.paths) for file in files or [example]):
            problems.append(t("바꾼 파일이 범위 밖: {path}", path=path))
        elif changed is not None and not files:
            problems.append(t("바꾼 파일이 git에서 바뀌지 않음: {path}", path=path))
    return problems


def _files_under(path: str, changed: set[str]) -> list[str]:
    """Return the changed files a reported path stands for: the file itself, those in the folder, or those the glob matches."""
    if path in changed:
        return [path]
    if _GLOB_RE.search(path):
        return [file for file in changed if matches(file, (path,))]
    return [file for file in changed if path == "." or file.startswith(f"{path}/")]


def _reported_paths(project: Project, text: str, worktree: Path | None, changed: set[str]) -> list[str]:
    """Return the paths of a changed-files value, leaving out names that only look like one (a symbol, a file's bare name)."""
    root = worktree or project.root

    def read(raw: str) -> str | None:
        if not raw.strip():
            return None
        path = report_path(project, raw, worktree)
        try:
            return path if "/" in raw or path in changed or (root / path).exists() else None
        except OSError:
            return None

    found = [path for raw in _CODE_PATH_RE.findall(text) if (path := read(raw))]
    if not found:
        for part in re.split(r"[,\n]", text.replace("`", "")):
            part = re.sub(r"^[-*] ", "", part.strip())
            whole = read(part) if not re.search(r"\s", part) or (root / part).is_file() or part in changed else None
            found += [whole] if whole else [path for word in part.split() if (path := read(word.strip("():;")))]
    return list(dict.fromkeys(found))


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
        changed = changed_files(worktree) or set()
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
        parts = re.split(r"[,\n]", fields.get(table.field_reject_reason, ""))
        criteria = [criterion for part in parts if (criterion := part.strip("-* "))]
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


def _send_back_reason(project: Project, event: dict, text: str, sent_back: bool) -> tuple[str | None, bool]:
    """Return why the answer of a finishing agent goes back, or None, and whether that is for its form.

    Its form, and files changed outside the scope, send an answer back only once; the done criteria count their own times.
    """
    agent_type = event["agent_type"]
    role = role_of(project.config.team, agent_type)
    worktree = agent_worktree(project, event) if role else None
    table = words()
    fields = (parse_section(text, table.section_report) or {}) if role else {}
    if agent_type == EVALUATOR:
        problems = check_evaluation(project, text)
    else:
        problems = check_worker_report(project, role, text, worktree) if role else []
    if not sent_back:
        outside = []
        if role and worktree is None and fields.get(table.field_result) != table.blocked:
            outside = outside_changes(project, event["agent_id"], role)
        found = problems + (
            [
                t("맡은 범위 밖에서 바뀐 파일: {paths}. 직접 바꾼 것이면 직접 바꾼 부분만 되돌린다. 아니면 건드리지 말고 '{field}'에 적는다", paths=", ".join(outside), field=table.field_blockers)
            ]
            if outside
            else []
        )
        if found:
            who = f"{role.name}({agent_type})" if role else agent_type
            head = t("team-report: {who}의 마지막 응답을 고쳐 다시 끝낸다.", who=who)
            return "\n".join([head, *(f"- {problem}" for problem in found)]), True
    if role and not problems:
        return auto_reject(project, role, fields, worktree), False
    return None, False


def _judge_report(call: TeamCall) -> int:
    event, name = call.event, call.event.get("hook_event_name")
    project = load_project(call.root)
    if not is_member(project, event):
        return let_through(call.agent, name)
    if name == "SubagentStart":
        mark_working(project, event, restart=True)
        return let_through(call.agent, name)
    if get_adapter(call.agent).json_only_protocol:
        return _judge_message(project, call) if name == "PreToolUse" else _judge_stop(project, call)
    reason, _ = _send_back_reason(project, event, last_message(event), bool(event.get("stop_hook_active")))
    if reason:
        return hold_back(call.agent, name, reason)
    finish_working(project, event["agent_id"])
    return let_through(call.agent, name)


def _judge_message(project: Project, call: TeamCall) -> int:
    """Check the message an Antigravity agent sends its lead: the report arrives there before the agent stops."""
    tool = call.payload.get("toolCall")
    args = tool.get("args") if isinstance(tool, dict) and tool.get("name") == "send_message" else None
    if not isinstance(args, dict) or args.get("Recipient") != call.payload.get("rootConversationId"):
        return let_through(call.agent)
    agent_id = call.event["agent_id"]
    mark_working(project, call.event)
    reason, for_form = _send_back_reason(project, call.event, str(args.get("Message") or ""), has_note(project, agent_id, SENT_BACK))
    if reason:
        if for_form:
            add_note(project, agent_id, SENT_BACK)
        return hold_back(call.agent, "PreToolUse", reason)
    add_note(project, agent_id, REPORTED)
    return let_through(call.agent)


def _judge_stop(project: Project, call: TeamCall) -> int:
    """Let an Antigravity agent stop once its report is with the lead; ask for the report once when it is not."""
    agent_id = call.event["agent_id"]
    if not has_note(project, agent_id, REPORTED):
        if call.payload.get("fullyIdle") is False:
            return let_through(call.agent)  # its own background work goes on, so it wakes up again and reports then
        if not call.event.get("stop_hook_active"):
            return hold_back(call.agent, "Stop", t("team-report: 리드가 아직 보고를 받지 못했다. 역할 정의의 형식으로 `send_message`로 리드에게 보낸 뒤 끝낸다."))
    finish_working(project, agent_id)
    return let_through(call.agent)


def team_report_main(argv: list[str] | None = None) -> int:
    """Run the team-report hook on the JSON from stdin; send the agent back in its own form when its report has problems.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    @doc: knowledge/semantic/design/Team.md#163-자동-반려
    @doc: knowledge/semantic/design/Team.md#183-구현-m28-t7
    """
    return run_team_hook(argv, _judge_report)
