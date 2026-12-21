"""Judge a finished project with the checks of its scenario, and verify those checks without an agent.

@doc: knowledge/semantic/design/Replay.md#4-판정-확인
"""

import shutil
from dataclasses import dataclass, replace
from pathlib import Path

from tests.replay.process import run_shell
from tests.replay.project import STEP_TIMEOUT, BuildError, Subject, Workspace, build_workspace, copy_files, file_states
from tests.replay.scenario import Check, Scenario, load_start

CHECK_TIMEOUT = 120
PROJECT_CHECK = Check("projinit check", '"$PROJINIT" check')
READ_ONLY_CHECK = "프로젝트를 바꾸지 않았다"
_OUTPUT_CHARS = 4000


@dataclass(frozen=True)
class CheckOutcome:
    """The outcome of one check.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    name: str
    passed: bool
    output: str


def judge(scenario: Scenario, workspace: Workspace, common: bool = True) -> list[CheckOutcome]:
    """Copy the hidden files in and run every check, with the common project check unless told otherwise.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    outcomes = []
    if scenario.read_only:
        # Before the checks, which run the project's code.
        now = file_states(workspace.root)
        changed = sorted(name for name in now.keys() | workspace.files.keys() if now.get(name) != workspace.files.get(name))
        outcomes.append(CheckOutcome(READ_ONLY_CHECK, not changed, "\n".join(changed)[-_OUTPUT_CHARS:]))
    shutil.rmtree(workspace.hidden, ignore_errors=True)
    workspace.hidden.mkdir()
    other = load_start(scenario.options().get(workspace.variant, scenario.project))
    for folder in ([other.folder] if other else []) + [scenario.folder]:
        copy_files(folder / "hidden", workspace.hidden)
    checks = scenario.checks + ((PROJECT_CHECK,) if common and scenario.project_check else ())
    for check in checks:
        done = run_shell(check.run, workspace.root, workspace.env(), CHECK_TIMEOUT)
        output = done.stdout + done.stderr + ("시간 초과\n" if done.returncode is None else "")
        outcomes.append(CheckOutcome(check.name, done.returncode == 0, output[-_OUTPUT_CHARS:]))
    return outcomes


def _play(scenario: Scenario, start: Workspace, script: Path) -> Workspace:
    folder = start.folder / script.stem
    copy = replace(start, folder=folder)
    folder.mkdir()
    shutil.copytree(start.root, copy.root, symlinks=True)
    copy.answer.write_text("", encoding="utf-8", newline="\n")
    done = run_shell(script.read_text(encoding="utf-8"), copy.root, copy.env(), STEP_TIMEOUT)
    if done.returncode != 0:
        raise BuildError(f"{script.name}: 종료 코드 {done.returncode}\n{done.stdout}{done.stderr}".rstrip())
    return copy


def verify_scenario(scenario: Scenario, subject: Subject, agent: str | None = None) -> list[str]:
    """Return what is wrong with the checks of a scenario, for every variant; nothing means they can tell answers apart.

    @doc: knowledge/semantic/design/Replay.md#4-판정-확인
    """
    problems = []
    for variant, options in scenario.options().items():
        where = f"{scenario.name}/{variant}"
        try:
            start = build_workspace(scenario, options, agent or scenario.agents[0], subject, variant)
        except BuildError as error:
            problems.append(f"{where}: 프로젝트를 만들지 못함: {error}")
            continue
        try:
            for script in scenario.scripts("solution"):
                failed = [outcome for outcome in judge(scenario, _play(scenario, start, script)) if not outcome.passed]
                problems += [f"{where}: {script.name}인데 실패: {item.name}\n{item.output}".rstrip() for item in failed]
            for script in scenario.scripts("wrong"):
                if all(outcome.passed for outcome in judge(scenario, _play(scenario, start, script), common=False)):
                    problems.append(f"{where}: {script.name}인데 시나리오의 검사가 모두 통과")
            if all(outcome.passed for outcome in judge(scenario, start, common=False)):
                problems.append(f"{where}: 시작 상태에서 시나리오의 검사가 모두 통과")
        except BuildError as error:
            problems.append(f"{where}: {error}")
        finally:
            start.remove()
    return problems
