"""Tests for showing and changing the workflow settings.

@doc: knowledge/semantic/design/LongRun.md#73-구현
"""

import io
import subprocess
import unittest
import unittest.mock
from contextlib import redirect_stdout

from tests.support import RepoTestCase
from projinit.workflow import main, set_workflow_value

_SETTINGS = """[projinit]
agents = ["claude"]

[workflow]
# PR 단위
pr_unit = "task"

[template]
repository = "x"
"""


class SetWorkflowValueTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/LongRun.md#73-구현"""

    def test_replaces_only_the_key_line(self) -> None:
        changed = set_workflow_value(_SETTINGS, "pr_unit", "milestone")
        self.assertEqual(changed, _SETTINGS.replace('pr_unit = "task"', 'pr_unit = "milestone"'))

    def test_adds_a_missing_key_at_the_end_of_the_table(self) -> None:
        changed = set_workflow_value(_SETTINGS, "questions", "batch")
        self.assertIn('pr_unit = "task"\nquestions = "batch"\n\n[template]', changed)

    def test_adds_a_missing_table(self) -> None:
        self.assertEqual(set_workflow_value("[check]\ncommands = []\n\n", "questions", "batch"),
                         '[check]\ncommands = []\n\n[workflow]\nquestions = "batch"\n')
        self.assertEqual(set_workflow_value("", "pr_unit", "task"), '[workflow]\npr_unit = "task"\n')

    def test_key_of_another_table_is_left_alone(self) -> None:
        text = '[other]\nquestions = 1\n\n[workflow]\n'
        self.assertEqual(set_workflow_value(text, "questions", "now"), '[other]\nquestions = 1\n\n[workflow]\nquestions = "now"\n')


class WorkflowCommandTest(RepoTestCase):
    """@doc: knowledge/semantic/design/LongRun.md#73-구현"""

    def run_main(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), *args])
        return code, output.getvalue()

    def test_shows_the_settings(self) -> None:
        self.assertEqual(self.run_main(), (0, "pr_unit = task (task, milestone)\nquestions = now (now, batch)\n"))

    def test_changes_the_given_settings(self) -> None:
        self.write("projinit.toml", _SETTINGS)
        code, output = self.run_main("--questions", "batch")
        self.assertEqual(code, 0, output)
        self.assertIn("questions = batch", output)
        self.assertEqual((self.root / "projinit.toml").read_text(), set_workflow_value(_SETTINGS, "questions", "batch"))

    def test_refuses_a_pr_unit_that_does_not_fit_the_work_branch(self) -> None:
        self.write("projinit.toml", _SETTINGS)
        self.write("knowledge/prospective/Roadmap.md", "# 로드맵\n\n## M0 기반\n\n- [~] M0-T1 첫\n")
        subprocess.run(["git", "init", "-q", "-b", "m0-t1-first", str(self.root)], check=True)
        code, output = self.run_main("--pr-unit", "milestone")
        self.assertEqual(code, 1)
        self.assertIn("태스크 브랜치 대신 마일스톤 브랜치를 씀: m0-t1-first", output)
        self.assertIn('pr_unit = "task"', (self.root / "projinit.toml").read_text())
        subprocess.run(["git", "-C", str(self.root), "checkout", "-q", "-b", "m0-base"], check=True)
        self.assertEqual(self.run_main("--pr-unit", "milestone")[0], 0)

    def test_unknown_value_is_refused(self) -> None:
        with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()), unittest.mock.patch("sys.stderr", io.StringIO()):
            main(["--root", str(self.root), "--questions", "later"])


if __name__ == "__main__":
    unittest.main()
