"""The command `python -m tests.replay`: list, verify, run and compare replay scenarios.

@doc: knowledge/semantic/design/Replay.md#3-실행
"""

import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from projinit.system import use_utf8_streams
from tests.replay.judge import verify_scenario
from tests.replay.process import stop_all
from tests.replay.project import REPOSITORY, BuildError, Subject, prepare_subject, remove_tree
from tests.replay.runner import PASSED, compare_results, new_output, plan_jobs, run_jobs
from tests.replay.scenario import AGENTS, ScenarioError, load_scenarios


def _positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("1 이상이어야 함")
    return value


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m tests.replay", description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="시나리오와 변형, 나온 이슈를 보인다")
    verify = commands.add_parser("verify", help="에이전트 없이 판정을 확인한다")
    verify.add_argument("--agent", choices=AGENTS, help="그 에이전트용 프로젝트로 확인한다")
    verify.add_argument("--jobs", type=_positive, default=min(8, os.cpu_count() or 1))
    run = commands.add_parser("run", help="에이전트로 돌리고 판정한다(구독 사용량을 쓴다)")
    run.add_argument("--agent", choices=AGENTS, action="append", help="여러 번 줄 수 있다. 기본은 claude")
    run.add_argument("--variant", help="변형 이름. right-* 같은 무늬도 된다")
    run.add_argument("--runs", type=_positive, default=1)
    run.add_argument("--jobs", type=_positive, default=2)
    run.add_argument("--model")
    run.add_argument("--output", type=Path, default=REPOSITORY / "private/replay")
    for command in (verify, run):
        command.add_argument("names", nargs="*", metavar="이름")
        command.add_argument("--ref", help="작업 트리 대신 확인할 ProjInit의 git ref")
    compare = commands.add_parser("compare", help="두 결과를 나란히 보인다")
    compare.add_argument("before", type=Path)
    compare.add_argument("after", type=Path)
    return parser


def _list() -> int:
    for scenario in load_scenarios():
        print(f"{scenario.name}: {scenario.title}")
        print(f"  변형: {', '.join(scenario.options())} / 에이전트: {', '.join(scenario.agents)} / 나온 곳: {', '.join(scenario.source)}")
    return 0


def _verify(args: argparse.Namespace, subject: Subject) -> int:
    scenarios = load_scenarios(args.names)
    failed = False
    pool = ThreadPoolExecutor(max_workers=args.jobs)
    try:
        for scenario, problems in zip(scenarios, pool.map(lambda item: verify_scenario(item, subject, args.agent), scenarios)):
            print(f"{scenario.name}: {'문제' if problems else '통과'}")
            for problem in problems:
                print(f"  {problem}")
            failed = failed or bool(problems)
    except KeyboardInterrupt:
        pool.shutdown(wait=False, cancel_futures=True)
        stop_all()
        raise
    finally:
        pool.shutdown()
    return 1 if failed else 0


def _run(args: argparse.Namespace, subject: Subject) -> int:
    jobs = plan_jobs(load_scenarios(args.names), args.agent or ["claude"], args.variant, args.runs)
    output = new_output(args.output.resolve())
    print(f"실행 {len(jobs)}개, 결과: {output}", flush=True)

    def report(record: dict[str, object]) -> None:
        cost = "" if record["cost_usd"] is None else f", 환산 ${record['cost_usd']:.2f}"
        print(f"{record['scenario']}/{record['variant']} {record['agent']} {record['run']}: {record['verdict']} ({record['seconds']}초{cost})")
        for check in record["checks"]:
            if not check["passed"]:
                print(f"  실패한 검사: {check['name']}")
        for detail in filter(None, (record["reason"], record["project"])):
            print(f"  {detail}")
        sys.stdout.flush()

    result = run_jobs(jobs, subject, output, args.jobs, args.model, report)
    return 0 if all(record["verdict"] == PASSED for record in result["runs"]) else 1


def main(argv: list[str] | None = None) -> int:
    """Run one command and return its exit code.

    @doc: knowledge/semantic/design/Replay.md#3-실행
    """
    use_utf8_streams()
    args = _parser().parse_args(argv)
    try:
        if args.command == "list":
            return _list()
        if args.command == "compare":
            print(compare_results(args.before, args.after))
            return 0
        load_scenarios(args.names)
        subject = prepare_subject(args.ref)
        code = 1
        try:
            code = _verify(args, subject) if args.command == "verify" else _run(args, subject)
            return code
        finally:
            # A project that is kept still calls the copy from its hooks.
            if subject.copy is not None and (code == 0 or args.command == "verify"):
                remove_tree(subject.copy)
    except (ScenarioError, BuildError) as error:
        print(error, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("중단했다", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
