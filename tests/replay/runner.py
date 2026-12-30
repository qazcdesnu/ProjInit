"""Run scenarios with agents, write what happened, and compare two results.

@doc: knowledge/semantic/design/Replay.md#3-실행
@doc: knowledge/semantic/design/Replay.md#5-회귀-판단
"""

import json
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import datetime
from fnmatch import fnmatchcase
from pathlib import Path
from statistics import median

from tests.replay.agents import DONE, NOT_RUN, AgentRun, Request, agent_version, run_agent
from tests.replay.judge import CheckOutcome, judge
from tests.replay.process import stop_all
from tests.replay.project import BuildError, Subject, build_workspace
from tests.replay.scenario import ProjectOptions, Scenario, ScenarioError

PASSED = "통과"
FAILED = "실패"
NEEDS_LOOK = "확인 필요"
INCOMPARABLE = "견줄 수 없음"
RESULT_FILE = "result.json"


@dataclass(frozen=True)
class Job:
    """One run of one variant of a scenario by one agent.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """

    scenario: Scenario
    variant: str
    options: ProjectOptions
    agent: str
    number: int

    @property
    def label(self) -> str:
        return f"{self.scenario.name}-{self.variant}-{self.agent}-{self.number}"


def plan_jobs(scenarios: list[Scenario], agents: list[str], variant: str | None, runs: int) -> list[Job]:
    """Return the runs of the scenarios whose variant matches, leaving out agents a scenario does not take and teams on any agent but Claude Code.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    jobs = [
        Job(scenario, name, options, agent, number)
        for number in range(1, runs + 1)
        for scenario in scenarios
        for name, options in scenario.options().items()
        for agent in agents
        if (variant is None or fnmatchcase(name, variant)) and agent in scenario.agents and not (options.team and agent != "claude")
    ]
    if not jobs:
        raise ScenarioError("돌릴 조합이 없음: 시나리오의 agents와 변형 이름을 본다")
    return jobs


def _record(job: Job, run: AgentRun, outcomes: list[CheckOutcome], kept: str | None) -> dict[str, object]:
    if run.state == DONE:
        verdict = PASSED if all(outcome.passed for outcome in outcomes) else FAILED
    else:
        verdict = run.state
    return {
        "scenario": job.scenario.name,
        "variant": job.variant,
        "agent": job.agent,
        "run": job.number,
        "model": run.model,
        "verdict": verdict,
        "reason": run.reason,
        "checks": [asdict(outcome) for outcome in outcomes],
        "seconds": round(run.seconds, 1),
        "tokens": run.tokens,
        "cost_usd": run.cost,
        "notes": list(run.notes),
        "project": kept,
    }


def _run_job(job: Job, subject: Subject, model: str | None, output: Path) -> dict[str, object]:
    scenario = job.scenario
    try:
        workspace = build_workspace(scenario, job.options, job.agent, subject, job.variant)
    except BuildError as error:
        return _record(job, AgentRun(NOT_RUN, reason=f"프로젝트를 만들지 못함: {error}"), [], None)
    request = Request(
        workspace.prompt,
        workspace.root,
        subject.command,
        scenario.timeout,
        scenario.budget_of(job.variant),
        model,
        job.options.team,
        scenario.as_agent,
    )
    run = run_agent(job.agent, request)
    for kind, text in (("answer", run.answer), ("stdout", run.output), ("stderr", run.errors)):
        (output / f"{job.label}.{kind}.txt").write_text(text, encoding="utf-8", newline="\n")
    workspace.answer.write_text(run.answer, encoding="utf-8", newline="\n")
    outcomes = [] if run.state == NOT_RUN else judge(scenario, workspace)
    record = _record(job, run, outcomes, str(workspace.root))
    if record["verdict"] == PASSED:
        workspace.remove()
        record["project"] = None
    return record


def new_output(parent: Path) -> Path:
    """Make a new result folder named after the time.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for number in range(1, 100):
        folder = parent / (stamp if number == 1 else f"{stamp}-{number}")
        try:
            folder.mkdir(parents=True)
            return folder
        except FileExistsError:
            continue
    raise FileExistsError(parent / stamp)


def run_jobs(
    jobs: list[Job],
    subject: Subject,
    output: Path,
    workers: int = 2,
    model: str | None = None,
    report: Callable[[dict[str, object]], None] = lambda record: None,
) -> dict[str, object]:
    """Run the jobs, writing the result after each one, and return the whole result.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    result: dict[str, object] = {
        "started": datetime.now().astimezone().isoformat(timespec="seconds"),
        "projinit": {"commit": subject.commit, "dirty": subject.dirty},
        "agents": {agent: agent_version(agent) for agent in sorted({job.agent for job in jobs})},
        "runs": [],
    }
    records: list[dict[str, object]] = []
    pool = ThreadPoolExecutor(max_workers=workers)
    try:
        for future in as_completed([pool.submit(_run_job, job, subject, model, output) for job in jobs]):
            record = future.result()
            records.append(record)
            result["runs"] = sorted(records, key=lambda item: (item["scenario"], item["variant"], item["agent"], item["run"]))
            text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
            (output / RESULT_FILE).write_text(text, encoding="utf-8", newline="\n")
            report(record)
    except BaseException:
        # Agents that keep running would keep spending the subscription.
        pool.shutdown(wait=False, cancel_futures=True)
        stop_all()
        raise
    finally:
        pool.shutdown()
    return result


def _groups(path: Path) -> dict[tuple[str, str, str], list[dict]]:
    file = path / RESULT_FILE if path.is_dir() else path
    try:
        runs = json.loads(file.read_text(encoding="utf-8"))["runs"]
        groups: dict[tuple[str, str, str], list[dict]] = {}
        for run in runs:
            groups.setdefault((run["scenario"], run["variant"], run["agent"]), []).append(run)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ScenarioError(f"결과를 읽을 수 없음: {file}: {error}") from error
    return groups


def _spread(values: list[float | None], digits: int) -> str:
    known = [value for value in values if value is not None]
    if not known:
        return "-"
    middle, low, high = (f"{value:.{digits}f}" for value in (median(known), min(known), max(known)))
    return middle if low == high else f"{middle} ({low}~{high})"


def _side(runs: list[dict]) -> tuple[int, int, str]:
    judged = [run for run in runs if run["verdict"] != NOT_RUN]
    passed = sum(run["verdict"] == PASSED for run in judged)
    skipped = f", {NOT_RUN} {len(runs) - len(judged)}" if len(runs) > len(judged) else ""
    seconds = _spread([run["seconds"] for run in judged], 0)
    cost = _spread([run["cost_usd"] for run in judged], 2)
    return passed, len(judged), f"{passed}/{len(judged)}{skipped} | {seconds} | {cost}"


def compare_results(before: Path, after: Path) -> str:
    """Return a table of two results by scenario, marking the ones that used to pass every time and no longer do.

    @doc: knowledge/semantic/design/Replay.md#5-회귀-판단
    """
    first, second = _groups(before), _groups(after)
    lines = [
        "| 시나리오 | 에이전트 | A 통과 | A 초 | A 달러 | B 통과 | B 초 | B 달러 | 판단 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for key in sorted(first.keys() | second.keys()):
        scenario, variant, agent = key
        passed_a, count_a, text_a = _side(first.get(key, []))
        passed_b, count_b, text_b = _side(second.get(key, []))
        if not count_a or not count_b:
            verdict = INCOMPARABLE
        elif passed_a == count_a and passed_b < count_b:
            verdict = NEEDS_LOOK
        else:
            verdict = "-"
        models = sorted({run["model"] for run in first.get(key, []) + second.get(key, []) if run["verdict"] != NOT_RUN})
        if len(models) > 1:
            verdict += f" (모델이 다름: {' / '.join(models)})"
        lines.append(f"| {scenario}/{variant} | {agent} | {text_a} | {text_b} | {verdict} |")
    return "\n".join(lines)
