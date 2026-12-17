"""Run every check at once, directly or as the Stop and pre-commit hooks.

@doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
"""

import argparse
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from projinit.check_tasks import BASE_ENV, ROADMAP_DOC, RUN_LOG_DOC, parse_roadmap, parse_run_log, run_tasks
from projinit.config import AGENTS, ConfigError, Project, load_project, report_config_error
from projinit.report import running_agents

# @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
CHECKS = (
    ("check_docs", "projinit.check_docs"),
    ("check_pointers", "projinit.check_pointers"),
    ("check_tasks", "projinit.check_tasks"),
    ("check_hooks", "projinit.check_hooks"),
    ("check_commits", "projinit.check_commits"),
    ("check_template", "projinit.check_template"),
    ("check_materials", "projinit.check_materials"),
)

_SUMMARY_LINES = 40

# @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
FIX_HINTS = {
    "check_docs": "깨진 링크는 대상 경로나 앵커를 고치고, 고아 문서는 인덱스(knowledge/index.md)나 상위 문서에서 링크한다.",
    "check_pointers": "줄마다 적힌 대로 문서 링크나 @doc 포인터를 고친다. 문서가 기준이다(포인터 규약 9절).",
    "check_tasks": "기록은 projinit task, issue, event, fact, run 명령으로 쓰면 형식이 맞는다. 커밋된 기록 줄은 고치거나 지우지 않는다.",
    "check_hooks": "projinit init --refresh-common으로 hook을 다시 만들고, 클론한 저장소면 git config core.hooksPath .githooks를 실행한다.",
    "check_commits": "커밋 제목은 '<작업 ID>[(진행 중)]: 요약'이다(커밋 규칙 3절). push한 커밋은 고치지 말고 사용자에게 알린다.",
    "check_template": "공통 파일은 손으로 고치지 않는다. projinit init --refresh-common으로 다시 만든다.",
    "check_materials": "legacy/는 고치지 않고 private/는 커밋하지 않는다(자료 폴더 규칙).",
}
_COMMAND_HINT = "출력을 보고 코드나 테스트를 고친다."
_DELEGATE = "사람이 커밋하다 막혔으면 Claude에게 \"검사 실패를 고쳐 줘\"라고 맡길 수 있다."
_POST_EDIT_CHECKS = ("check_docs", "check_tasks")
_PATCH_PATH_RE = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.MULTILINE)


@dataclass(frozen=True)
class CheckResult:
    """The outcome of one check.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """

    name: str
    returncode: int
    output: str


@dataclass(frozen=True)
class HookResponse:
    """What a hook prints and the exit code it returns.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """

    exit_code: int
    stdout: str = ""
    stderr: str = ""


def run_all(project: Project) -> list[CheckResult]:
    """Run every checker, then the project's own commands, continuing past failures.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """
    root = project.root
    results = []
    for name, module in CHECKS:
        command = [sys.executable, "-m", module, "--root", str(root)]
        completed = subprocess.run(command, cwd=root, capture_output=True, text=True)
        results.append(CheckResult(name, completed.returncode, completed.stdout + completed.stderr))
    for command in project.config.check_commands:
        completed = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True)
        results.append(CheckResult(command, completed.returncode, completed.stdout + completed.stderr))
    return results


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
    """
    with staged_snapshot(project.root) as snapshot:
        if snapshot is None:
            return None
        results = []
        for name, module in CHECKS:
            command = [sys.executable, "-m", module, "--root", str(snapshot)]
            completed = subprocess.run(command, cwd=snapshot, capture_output=True, text=True, env=_clean_env())
            output = (completed.stdout + completed.stderr).replace(str(snapshot), str(project.root))
            results.append(CheckResult(name, completed.returncode, output))
        return results


def summarize(results: list[CheckResult]) -> str:
    """Describe the failed checks with the tail of their output.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """
    sections = []
    for result in results:
        if result.returncode == 0:
            continue
        tail = "\n".join(result.output.rstrip().splitlines()[-_SUMMARY_LINES:])
        hint = FIX_HINTS.get(result.name, _COMMAND_HINT)
        sections.append(f"[{result.name}] 실패 (종료 코드 {result.returncode})\n{tail}\n고치는 법: {hint}")
    if sections:
        sections.append(_DELEGATE)
    return "\n\n".join(sections)


def edited_paths(payload: object) -> list[str]:
    """Return the files an edit tool touched: Claude Code's file_path, or the paths named in a Codex apply_patch.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘
    """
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
    return [match.group(1).strip() for match in _PATCH_PATH_RE.finditer(patch)]


def post_edit_response(project: Project, payload: object, agent: str = "claude") -> HookResponse:
    """Run the quick checks after the agent edits a document and report failures back to it.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """
    quiet = HookResponse(0, stdout="{}" if agent == "codex" else "")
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
            completed = subprocess.run([sys.executable, "-m", module, "--root", str(project.root)], cwd=project.root, capture_output=True, text=True)
            results.append(CheckResult(name, completed.returncode, completed.stdout + completed.stderr))
    if all(result.returncode == 0 for result in results):
        return quiet
    return HookResponse(2, stderr=f"편집 뒤 빠른 검사가 실패했다. 편집 중이면 계속해도 된다.\n\n{summarize(results)}")


def autonomous_run_reminder(project: Project) -> str | None:
    """Say what the agent must still do in its autonomous run, or None when it may stop.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """
    log = project.doc_path(RUN_LOG_DOC)
    roadmap = project.doc_path(ROADMAP_DOC)
    if not log.is_file() or not roadmap.is_file():
        return None
    run, _ = parse_run_log(log)
    if run is None or run.fields.get("상태") != "진행":
        return None
    tasks = run_tasks(run, parse_roadmap(roadmap)[0])
    if tasks is None:
        return None
    span = run.fields["범위"]
    left = [task.id for task in tasks if task.status != "x"]
    if left:
        return (
            f"자율 실행 범위({span}) 안에 끝나지 않은 태스크가 남았습니다: {', '.join(left)}. "
            "사용자에게 묻지 말고 다음 태스크를 이어 가세요. 정말 멈춰야 하면 자율 실행 기록의 상태를 "
            "'멈춤'으로 바꾸고 멈춘 이유를 적은 뒤 사용자에게 보고하세요."
        )
    batch = " 모아 둔 검토 대기 항목을 작업 관리 규칙의 4.13 모아서 검토대로 하나씩 물으세요." if project.config.questions == "batch" else ""
    return (
        f"자율 실행 범위({span})의 태스크를 모두 마쳤습니다. 지금 실행을 지난 실행의 한 줄로 옮기고, "
        f"PR 규칙대로 PR을 연 뒤 사용자에게 보고하세요.{batch}"
    )


def stop_hook_response(
    results: list[CheckResult], stop_hook_active: bool, agent: str = "claude", reminder: str | None = None
) -> HookResponse:
    """Block the first attempt to stop on failure or with an autonomous run left; let a repeated attempt through.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    """
    failed = [result.name for result in results if result.returncode != 0]
    if not failed:
        if reminder and not stop_hook_active:
            return HookResponse(2, stderr=reminder)
        # Codex reads stdout as JSON when a Stop hook exits with 0.
        return HookResponse(0, stdout="{}" if agent == "codex" else "")
    if stop_hook_active:
        message = f"검사 실패가 남은 채 턴이 끝났습니다: {', '.join(failed)}"
        return HookResponse(0, stdout=json.dumps({"systemMessage": message}, ensure_ascii=False))
    guide = (
        "검증 검사가 실패했습니다. 실패를 고치거나, 진행 중인 작업이라 일부러 남기는 실패면 "
        "그 이유를 사용자에게 보고하세요."
    )
    return HookResponse(2, stderr=f"{guide}\n\n{summarize(results)}")


def _read_stop_hook_active() -> bool:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        return False
    return isinstance(payload, dict) and bool(payload.get("stop_hook_active"))


def main(argv: list[str] | None = None) -> int:
    """Run every check, then report as a plain command or answer as a hook.

    @doc: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행
    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--hook", choices=("stop", "pre-commit", "post-edit"))
    parser.add_argument("--agent", choices=AGENTS, default="claude")
    parser.add_argument("--staged", action="store_true", help="스테이징한 내용의 스냅숏을 검사한다(프로젝트 명령 제외)")
    parser.add_argument("--base", help="고정된 기록의 기준 ref(CI의 PR에서는 대상 브랜치)")
    args = parser.parse_args(argv)
    if args.base:
        # The checkers run as child processes and read the frozen base from their environment.
        os.environ[BASE_ENV] = args.base
    root = args.root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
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
        if args.agent == "claude" and project.config.team.enabled and running_agents(project):
            # Workers and the evaluator are editing the tree; the lead checks once they report.
            return 0
        stop_hook_active = _read_stop_hook_active()
        response = stop_hook_response(
            run_all(project), stop_hook_active, args.agent, autonomous_run_reminder(project)
        )
        if response.stdout:
            print(response.stdout)
        if response.stderr:
            print(response.stderr, file=sys.stderr)
        return response.exit_code
    staged = args.staged or (
        args.hook == "pre-commit" and project.config.team.enabled and bool(running_agents(project))
    )
    results = None
    if staged:
        results = run_staged(project)
        if results is None:
            print("스테이징한 내용의 스냅숏을 만들 수 없어 작업 트리를 검사한다")
        else:
            print("스테이징한 내용을 검사한다 (프로젝트 명령 제외)")
    if results is None:
        results = run_all(project)
    for result in results:
        print(f"{result.name}: {'통과' if result.returncode == 0 else '실패'}")
    if any(result.returncode != 0 for result in results):
        print(f"\n{summarize(results)}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
