"""Run unit and scenario test modules in parallel using the standard library.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import argparse
import ast
import os
import re
import subprocess
import sys
import time
from collections.abc import Iterable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from projinit.system import use_utf8_streams, utf8_env

_REPO = Path(__file__).resolve().parents[1]
_TEST_DIRS = ("tests/unit", "tests/scenario")
_SPLIT_MODULES = frozenset(
    {
        "tests.unit.test_replay",
        "tests.unit.test_records",
        "tests.scenario.test_task_rules",
        "tests.unit.test_words",
        "tests.unit.test_check_rules",
    }
)
# Measured, slowest first. The shares lead so that parts dealt in turn get one each.
_HEAVY_TARGETS = (
    "tests.unit.test_replay.VerifyShare0Test",
    "tests.unit.test_replay.VerifyShare1Test",
    "tests.unit.test_replay.VerifyShare2Test",
    "tests.unit.test_replay.VerifyShare3Test",
    "tests.unit.test_replay.VerifyShare4Test",
    "tests.unit.test_replay.FirstRunTest",
    "tests.unit.test_reuse",
    "tests.unit.test_replay.RunTest",
    "tests.unit.test_records.CommandsTest",
    "tests.unit.test_words.EnglishRecordsTest",
    "tests.unit.test_records.FragmentRecordsTest",
    "tests.unit.test_check_tasks",
    "tests.unit.test_records.RecordsTest",
    "tests.scenario.test_device_rules",
    "tests.scenario.test_task_rules.TaskRulesTest",
    "tests.scenario.test_agent_rules",
    "tests.unit.test_feedback",
    "tests.unit.test_replay.AgentTest",
    "tests.scenario.test_material_rules",
    "tests.scenario.test_doc_rules",
    "tests.scenario.test_pointer_rules",
    "tests.scenario.test_trace_rules",
    "tests.unit.test_run_checks",
)
_HEAVY_PREFIXES = (
    "tests.unit.test_replay",
    "tests.unit.test_records",
    "tests.scenario.",
    "tests.unit.test_check_rules",
    "tests.unit.test_words",
)
_RAN_RE = re.compile(r"^Ran (\d+) tests? in ", re.MULTILINE)


@dataclass(frozen=True)
class ModuleResult:
    """The outcome of running one test target in a child unittest process.

    @doc: knowledge/semantic/design/Checkers.md#5-테스트
    """

    module: str
    returncode: int
    tests: int
    seconds: float
    stdout: str
    stderr: str


def _matches_prefix(target: str, prefix: str) -> bool:
    if prefix.endswith("."):
        return target.startswith(prefix)
    return target == prefix or target.startswith(f"{prefix}.")


def _priority(target: str) -> tuple[int, str]:
    if target in _HEAVY_TARGETS:
        return (_HEAVY_TARGETS.index(target), target)
    offset = len(_HEAVY_TARGETS)
    for index, prefix in enumerate(_HEAVY_PREFIXES):
        if _matches_prefix(target, prefix):
            return (offset + index, target)
    return (offset + len(_HEAVY_PREFIXES), target)


def order_modules(modules: Iterable[str]) -> list[str]:
    """Order test modules or class targets with the heaviest ones first to minimize tail latency.

    @doc: knowledge/semantic/design/Checkers.md#5-테스트
    """
    return sorted(modules, key=_priority)


def discover_modules(root: Path | None = None) -> list[str]:
    """Discover unit and scenario test modules under root and return them heaviest-first.

    @doc: knowledge/semantic/design/Checkers.md#5-테스트
    """
    base = _REPO if root is None else root.resolve()
    found: list[str] = []
    for relative in _TEST_DIRS:
        folder = base / relative
        if not folder.is_dir():
            continue
        prefix = relative.replace("/", ".")
        for path in sorted(folder.glob("test_*.py")):
            if path.is_file():
                found.append(f"{prefix}.{path.stem}")
    return order_modules(found)


def _test_classes(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
    with_tests = {
        node.name
        for node in classes
        if any(isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name.startswith("test") for item in node.body)
    }
    changed = True
    while changed:
        changed = False
        for node in classes:
            if node.name in with_tests:
                continue
            bases = {base.id for base in node.bases if isinstance(base, ast.Name)}
            if bases & with_tests:
                with_tests.add(node.name)
                changed = True
    return [node.name for node in classes if not node.name.startswith("_") and node.name in with_tests]


def expand_modules(modules: Iterable[str], root: Path | None = None) -> list[str]:
    """Expand heavy test modules into their top-level TestCase class targets and order heaviest-first.

    @doc: knowledge/semantic/design/Checkers.md#5-테스트
    """
    base = _REPO if root is None else root.resolve()
    expanded: list[str] = []
    for module in modules:
        if module in _SPLIT_MODULES:
            path = base / Path(*module.split(".")).with_suffix(".py")
            if path.is_file():
                classes = _test_classes(path)
                if classes:
                    expanded.extend(f"{module}.{name}" for name in classes)
                    continue
        expanded.append(module)
    return order_modules(expanded)


def select_part(targets: Sequence[str], part: int, count: int) -> list[str]:
    """Return one of count parts of the targets, dealt in turn so that heaviest-first targets spread evenly.

    @doc: knowledge/semantic/design/Package.md#10-운영체제
    """
    return list(targets[part::count])


def _run_one(module: str, cwd: Path) -> ModuleResult:
    started = time.perf_counter()
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", module],
        cwd=cwd,
        env=utf8_env(os.environ),
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    elapsed = time.perf_counter() - started
    match = _RAN_RE.search(completed.stderr) or _RAN_RE.search(completed.stdout)
    tests = int(match.group(1)) if match else 0
    return ModuleResult(module, completed.returncode, tests, elapsed, completed.stdout, completed.stderr)


def run_modules(modules: Sequence[str], workers: int | None = None, cwd: Path | None = None) -> list[ModuleResult]:
    """Run test targets in parallel subprocesses and return their results in input order.

    @doc: knowledge/semantic/design/Checkers.md#5-테스트
    """
    if not modules:
        return []
    target = _REPO if cwd is None else cwd.resolve()
    limit = workers if workers is not None else min(8, os.cpu_count() or 4)
    max_workers = max(1, min(len(modules), limit))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(lambda module: _run_one(module, target), modules))


def _positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("workers must be at least 1")
    return number


def _part(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"([0-9]+)/([0-9]+)", value)
    if not match or int(match.group(1)) >= int(match.group(2)):
        raise argparse.ArgumentTypeError(f"part must be <k>/<n> with k from 0 to n-1: {value!r}")
    return int(match.group(1)), int(match.group(2))


def main(argv: list[str] | None = None) -> int:
    """Discover or accept test modules, run them in parallel, print a summary, and return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#5-테스트
    """
    use_utf8_streams()
    parser = argparse.ArgumentParser(prog="python -m tests.run", description=__doc__.splitlines()[0])
    parser.add_argument("--workers", type=_positive_int, default=None, help="Maximum parallel unittest processes.")
    parser.add_argument("--part", type=_part, default=None, metavar="K/N", help="Run only part K (from 0) of N parts of the targets.")
    parser.add_argument("modules", nargs="*", help="Optional dotted test module or class names to run.")
    args = parser.parse_args(argv)
    modules = order_modules(args.modules) if args.modules else discover_modules()
    targets = expand_modules(modules)
    if args.part:
        targets = select_part(targets, *args.part)
        modules = [module for module in modules if any(_matches_prefix(target, module) for target in targets)]
    started = time.perf_counter()
    results = run_modules(targets, workers=args.workers)
    elapsed = time.perf_counter() - started
    failed = [result for result in results if result.returncode != 0]
    for result in failed:
        print(f"FAIL: {result.module} (exit {result.returncode}, {result.seconds:.2f}s)", file=sys.stderr)
        if result.stdout:
            print(result.stdout, end="" if result.stdout.endswith("\n") else "\n", file=sys.stderr)
        if result.stderr:
            print(result.stderr, end="" if result.stderr.endswith("\n") else "\n", file=sys.stderr)
    total_tests = sum(result.tests for result in results)
    print(f"Ran {total_tests} tests across {len(modules)} modules in {elapsed:.2f}s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
