"""Tests for the parallel stdlib test runner.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from tests.run import ModuleResult, discover_modules, expand_modules, main, order_modules, run_modules, select_part
from tests.support import RepoTestCase


class RunTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_discover_modules_finds_unit_and_scenario_modules(self) -> None:
        self.write("tests/unit/test_alpha.py", "")
        self.write("tests/unit/helper.py", "")
        self.write("tests/unit/test_replay.py", "")
        self.write("tests/scenario/test_doc_rules.py", "")
        self.write("tests/other/test_ignored.py", "")
        self.assertEqual(
            discover_modules(self.root),
            ["tests.scenario.test_doc_rules", "tests.unit.test_replay", "tests.unit.test_alpha"],
        )

    def test_order_modules_schedules_heavy_modules_first(self) -> None:
        ordered = order_modules(
            [
                "tests.unit.test_alpha",
                "tests.unit.test_check_tasks",
                "tests.unit.test_words",
                "tests.scenario.test_task_rules",
                "tests.unit.test_check_rules",
                "tests.unit.test_records",
                "tests.unit.test_replay",
            ]
        )
        self.assertEqual(
            ordered,
            [
                "tests.unit.test_check_tasks",
                "tests.unit.test_replay",
                "tests.unit.test_records",
                "tests.scenario.test_task_rules",
                "tests.unit.test_check_rules",
                "tests.unit.test_words",
                "tests.unit.test_alpha",
            ],
        )

    def test_expand_modules_splits_heavy_modules_and_skips_base_classes(self) -> None:
        self.write(
            "tests/unit/test_records.py",
            (
                "import unittest\n\n"
                "class _Base(unittest.TestCase):\n"
                "    def helper(self) -> None:\n"
                "        pass\n\n"
                "class SharedTests(unittest.TestCase):\n"
                "    def test_shared(self) -> None:\n"
                "        pass\n\n"
                "class RecordsTest(_Base):\n"
                "    def test_one(self) -> None:\n"
                "        pass\n\n"
                "class ChildTest(SharedTests):\n"
                "    pass\n"
            ),
        )
        self.write("tests/unit/test_alpha.py", "class AlphaTest:\n    def test_a(self) -> None:\n        pass\n")
        expanded = expand_modules(["tests.unit.test_alpha", "tests.unit.test_records"], root=self.root)
        self.assertEqual(
            expanded,
            [
                "tests.unit.test_records.RecordsTest",
                "tests.unit.test_records.ChildTest",
                "tests.unit.test_records.SharedTests",
                "tests.unit.test_alpha",
            ],
        )

    def test_expand_modules_keeps_every_test_in_this_repository(self) -> None:
        modules = discover_modules()
        targets = expand_modules(modules)
        self.assertGreater(len(targets), len(modules))
        loader = unittest.defaultTestLoader
        unexpanded_count = sum(loader.loadTestsFromName(module).countTestCases() for module in modules)
        expanded_count = sum(loader.loadTestsFromName(target).countTestCases() for target in targets)
        self.assertEqual(expanded_count, unexpanded_count)
        self.assertGreaterEqual(expanded_count, 1000)

    def test_the_parts_hold_every_target_once(self) -> None:
        targets = expand_modules(discover_modules())
        for count in (1, 5):
            parts = [select_part(targets, part, count) for part in range(count)]
            self.assertEqual(sorted(target for part in parts for target in part), sorted(targets))
            self.assertLessEqual(max(map(len, parts)) - min(map(len, parts)), 1)

    def test_main_runs_the_given_part_only(self) -> None:
        targets = expand_modules(discover_modules())
        seen: list[str] = []
        with mock.patch("tests.run.run_modules", side_effect=lambda chosen, workers: seen.extend(chosen) or []), redirect_stdout(io.StringIO()):
            for part in range(5):
                before = len(seen)
                self.assertEqual(main(["--part", f"{part}/5"]), 0)
                self.assertEqual(seen[before:], select_part(targets, part, 5))
        self.assertEqual(sorted(seen), sorted(targets))
        with mock.patch("tests.run.run_modules", return_value=[]) as run, redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(["--part", "1/2", "tests.unit.test_run", "tests.unit.test_cli"]), 0)
        self.assertEqual(run.call_args.args[0], ["tests.unit.test_run"])
        self.assertIn("across 1 modules", output.getvalue())

    def test_a_wrong_part_is_an_error(self) -> None:
        for value in ("5/5", "6/5", "0/0", "-1/5", "1", "1/", "/5", "a/5", "1/5/5", "", " 1/5"):
            with self.subTest(value), mock.patch("tests.run.run_modules") as run, redirect_stderr(io.StringIO()) as errors:
                with self.assertRaises(SystemExit) as stopped:
                    main([f"--part={value}"])
                self.assertEqual(stopped.exception.code, 2)
                self.assertIn("--part", errors.getvalue())
                run.assert_not_called()

    def test_run_modules_executes_pass_and_fail_in_parallel(self) -> None:
        self.write("pkg/__init__.py", "")
        self.write(
            "pkg/test_pass.py",
            "import unittest\n\nclass Ok(unittest.TestCase):\n    def test_one(self) -> None:\n        self.assertEqual(1, 1)\n",
        )
        self.write(
            "pkg/test_fail.py",
            "import unittest\n\nclass Bad(unittest.TestCase):\n    def test_boom(self) -> None:\n        self.fail('expected failure')\n",
        )
        results = run_modules(["pkg.test_pass", "pkg.test_fail"], workers=2, cwd=self.root)
        self.assertEqual([r.module for r in results], ["pkg.test_pass", "pkg.test_fail"])
        self.assertEqual((results[0].returncode, results[0].tests), (0, 1))
        self.assertEqual((results[1].returncode, results[1].tests), (1, 1))
        self.assertIn("expected failure", results[1].stderr)

    def test_main_prints_summary_and_returns_exit_code(self) -> None:
        ok = [
            ModuleResult("tests.unit.test_a", 0, 3, 0.12, "", "Ran 3 tests in 0.120s\n\nOK\n"),
            ModuleResult("tests.unit.test_b", 0, 2, 0.08, "", "Ran 2 tests in 0.080s\n\nOK\n"),
        ]
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch("tests.run.run_modules", return_value=ok), redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["--workers", "2", "tests.unit.test_a", "tests.unit.test_b"])
        self.assertEqual(code, 0)
        self.assertRegex(stdout.getvalue(), r"^Ran 5 tests across 2 modules in \d+\.\d{2}s\n$")
        self.assertEqual(stderr.getvalue(), "")

        bad = [
            ok[0],
            ModuleResult("tests.unit.test_bad", 1, 1, 0.05, "", "AssertionError: boom\nRan 1 test in 0.050s\n\nFAILED\n"),
        ]
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch("tests.run.run_modules", return_value=bad), redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["tests.unit.test_a", "tests.unit.test_bad"])
        self.assertEqual(code, 1)
        self.assertRegex(stdout.getvalue(), r"^Ran 4 tests across 2 modules in \d+\.\d{2}s\n$")
        self.assertIn("FAIL: tests.unit.test_bad", stderr.getvalue())
        self.assertIn("AssertionError: boom", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
