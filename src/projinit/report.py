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
from projinit.events import REJECT_CRITERIA
from projinit.team import EVALUATOR, matches

_REPORT_FIELDS = ("작업", "결과", "바꾼 파일", "검사", "근거", "막힌 점")
_EVALUATION_FIELDS = ("작업", "작업자", "판정", "반려 기준", "고칠 점", "확인한 것")
_RESULTS = ("완료", "막힘")
_VERDICTS = ("수락 권고", "반려 권고")
_FIELD_RE = re.compile(r"^\s*- ([^:]+):\s*(.*)$")
_CODE_PATH_RE = re.compile(r"`([^`]+)`")
_STALE_SECONDS = 3600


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
    return [f"필드 없음: {', '.join(absent)}"] if absent else []


def check_worker_report(project: Project, role: Role, text: str) -> list[str]:
    """Return the problems of a worker report.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    fields = parse_section(text, "보고")
    if fields is None:
        return ["마지막 응답을 '## 보고' 절로 끝내야 함 (팀 규칙 4. 보고)"]
    problems = _missing(fields, _REPORT_FIELDS)
    result = fields.get("결과", "")
    if result and result not in _RESULTS:
        problems.append(f"결과는 {' 또는 '.join(_RESULTS)}여야 함: {result}")
    work = fields.get("작업", "")
    board = project.doc_path(BOARD_DOC)
    assigned = {(item.id, item.role) for item in parse_board(board)[0]} if board.is_file() else set()
    if work and (work, role.name) not in assigned:
        problems.append(f"blackboard에 {work} → {role.name}로 맡긴 일이 없음")
    changed_text = fields.get("바꾼 파일", "")
    if changed_text and changed_text != "없음":
        changed = _changed_files(project)
        for path in _CODE_PATH_RE.findall(changed_text) or [part.strip() for part in changed_text.split(",")]:
            path = report_path(project, path)
            if not matches(path, role.paths):
                problems.append(f"바꾼 파일이 범위 밖: {path}")
            elif changed is not None and path not in changed:
                problems.append(f"바꾼 파일이 git에서 바뀌지 않음: {path}")
    if result == "완료" and fields.get("검사", "") in ("", "없음"):
        problems.append("결과가 완료면 검사에 실행한 명령과 결과를 적어야 함")
    return problems


def report_path(project: Project, raw: str) -> str:
    """Return a path from a report relative to the project root.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    text = raw.strip()
    path = Path(text)
    if path.is_absolute():
        roots = (project.root, project.root.resolve())
        for candidate in (Path(os.path.normpath(path)), path.resolve()):
            for root in roots:
                if candidate.is_relative_to(root):
                    return candidate.relative_to(root).as_posix() or "."
    inner = text.replace("\\", "/").strip("/")
    return posixpath.normpath(inner) if inner else text


def _changed_files(project: Project) -> set[str] | None:
    listed = subprocess.run(
        ["git", "-C", str(project.root), "status", "--porcelain", "--untracked-files=all"],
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


def check_evaluation(project: Project, text: str) -> list[str]:
    """Return the problems of an evaluation.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    fields = parse_section(text, "평가")
    if fields is None:
        return ["마지막 응답을 '## 평가' 절로 끝내야 함 (팀 규칙 5. 평가)"]
    problems = _missing(fields, _EVALUATION_FIELDS)
    verdict = fields.get("판정", "")
    if verdict and verdict not in _VERDICTS:
        problems.append(f"판정은 {' 또는 '.join(_VERDICTS)}여야 함: {verdict}")
    worker = fields.get("작업자", "")
    if worker and worker not in {role.name for role in project.config.team.roles}:
        problems.append(f"작업자가 설정의 역할이 아님: {worker}")
    if verdict == "반려 권고":
        criteria = [part.strip() for part in fields.get("반려 기준", "").split(",") if part.strip()]
        if not criteria or any(criterion not in REJECT_CRITERIA for criterion in criteria):
            problems.append(f"반려 권고면 반려 기준을 {', '.join(REJECT_CRITERIA)} 가운데서 적어야 함")
        if fields.get("고칠 점", "") in ("", "없음"):
            problems.append("반려 권고면 고칠 점을 적어야 함")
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
        marker.write_text(agent_type + "\n", encoding="utf-8")
        return 0
    text = last_message(event)
    role = role_of(team, agent_type)
    if agent_type == EVALUATOR:
        problems = check_evaluation(project, text)
    else:
        problems = check_worker_report(project, role, text) if role else []
    if problems and not event.get("stop_hook_active"):
        who = f"{role.name}({agent_type})" if role else agent_type
        print(f"team-report: {who}의 마지막 응답을 고쳐 다시 끝낸다.", file=sys.stderr)
        for problem in problems:
            print(f"- {problem}", file=sys.stderr)
        return 2
    marker.unlink(missing_ok=True)
    return 0
