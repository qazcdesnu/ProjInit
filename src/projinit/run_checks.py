"""Run every check at once, directly or as the Stop and pre-commit hooks.

@doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
@doc: knowledge/semantic/design/LongRun.md#8-반복-상한-m17-t3
@doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
"""

import argparse
import contextlib
import importlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterator, Mapping
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import dataclass, replace
from pathlib import Path

from projinit import lang
from projinit.agents import get_adapter
from projinit.check_rules import SOURCE_ENV
from projinit.check_tasks import BASE_ENV, ROADMAP_DOC, RUN_LOG_DOC, parse_roadmap, parse_run_log, run_tasks
from projinit.config import AGENTS, ConfigError, Project, load_project, report_config_error
from projinit.help import run_command
from projinit.lang import MessageTable, t, words
from projinit.local_state import read_state, state_file, write_state
from projinit.reuse import content_key, content_state, forget, passed, remember
from projinit.signals import check_fail_entries, report_signals, upgrade_fix_entries
from projinit.system import shell_arguments
from projinit.team_events import is_antigravity_subagent, patch_paths
from projinit.team_state import running_agents

# @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
# @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
CHECKS = (
    ("check_docs", "projinit.check_docs"),
    ("check_pointers", "projinit.check_pointers"),
    ("check_tasks", "projinit.check_tasks"),
    ("check_hooks", "projinit.check_hooks"),
    ("check_commits", "projinit.check_commits"),
    ("check_template", "projinit.check_template"),
    ("check_materials", "projinit.check_materials"),
    ("check_rules", "projinit.check_rules"),
)

_SUMMARY_LINES = 40
_STOP_SESSIONS = 20
_STOP_FILE = "stop.json"

# @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
# @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
FIX_HINTS: Mapping[str, str] = MessageTable(lambda: _fix_hints())
_POST_EDIT_CHECKS = ("check_docs", "check_tasks")


@dataclass(frozen=True)
class CheckResult:
    """The outcome of one check, how long it took, and whether an earlier pass stands in for a run.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    @doc: knowledge/semantic/design/Checkers.md#92-검사마다-걸린-시간-m27-t3
    """

    name: str
    returncode: int
    output: str
    seconds: float = 0.0
    reused: bool = False


@dataclass(frozen=True)
class HookResponse:
    """What a hook prints and the exit code it returns.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """

    exit_code: int
    stdout: str = ""
    stderr: str = ""


@contextmanager
def _with_env(env: Mapping[str, str]) -> Iterator[None]:
    if env is os.environ:
        yield
        return
    saved = os.environ.copy()
    os.environ.clear()
    os.environ.update(env)
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(saved)


def _run_checker(name: str, module: str, root: Path, env: Mapping[str, str]) -> CheckResult:
    output = io.StringIO()
    started = time.perf_counter()
    before_lang = lang._current
    try:
        with _with_env(env), redirect_stdout(output), redirect_stderr(output):
            try:
                code = importlib.import_module(module).main(["--root", str(root)])
            except SystemExit as exit_:
                code = exit_.code if isinstance(exit_.code, int) else 1
    finally:
        lang.use(before_lang)
    return CheckResult(name, code, output.getvalue(), time.perf_counter() - started)


def _run_command(command: str, root: Path) -> CheckResult:
    started = time.perf_counter()
    # A commit hook's git variables point at this repository; tests that build their own repositories must not inherit them.
    completed = subprocess.run(
        **shell_arguments(command, _clean_env()), cwd=root, capture_output=True, encoding="utf-8", errors="replace"
    )
    return CheckResult(command, completed.returncode, completed.stdout + completed.stderr, time.perf_counter() - started)


def _run_commands(project: Project, reuse: bool) -> list[CheckResult]:
    """Run the project's commands and write down which passed; with reuse, skip those that passed on this content."""
    root = project.root
    keep = project.config.reuse_passed
    results = []
    state, measured = None, False
    for command in project.config.check_commands:
        if keep and not measured:
            state, measured = content_state(root), True
        key = content_key(root, command, state)
        if reuse and passed(root, command, key):
            results.append(CheckResult(command, 0, "", reused=True))
            continue
        result = _run_command(command, root)
        results.append(result)
        measured = False
        if result.returncode != 0:
            forget(root, command)
        elif key is not None:
            # A file changed during the run leaves it unknown which content passed.
            state, measured = content_state(root), True
            if content_key(root, command, state) == key:
                remember(root, command, key, result.seconds)
    return results


def run_all(project: Project, commands: bool = True, reuse: bool = False) -> list[CheckResult]:
    """Run every checker, then the project's own commands unless left out, continuing past failures.

    With reuse, a command that already passed on the same content is not run again.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
    """
    results = [_run_checker(name, module, project.root, os.environ) for name, module in CHECKS]
    return results + (_run_commands(project, reuse) if commands else [])


_GIT_ENV = ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")


def _clean_env() -> dict[str, str]:
    return {key: value for key, value in os.environ.items() if key not in _GIT_ENV}


@contextmanager
def staged_snapshot(root: Path) -> Iterator[Path | None]:
    """Open a temporary git worktree that holds the staged content, or yield None.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """
    # The hook's own index (GIT_INDEX_FILE) is what will be committed, so write-tree reads it.
    tree = subprocess.run(["git", "-C", str(root), "write-tree"], capture_output=True, encoding="utf-8")
    head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--verify", "-q", "HEAD"], capture_output=True, env=_clean_env()
    )
    if tree.returncode != 0 or head.returncode != 0:
        yield None
        return
    env = _clean_env()
    folder = Path(tempfile.mkdtemp(prefix="projinit-staged-"))
    snapshot = folder / "snapshot"
    added = subprocess.run(
        ["git", "-C", str(root), "worktree", "add", "--detach", "-q", str(snapshot), "HEAD"],
        capture_output=True,
        env=env,
    )
    try:
        if added.returncode != 0:
            yield None
            return
        loaded = subprocess.run(
            ["git", "-C", str(snapshot), "read-tree", "--reset", "-u", tree.stdout.strip()], capture_output=True, env=env
        )
        yield snapshot if loaded.returncode == 0 else None
    finally:
        if added.returncode == 0:
            subprocess.run(
                ["git", "-C", str(root), "worktree", "remove", "--force", str(snapshot)], capture_output=True, env=env
            )
        shutil.rmtree(folder, ignore_errors=True)
        subprocess.run(["git", "-C", str(root), "worktree", "prune"], capture_output=True, env=env)


def run_staged(project: Project) -> list[CheckResult] | None:
    """Run the checkers on the staged content, without the project's commands.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    """
    with staged_snapshot(project.root) as snapshot:
        if snapshot is None:
            return None
        results = []
        for name, module in CHECKS:
            result = _run_checker(name, module, snapshot, {**_clean_env(), SOURCE_ENV: str(project.root)})
            output = result.output.replace(str(snapshot), str(project.root)).replace(snapshot.as_posix(), project.root.as_posix())
            results.append(replace(result, output=output))
        return results



def _fix_hints() -> dict[str, str]:
    return {
        "check_docs": t("깨진 링크는 대상 경로나 앵커를 고치고, 고아 문서는 인덱스(knowledge/index.md)나 상위 문서에서 링크한다."),
        "check_pointers": t("줄마다 적힌 대로 문서 링크나 @doc 포인터를 고친다. 문서가 기준이다(포인터 규약 9절)."),
        "check_tasks": t("기록은 projinit task, issue, event, fact, run 명령으로 쓰면 형식이 맞는다. 커밋된 기록 줄은 고치거나 지우지 않는다."),
        "check_hooks": t("projinit init --refresh-common으로 hook을 다시 만들고, 클론한 저장소면 git config core.hooksPath .githooks를 실행한다."),
        "check_commits": t("커밋 제목은 '<작업 ID>[{in_progress}]: 요약'이다(커밋 규칙 3절). push한 커밋은 고치지 말고 사용자에게 알린다.", in_progress=words().in_progress_mark),
        "check_template": t("공통 파일은 손으로 고치지 않는다. projinit init --refresh-common으로 다시 만든다."),
        "check_materials": t("legacy/는 고치지 않고 private/는 커밋하지 않는다(자료 폴더 규칙)."),
        "check_rules": t("규칙 문서는 작게 고치고 검사 설정과 따로 커밋한다. 규칙을 지우거나 보호된 절을 바꾸려면 사용자가 결정한 규칙 후보를 커밋 메시지에 '{rule_candidate}: R<n>'으로 적는다.", rule_candidate=words().rule_candidate),
    }


def summarize(results: list[CheckResult], command: str = "projinit") -> str:
    """Describe the failed checks with the tail of their output, then where the help on the checkers is.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/Guide.md#6-막혔을-때의-안내
    """
    sections = []
    for result in results:
        if result.returncode == 0:
            continue
        tail = "\n".join(result.output.rstrip().splitlines()[-_SUMMARY_LINES:])
        hint = FIX_HINTS.get(result.name) or t("출력을 보고 코드나 테스트를 고친다.")
        sections.append(t("[{name}] 실패 (종료 코드 {returncode})\n{tail}\n고치는 법: {hint}", name=result.name, returncode=result.returncode, tail=tail, hint=hint))
    if sections:
        sections += [
            t("검사기마다 무엇을 보고 어떻게 고치는지는 `{command} help checks`로 본다.", command=command),
            t('사람이 커밋하다 막혔으면 에이전트에게 "검사 실패를 고쳐 줘"라고 맡길 수 있다.'),
        ]
    return "\n\n".join(sections)


def edited_paths(payload: object) -> list[str]:
    """Return the files an edit tool touched: Claude Code's file_path, the paths named in a Codex apply_patch, or Antigravity's Path.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    """
    tool_call = payload.get("toolCall") if isinstance(payload, dict) else None
    if isinstance(tool_call, dict):
        args = tool_call.get("args")
        path = args.get("Path") if isinstance(args, dict) else None
        return [path] if isinstance(path, str) else []
    tool_input = payload.get("tool_input") if isinstance(payload, dict) else None
    if not isinstance(tool_input, dict):
        return []
    file_path = tool_input.get("file_path")
    if isinstance(file_path, str):
        return [file_path]
    patch = tool_input.get("command")
    if isinstance(patch, list):
        patch = "\n".join(str(part) for part in patch)
    if not isinstance(patch, str):
        return []
    return patch_paths(patch)


def failure_entries(results: list[CheckResult]) -> list[tuple[str, str, str]]:
    """Return the check-fail signal entries of the failed ProjInit checkers, leaving the project's commands out.

    @doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
    """
    checkers = {name for name, _ in CHECKS}
    entries = []
    for result in results:
        if result.returncode != 0 and result.name in checkers:
            entries += check_fail_entries(result.name, result.output)
    return entries


def _with_notice(text: str, notice: str) -> str:
    return f"{text}\n\n{notice}" if notice else text


def antigravity_response(response: HookResponse, result: object = None) -> HookResponse:
    """Turn a hook answer in Claude Code's form into Antigravity's: always exit 0 with JSON on stdout.

    A block (exit 2) becomes a continue with the reason for Stop, or, when the tool result is given,
    the result with the problem appended for PostToolUse. Anything else becomes {}.

    @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """
    if response.exit_code != 2:
        return HookResponse(0, stdout="{}")
    if result is not None:
        shown = result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)
        return HookResponse(0, stdout=json.dumps({"overwriteResult": f"{shown}\n\n{response.stderr}"}, ensure_ascii=False))
    return HookResponse(0, stdout=json.dumps({"decision": "continue", "reason": response.stderr}, ensure_ascii=False))


def post_edit_response(project: Project, payload: object, agent: str = "claude") -> HookResponse:
    """Run the quick checks after the agent edits a document and report failures back to it.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
    @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
    """
    adapter = get_adapter(agent)
    if adapter.json_only_protocol:
        result = payload.get("result", "") if isinstance(payload, dict) else ""
        return antigravity_response(post_edit_response(project, payload), "" if result is None else result)
    quiet = HookResponse(0, stdout="{}" if adapter.json_on_ok else "")
    cwd = payload.get("cwd") if isinstance(payload, dict) and isinstance(payload.get("cwd"), str) else str(project.root)
    documents = []
    for name in edited_paths(payload):
        path = (Path(cwd) / name).resolve()
        if path.suffix == ".md" and path.is_relative_to(project.root):
            documents.append(path)
    if not documents:
        return quiet
    results = []
    for name, module in CHECKS:
        if name in _POST_EDIT_CHECKS:
            results.append(_run_checker(name, module, project.root, os.environ))
    if all(result.returncode == 0 for result in results):
        return quiet
    notice = report_signals(project, failure_entries(results))
    return HookResponse(2, stderr=_with_notice(t("편집 뒤 빠른 검사가 실패했다. 편집 중이면 계속해도 된다.\n\n{summarize}", summarize=summarize(results, run_command(project.config))), notice))


@dataclass(frozen=True)
class RunProgress:
    """The range of the autonomous run in progress and the task IDs left in it.

    @doc: knowledge/semantic/design/LongRun.md#83-구현
    """

    span: str
    left: tuple[str, ...]


def run_progress(project: Project) -> RunProgress | None:
    """Read the autonomous run in progress, or None when there is none or its range does not resolve.

    @doc: knowledge/semantic/design/LongRun.md#83-구현
    """
    log = project.doc_path(RUN_LOG_DOC)
    roadmap = project.doc_path(ROADMAP_DOC)
    if not log.is_file() or not roadmap.is_file():
        return None
    run, _ = parse_run_log(log)
    if run is None or run.fields.get(words().field_state) != words().running:
        return None
    tasks = run_tasks(run, parse_roadmap(roadmap)[0])
    if tasks is None:
        return None
    return RunProgress(run.fields[words().field_scope], tuple(task.id for task in tasks if task.status != "x"))


def autonomous_run_reminder(project: Project) -> str | None:
    """Say what the agent must still do in its autonomous run, or None when it may stop.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/LongRun.md#83-구현
    """
    progress = run_progress(project)
    if progress is None:
        return None
    if progress.left:
        return (
            t("자율 실행 범위({span}) 안에 끝나지 않은 태스크가 남았습니다: {left}. 사용자에게 묻지 말고 다음 태스크를 이어 가세요. 정말 멈춰야 하면 자율 실행 기록의 상태를 '{stopped}'으로 바꾸고 멈춘 이유를 적은 뒤 사용자에게 보고하세요.", span=progress.span, left=", ".join(progress.left), stopped=words().stopped)
        )
    batch = t(" 모아 둔 검토 대기 항목을 작업 관리 규칙의 4.13 모아서 검토대로 하나씩 물으세요.") if project.config.questions == "batch" else ""
    return (
        t("자율 실행 범위({span})의 태스크를 모두 마쳤습니다. 지금 실행을 지난 실행의 한 줄로 옮기고, PR 규칙대로 PR을 연 뒤 사용자에게 보고하세요.{batch}", span=progress.span, batch=batch)
    )


def _git_line(root: Path, *args: str) -> str:
    try:
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, encoding="utf-8")
    except OSError:
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def count_stop(root: Path, session_id: str, left: tuple[str, ...], restart: bool = False) -> int | None:
    """Count one more stop without progress in a session; None when the count cannot be kept.

    @doc: knowledge/semantic/design/LongRun.md#83-구현
    """
    path = state_file(root, _STOP_FILE) if session_id else None
    if path is None:
        return None
    stops = read_state(path)
    # Popping moves the session to the end, so the oldest sessions are the ones dropped.
    entry = stops.pop(session_id, None)
    state = {"left": list(left), "head": _git_line(root, "rev-parse", "--verify", "-q", "HEAD")}
    count = 0
    if not restart and isinstance(entry, dict) and all(entry.get(key) == value for key, value in state.items()):
        kept = entry.get("count")
        count = kept if type(kept) is int and kept > 0 else 0
    stops[session_id] = {**state, "count": count + 1}
    return count + 1 if write_state(path, dict(list(stops.items())[-_STOP_SESSIONS:])) else None


def clear_stop(root: Path, session_id: str) -> None:
    """Forget the stop count of a session.

    @doc: knowledge/semantic/design/LongRun.md#83-구현
    """
    path = state_file(root, _STOP_FILE) if session_id else None
    if path is None:
        return
    stops = read_state(path)
    if stops.pop(session_id, None) is not None:
        write_state(path, stops)


def _system_message(message: str) -> HookResponse:
    return HookResponse(0, stdout=json.dumps({"systemMessage": message}, ensure_ascii=False))


def autonomous_run_response(project: Project, session_id: str, stop_hook_active: bool) -> HookResponse | None:
    """Block a stop while the autonomous run has work left, up to the limit without progress.

    @doc: knowledge/semantic/design/LongRun.md#81-판정
    @doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
    """
    progress = run_progress(project)
    reminder = autonomous_run_reminder(project)
    if progress is None or reminder is None:
        clear_stop(project.root, session_id)
        return None
    limit = project.config.stop_limit if progress.left else 1
    # Wrapping up is asked once per turn, so a new turn starts over; unfinished tasks need progress for that.
    count = count_stop(project.root, session_id, progress.left, restart=not progress.left and not stop_hook_active)
    if count is None:
        # Without a count, blocking again could hold the session forever.
        return None if stop_hook_active else HookResponse(2, stderr=reminder)
    if count <= limit:
        if progress.left and count == limit:
            reminder += (
                t(" 진척 없이 멈추려 한 것이 {count}번째라 다음에는 막지 않습니다. 더 나아갈 수 없으면 지금 상태를 '{stopped}'으로 바꾸고 이유를 적으세요(projinit run stop --reason <이유>).", count=count, stopped=words().stopped)
            )
        return HookResponse(2, stderr=reminder)
    if not progress.left:
        return None
    message = (
        t("자율 실행({span})이 진척 없이 {limit}번 막혀 턴 종료를 허용했습니다. 남은 태스크: {left}. 자율 실행 기록의 상태를 '{stopped}'으로 바꾸고 멈춘 이유를 적으세요(projinit run stop --reason <이유>).", span=progress.span, limit=limit, left=", ".join(progress.left), stopped=words().stopped)
    )
    notice = report_signals(project, [("stop-limit", "stop-limit", message)])
    return _system_message(f"{message} {notice}" if notice else message)


def stop_hook_response(
    results: list[CheckResult], stop_hook_active: bool, agent: str = "claude", command: str = "projinit"
) -> HookResponse:
    """Block the first attempt to stop on a failed check; let a repeated attempt through.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """
    failed = [result.name for result in results if result.returncode != 0]
    if not failed:
        # Codex and JSON-only agents read stdout as JSON when a Stop hook exits with 0.
        return HookResponse(0, stdout="{}" if get_adapter(agent).json_on_ok else "")
    if stop_hook_active:
        return _system_message(t("검사 실패가 남은 채 턴이 끝났습니다: {failed}", failed=", ".join(failed)))
    guide = (
        t("검증 검사가 실패했습니다. 실패를 고치거나, 진행 중인 작업이라 일부러 남기는 실패면 그 이유를 사용자에게 보고하세요.")
    )
    return HookResponse(2, stderr=f"{guide}\n\n{summarize(results, command)}")


def _read_stop_input() -> dict:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        payload = None
    return payload if isinstance(payload, dict) else {}


def _team_at_work(project: Project, payload: dict) -> bool:
    """Return whether team agents still edit the tree, so that the lead's stop is not the time to check it."""
    if not project.config.team.enabled:
        return False
    # Antigravity runs Stop for its subagents too, where team-report answers, and tells the lead that some still run.
    return is_antigravity_subagent(payload) or payload.get("fullyIdle") is False or bool(running_agents(project))


def _stop_session(payload: dict) -> tuple[str, bool]:
    """Return the session ID and whether this is a repeated stop, from the Stop hook input of any agent."""
    # Antigravity names them conversationId and continuationActive, and also gives the conversation in the environment.
    session_id = payload.get("session_id") or payload.get("conversationId") or os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "")
    repeated = payload.get("stop_hook_active") or payload.get("continuationActive")
    return session_id if isinstance(session_id, str) else "", bool(repeated)


def main(argv: list[str] | None = None) -> int:
    """Run every check, then report as a plain command or answer as a hook.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/Checkers.md#92-검사마다-걸린-시간-m27-t3
    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @doc: knowledge/semantic/design/Learning.md#102-신호를-적는-곳
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--hook", choices=("stop", "pre-commit", "post-edit"))
    parser.add_argument("--agent", choices=AGENTS, default="claude")
    parser.add_argument("--staged", action="store_true", help=t("스테이징한 내용의 스냅숏을 검사한다(프로젝트 명령 제외)"))
    parser.add_argument("--base", help=t("고정된 기록의 기준 ref(CI의 PR에서는 대상 브랜치)"))
    args = parser.parse_args(argv)
    if args.base:
        # The checkers run as child processes and read the frozen base from their environment.
        os.environ[BASE_ENV] = args.base
    root = args.root.resolve()
    adapter = get_adapter(args.agent)
    json_only_hook = adapter.json_only_protocol and args.hook in ("stop", "post-edit")
    try:
        project = load_project(root)
    except ConfigError as error:
        if not json_only_hook:
            return report_config_error(error)
        # JSON-only hook protocols ignore a hook that exits non-zero or prints no JSON; the error goes to stderr instead.
        with contextlib.redirect_stdout(sys.stderr):
            report_config_error(error)
        print("{}")
        return 0
    if args.hook == "post-edit":
        try:
            payload = json.loads(sys.stdin.read() or "{}")
        except json.JSONDecodeError:
            payload = {}
        response = post_edit_response(project, payload, args.agent)
        if response.stdout:
            print(response.stdout)
        if response.stderr:
            print(response.stderr, file=sys.stderr)
        return response.exit_code
    if args.hook == "stop":
        payload = _read_stop_input()
        if adapter.supports_team and _team_at_work(project, payload):
            # Workers and the evaluator are editing the tree; the lead checks once they report.
            if adapter.json_on_ok:
                print("{}")
            return 0
        session_id, stop_hook_active = _stop_session(payload)
        results = run_all(project, reuse=project.config.reuse_passed)
        response = stop_hook_response(results, stop_hook_active, args.agent, run_command(project.config))
        if all(result.returncode == 0 for result in results):
            response = autonomous_run_response(project, session_id, stop_hook_active) or response
        elif response.exit_code == 2:
            notice = report_signals(project, failure_entries(results))
            response = HookResponse(response.exit_code, response.stdout, _with_notice(response.stderr, notice))
        if adapter.json_only_protocol:
            response = antigravity_response(response)
        if response.stdout:
            print(response.stdout)
        if response.stderr:
            print(response.stderr, file=sys.stderr)
        return response.exit_code
    # A commit hook checks only what will be committed (E333); the project's commands run at Stop and in CI.
    staged = args.staged or args.hook == "pre-commit"
    started = time.perf_counter()
    results = None
    if staged:
        results = run_staged(project)
        if results is None:
            print(t("스테이징한 내용의 스냅숏을 만들 수 없어 작업 트리를 검사한다"))
        else:
            print(t("스테이징한 내용을 검사한다 (프로젝트 명령 제외)"))
    if results is None:
        results = run_all(project, commands=args.hook != "pre-commit")
    elapsed = time.perf_counter() - started
    for result in results:
        state = t("통과") if result.returncode == 0 else t("실패")
        print(t("{name}: {state} ({seconds}초)", name=result.name, state=state, seconds=f"{result.seconds:.1f}"))
    failed = any(result.returncode != 0 for result in results)
    if args.hook == "pre-commit":
        notice = report_signals(project, upgrade_fix_entries(project.root) + (failure_entries(results) if failed else []))
        if notice:
            print(f"\n{notice}")
    if failed:
        print(f"\n{summarize(results, run_command(project.config))}\n")
    print(t("전체 시간: {seconds}초", seconds=f"{elapsed:.1f}"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
