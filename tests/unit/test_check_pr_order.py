"""Tests for the pull request order checker and the CI workflow that runs it.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import io
import json
import os
import re
import shutil
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tests.support import RepoTestCase
from projinit.check_pr_order import main, missing_earlier_prs
from projinit.lang import LANGUAGES
from projinit.template import template_dir

_FILE = ".github/workflows/verify.yml"
_REPOSITORY = Path(__file__).resolve().parents[2]
_WORKFLOWS = {"repository": _REPOSITORY / _FILE} | {language: template_dir(language) / _FILE for language in LANGUAGES}

# Steps are found by the command they run, because their names differ by language.
_TITLE = " commits --subject "
_ORDER = " pr-order --pr "
_CHECK = " check ${BASE:+"


def _steps(text: str) -> list[str]:
    """Split the only job of the workflow into the text of its steps."""
    return re.split(r"(?m)^      - ", text.split("\n    steps:\n", 1)[1])[1:]


def _step_index(steps: list[str], command: str) -> int:
    """Return the position of the one step that runs the command."""
    found = [index for index, step in enumerate(steps) if command in step]
    if len(found) != 1:
        raise AssertionError(f"expected one step with {command!r}, found {len(found)}")
    return found[0]


class CheckPrOrderTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def git(self, *args: str) -> str:
        command = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args]
        return subprocess.run(command, cwd=self.root, capture_output=True, encoding="utf-8", check=True).stdout.strip()

    def commit(self, name: str) -> str:
        self.write(f"{name}.txt", name)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", name)
        return self.git("rev-parse", "HEAD")

    def setUp(self) -> None:
        super().setUp()
        self.git("init", "-q", "-b", "main")
        self.commit("base")
        self.git("switch", "-q", "-c", "i1-first")
        self.first = self.commit("first")
        self.git("switch", "-q", "-c", "i2-stacked")
        self.second = self.commit("second")
        self.git("switch", "-q", "-c", "i3-from-main", "main")
        self.third = self.commit("third")
        self.prs = [
            {"number": 1, "headRefName": "i1-first", "headRefOid": self.first},
            {"number": 2, "headRefName": "i2-stacked", "headRefOid": self.second},
            {"number": 3, "headRefName": "i3-from-main", "headRefOid": self.third},
            {"number": 4, "headRefName": "i4-gone", "headRefOid": "0" * 40},
        ]

    def test_stacked_branch_contains_earlier_prs(self) -> None:
        self.git("switch", "-q", "i2-stacked")
        self.assertEqual(missing_earlier_prs(self.root, self.prs, 2), [])

    def test_branch_from_main_misses_earlier_prs_and_later_prs_are_ignored(self) -> None:
        self.git("switch", "-q", "i3-from-main")
        self.assertEqual([pr["number"] for pr in missing_earlier_prs(self.root, self.prs, 3)], [1, 2])
        self.assertEqual(missing_earlier_prs(self.root, self.prs, 1), [])

    def test_unknown_commit_counts_as_missing_and_main_reports(self) -> None:
        self.git("switch", "-q", "i2-stacked")
        listing = self.write("open-prs.json", json.dumps(self.prs))
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), "--pr", "5", "--open-prs", str(listing)])
        self.assertEqual(code, 1)
        self.assertIn("PR #5:1: PR #3 (i3-from-main)를 포함하지 않음", output.getvalue())
        self.assertIn("PR #4 (i4-gone)를 포함하지 않음", output.getvalue())
        self.assertNotIn("PR #1 ", output.getvalue())


class VerifyWorkflowTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def test_pull_request_rules_come_before_the_full_check(self) -> None:
        for name, path in _WORKFLOWS.items():
            with self.subTest(name):
                text = path.read_text(encoding="utf-8")
                # Step order only decides what fails first within one job, and only if a failure stops the job.
                self.assertEqual(text.count("runs-on:"), 1)
                self.assertNotIn("continue-on-error", text)
                steps = _steps(text)
                check = _step_index(steps, _CHECK)
                self.assertLess(_step_index(steps, _TITLE), check)
                self.assertLess(_step_index(steps, _ORDER), check)

    @unittest.skipUnless(shutil.which("jq"), "jq가 없어 워크플로의 거르기 식을 돌릴 수 없다")
    def test_filter_drops_only_the_pull_request_of_the_base_branch(self) -> None:
        pulls = [
            {"number": 1, "headRefName": "base-branch", "headRefOid": "a", "isCrossRepository": False},
            {"number": 2, "headRefName": "base-branch", "headRefOid": "b", "isCrossRepository": True},
            {"number": 3, "headRefName": "other", "headRefOid": "c", "isCrossRepository": False},
            {"number": 4, "headRefName": "other", "headRefOid": "d", "isCrossRepository": True},
        ]
        for name, path in _WORKFLOWS.items():
            with self.subTest(name):
                steps = _steps(path.read_text(encoding="utf-8"))
                step = steps[_step_index(steps, _ORDER)]
                self.assertIn("BASE_BRANCH: ${{ github.base_ref }}\n", step)
                fields = re.search(r"--json (\S+)", step)
                self.assertIsNotNone(fields)
                self.assertEqual(set(fields[1].split(",")), set(pulls[0]))
                expression = re.search(r"--jq '([^']+)'", step)
                self.assertIsNotNone(expression, "the open PR list is not filtered")
                result = subprocess.run(
                    ["jq", "-c", expression[1]],
                    input=json.dumps(pulls),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    env=os.environ | {"BASE_BRANCH": "base-branch"},
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), pulls[1:])
