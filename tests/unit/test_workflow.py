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
        self.assertEqual(self.run_main(), (0, "pr_unit = task (task, milestone)\nquestions = now (now, batch)\nupgrade_pr = on (on, off)\n"))

    def test_changes_the_given_settings(self) -> None:
        self.write("projinit.toml", _SETTINGS)
        code, output = self.run_main("--questions", "batch")
        self.assertEqual(code, 0, output)
        self.assertIn("questions = batch", output)
        self.assertEqual((self.root / "projinit.toml").read_text(encoding="utf-8"), set_workflow_value(_SETTINGS, "questions", "batch"))

    def test_refuses_a_pr_unit_that_does_not_fit_the_work_branch(self) -> None:
        self.write("projinit.toml", _SETTINGS)
        self.write("knowledge/prospective/Roadmap.md", "# 로드맵\n\n## M0 기반\n\n- [~] M0-T1 첫\n")
        subprocess.run(["git", "init", "-q", "-b", "m0-t1-first", str(self.root)], check=True)
        code, output = self.run_main("--pr-unit", "milestone")
        self.assertEqual(code, 1)
        self.assertIn("태스크 브랜치 대신 마일스톤 브랜치를 씀: m0-t1-first", output)
        self.assertIn('pr_unit = "task"', (self.root / "projinit.toml").read_text(encoding="utf-8"))
        subprocess.run(["git", "-C", str(self.root), "checkout", "-q", "-b", "m0-base"], check=True)
        self.assertEqual(self.run_main("--pr-unit", "milestone")[0], 0)

    def test_unknown_value_is_refused(self) -> None:
        with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()), unittest.mock.patch("sys.stderr", io.StringIO()):
            main(["--root", str(self.root), "--questions", "later"])


if __name__ == "__main__":
    unittest.main()


class UpgradePrTest(RepoTestCase):
    """@doc: knowledge/semantic/design/LongRun.md#71-cli"""

    _FILE = ".github/workflows/projinit-upgrade.yml"

    def setUp(self) -> None:
        super().setUp()
        from projinit.init import init_project

        init_project(self.root, "git@github.com:me/demo.git")

    def run_main(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), *args])
        return code, output.getvalue()

    def test_new_project_has_the_upgrade_workflow_filled_with_the_source(self) -> None:
        text = (self.root / self._FILE).read_text(encoding="utf-8")
        self.assertIn("SOURCE: git+https://github.com/qazcdesnu/ProjInit", text)
        self.assertNotRegex(text, r"\{\{[a-z0-9_]+\}\}")
        self.assertIn("workflow_dispatch:", (self.root / ".github/workflows/verify.yml").read_text(encoding="utf-8"))
        # bash may read a Korean letter right after $name as part of the name, so such variables are braced.
        self.assertNotRegex(text, r"\$[A-Za-z_][A-Za-z0-9_]*[^\x00-\x7f]")

    def test_turning_off_and_on_removes_and_writes_the_workflow(self) -> None:
        from projinit.workflow import upgrade_pr_hint

        code, output = self.run_main("--upgrade-pr", "off")
        self.assertEqual(code, 0, output)
        self.assertIn(f"지움: {self._FILE}", output)
        self.assertIn("upgrade_pr = false", (self.root / "projinit.toml").read_text(encoding="utf-8"))
        self.assertFalse((self.root / self._FILE).exists())
        code, output = self.run_main("--upgrade-pr", "on")
        self.assertIn(f"쓰기: {self._FILE}", output)
        self.assertIn(upgrade_pr_hint(), output)
        self.assertTrue((self.root / self._FILE).is_file())

    def test_upgrade_pr_must_be_a_boolean(self) -> None:
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace("upgrade_pr = true", 'upgrade_pr = "yes"'), encoding="utf-8")
        code, output = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("workflow.upgrade_pr는 true나 false여야 함", output)
