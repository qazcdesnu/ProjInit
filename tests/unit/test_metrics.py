"""Tests of the cost metrics on small temporary repositories.

@doc: knowledge/semantic/design/Metrics.md#21-구현
"""

import io
import json
import os
import shutil
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from projinit import template
from projinit.run_checks import CHECKS, CheckResult
from tests.metrics import measure as metrics
from tests.support import RepoTestCase

_REPO = Path(__file__).resolve().parents[2]
_OLD_TEMPLATES = "src/projinit/templates"
_TEMPLATES = f"{_OLD_TEMPLATES}/ko"
_RECORD = "## {work} 제목\n\n- 시작일: 2026-12-01\n\n### 계획\n{plan}\n"


class _MetricsCase(RepoTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.write(f"{_TEMPLATES}/AGENTS.md", "진입\n")
        self.write(f"{_TEMPLATES}/CLAUDE.md", "@AGENTS.md\n")
        self.write(f"{_TEMPLATES}/knowledge/procedural/A.md", "규칙 {{projinit}}\n")
        self.write(f"{_TEMPLATES}/knowledge/procedural/B.md", "abc\n")
        self.write(f"{_TEMPLATES}/knowledge/procedural/note.txt", "세지 않음\n")
        self.write("pyproject.toml", '[project]\nversion = "1.2.3"\n')
        self.archive(9, {"M9-T1": 1, "I3": 3})

    def archive(self, milestone: int, plans: dict[str, int]) -> None:
        records = [_RECORD.format(work=work, plan="- 줄\n\n" * count) for work, count in plans.items()]
        self.write(f"knowledge/episodic/Done-M{milestone}.md", "# 완료\n\n" + "\n".join(records))

    def git(self, *args: str) -> str:
        # A hook's git variables would send these commands to the real repository.
        env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        command = ["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=none", *args]
        return subprocess.run(command, capture_output=True, encoding="utf-8", check=True, env=env).stdout.strip()

    def commit(self) -> None:
        self.git("init", "-q")
        self.assertEqual(Path(self.git("rev-parse", "--show-toplevel")).resolve(), self.root)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "first")
        self.git("tag", "v1")

    def run_main(self, *args: str) -> tuple[int, str, str]:
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            code = metrics.main(list(args), self.root)
        return code, output.getvalue(), errors.getvalue()


class RuleSizeTest(_MetricsCase):
    """@doc: knowledge/semantic/design/Metrics.md#1-지표"""

    def test_counts_utf8_bytes_of_the_raw_templates(self) -> None:
        size = metrics.rule_size(self.root)
        self.assertEqual(size.rules, {"A.md": 20, "B.md": 4})
        self.assertEqual(size.entries, {"AGENTS.md": 7, "CLAUDE.md": 11})
        self.assertEqual((size.rules_total, size.entries_total, size.total), (24, 18, 42))

    def test_rule_total_is_what_the_budget_limits(self) -> None:
        folder = template.template_dir() / "knowledge" / "procedural"
        expected = sum(len(path.read_text(encoding="utf-8").encode("utf-8")) for path in folder.glob("*.md"))
        self.assertEqual(metrics.rule_size(_REPO).rules_total, expected)

    def test_measures_the_templates_from_before_the_language_folders(self) -> None:
        shutil.move(self.root / _TEMPLATES, self.root / "moved")
        shutil.rmtree(self.root / _OLD_TEMPLATES)
        shutil.move(self.root / "moved", self.root / _OLD_TEMPLATES)
        self.commit()
        for ref in (None, "v1"):
            size = metrics.rule_size(self.root, ref)
            self.assertEqual((size.rules, size.entries), ({"A.md": 20, "B.md": 4}, {"AGENTS.md": 7, "CLAUDE.md": 11}))

    def test_language_folder_comes_before_the_old_place(self) -> None:
        self.write(f"{_OLD_TEMPLATES}/knowledge/procedural/Old.md", "옛 규칙\n")
        self.assertEqual(set(metrics.rule_size(self.root).rules), {"A.md", "B.md"})

    def test_reads_a_commit_instead_of_the_working_tree(self) -> None:
        self.commit()
        before = metrics.rule_size(self.root)
        self.write(f"{_TEMPLATES}/knowledge/procedural/B.md", "길어진 규칙\n")
        self.assertEqual(metrics.rule_size(self.root, "v1"), before)
        self.assertNotEqual(metrics.rule_size(self.root), before)

    def test_missing_documents_are_an_error(self) -> None:
        (self.root / _TEMPLATES / "CLAUDE.md").unlink()
        with self.assertRaisesRegex(metrics.MetricsError, "CLAUDE.md"):
            metrics.rule_size(self.root)


class RecordLinesTest(_MetricsCase):
    """@doc: knowledge/semantic/design/Metrics.md#1-지표"""

    def test_counts_non_blank_lines_and_finds_the_latest_milestone(self) -> None:
        self.archive(10, {"M10-T1": 2})
        records = metrics.record_lines(self.root)
        self.assertEqual(records.milestones, {9: {"M9-T1": 4, "I3": 6}, 10: {"M10-T1": 5}})
        self.assertEqual(records.latest, 10)
        self.assertEqual(records.everything, {"M9-T1": 4, "I3": 6, "M10-T1": 5})

    def test_reads_a_commit(self) -> None:
        self.commit()
        self.archive(10, {"M10-T1": 2})
        self.assertEqual(metrics.record_lines(self.root, "v1").milestones, {9: {"M9-T1": 4, "I3": 6}})

    def test_malformed_record_is_an_error(self) -> None:
        self.write("knowledge/episodic/Done-M10.md", "## 제목만\n")
        with self.assertRaisesRegex(metrics.MetricsError, "Done-M10.md:1"):
            metrics.record_lines(self.root)


class CheckTimeTest(_MetricsCase):
    """@doc: knowledge/semantic/design/Metrics.md#1-지표"""

    def test_runs_the_checkers_without_the_project_commands(self) -> None:
        self.write("projinit.toml", '[check]\ncommands = ["echo ran > ran.txt"]\n')
        taken = metrics.check_time(self.root, runs=1)
        self.assertEqual(len(taken.runs), 1)
        self.assertGreater(taken.median, 0)
        self.assertFalse((self.root / "ran.txt").exists())
        self.assertIn("check_docs", taken.failed)
        self.assertLessEqual(set(taken.failed), {name for name, _ in CHECKS})

    def test_takes_the_median_of_three_runs(self) -> None:
        results = [[CheckResult("a", 0, "")], [CheckResult("a", 1, "")], [CheckResult("a", 1, "")]]
        clock = mock.Mock(perf_counter=mock.Mock(side_effect=[0, 1, 10, 15, 20, 22]))
        with mock.patch.object(metrics, "run_all", side_effect=results), mock.patch.object(metrics, "time", clock):
            taken = metrics.check_time(self.root)
        self.assertEqual((taken.runs, taken.median, taken.failed), ((1, 5, 2), 2, ("a",)))


class OutputTest(_MetricsCase):
    """@doc: knowledge/semantic/design/Metrics.md#2-명령"""

    def setUp(self) -> None:
        super().setUp()
        for name, value in (("baseline", self.root), ("check_time", metrics.CheckTime((1.0, 3.0, 2.0)))):
            patcher = mock.patch.object(metrics, name, return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)
        environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        patcher = mock.patch.dict(os.environ, environment, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_working_tree_row(self) -> None:
        code, output, _ = self.run_main()
        self.assertEqual(code, 0)
        row = output.splitlines()[2]
        self.assertTrue(row.startswith("| 작업 트리 (1.2.3) | 42 (24 + 18) | 중앙값 5, 최댓값 6 (2개); M9: 중앙값 5, 최댓값 6 (2개) | 2.00초 | 2.00초 | "), row)
        self.assertIn(metrics.environment(), row)
        self.assertIn("- A.md: 20", output)

    def test_ref_row_leaves_the_times_out(self) -> None:
        self.commit()
        code, output, _ = self.run_main("--ref", "v1")
        self.assertEqual(code, 0)
        row = output.splitlines()[2]
        self.assertTrue(row.startswith("| v1 | 42 (24 + 18) |"), row)
        self.assertTrue(row.endswith("| - | - | - |"), row)

    def test_json(self) -> None:
        code, output, _ = self.run_main("--json")
        self.assertEqual(code, 0)
        data = json.loads(output)
        self.assertEqual(data["rule_bytes"]["total"], 42)
        self.assertEqual(data["record_lines"]["all"], {"count": 2, "median": 5, "max": 6, "largest": "I3"})
        self.assertEqual(data["check_seconds"]["repository"], {"median": 2.0, "runs": [1.0, 3.0, 2.0], "failed": []})

    def test_no_archives_yet(self) -> None:
        (self.root / "knowledge/episodic/Done-M9.md").unlink()
        code, output, _ = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("| 42 (24 + 18) | - |", output)
        self.assertIsNone(json.loads(self.run_main("--json")[1])["record_lines"]["all"])

    def test_unknown_ref_fails_with_a_reason(self) -> None:
        self.commit()
        code, output, errors = self.run_main("--ref", "none")
        self.assertEqual((code, output), (1, ""))
        self.assertIn("재지 못함", errors)

    def test_git_variables_stop_the_new_project(self) -> None:
        with mock.patch.dict(os.environ, {"GIT_DIR": "elsewhere"}):
            code, _, errors = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("GIT_DIR", errors)
        metrics.baseline.assert_not_called()


if __name__ == "__main__":
    unittest.main()
