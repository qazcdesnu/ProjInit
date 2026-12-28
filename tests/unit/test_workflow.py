"""Tests for showing and changing the workflow settings.

@doc: knowledge/semantic/design/LongRun.md#73-구현
"""

import io
import subprocess
import unittest
import unittest.mock
from contextlib import redirect_stdout

from tests.support import RepoTestCase
from projinit import workflow as workflow_module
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


class UpgradePrProblemsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/LongRun.md#74-갱신-pr-진단-i75"""

    def setUp(self) -> None:
        super().setUp()
        from projinit.init import init_project

        init_project(self.root, "git@github.com:me/demo.git")
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin", "git@github.com:me/demo.git"], check=True)
        self.calls: list[list[str]] = []

    def fake_gh(self, workflow: str = "ok", allowed: object = True, view: str = "ok"):
        """Return a stand-in for gh: each part answers ok, 404, fail, or (permissions) the given value."""

        def run(root, args):
            self.calls.append(args)
            if args[:2] == ["repo", "view"]:
                if view != "ok":
                    return subprocess.CompletedProcess(args, 1, "", "not logged in")
                return subprocess.CompletedProcess(args, 0, '{"nameWithOwner": "me/demo", "defaultBranchRef": {"name": "main"}}', "")
            if "contents/" in args[1]:
                code, err = {"ok": (0, ""), "404": (1, "gh: Not Found (HTTP 404)"), "fail": (1, "gh: error connecting")}[workflow]
                return subprocess.CompletedProcess(args, code, "", err)
            if allowed == "fail":
                return subprocess.CompletedProcess(args, 1, "", "gh: Must have admin rights (HTTP 403)")
            return subprocess.CompletedProcess(args, 0, f'{{"default_workflow_permissions": "read", "can_approve_pull_request_reviews": {str(allowed).lower()}}}', "")

        return run

    def problems(self, **answers):
        from projinit import workflow

        with unittest.mock.patch.object(workflow, "gh", self.fake_gh(**answers)):
            return workflow.upgrade_pr_problems(self.root)

    def test_nothing_missing_gives_an_empty_list(self) -> None:
        self.assertEqual(self.problems(), [])
        self.assertIn(["api", "repos/me/demo/contents/.github/workflows/projinit-upgrade.yml?ref=main", "--silent"], self.calls)
        self.assertIn(["api", "repos/me/demo/actions/permissions/workflow"], self.calls)

    def test_workflow_missing_from_the_default_branch(self) -> None:
        from projinit.workflow import missing_workflow_problem

        self.assertEqual(self.problems(workflow="404"), [missing_workflow_problem("main")])

    def test_actions_may_not_open_pull_requests(self) -> None:
        from projinit.workflow import pr_permission_problem

        self.assertEqual(self.problems(allowed=False), [pr_permission_problem()])

    def test_both_problems(self) -> None:
        self.assertEqual(len(self.problems(workflow="404", allowed=False)), 2)

    def test_a_check_that_fails_is_skipped(self) -> None:
        from projinit.workflow import pr_permission_problem

        self.assertEqual(self.problems(workflow="fail", allowed=False), [pr_permission_problem()])
        self.assertEqual(self.problems(workflow="ok", allowed="fail"), [])
        self.assertIsNone(self.problems(workflow="fail", allowed="fail"))

    def test_no_login_or_no_gh_skips(self) -> None:
        from projinit import workflow

        self.assertIsNone(self.problems(view="fail"))
        with unittest.mock.patch.object(workflow.shutil, "which", return_value=None):
            self.assertIsNone(workflow.gh(self.root, ["repo", "view"]))
            self.assertIsNone(workflow.upgrade_pr_problems(self.root))

    def test_no_origin_does_not_call_gh(self) -> None:
        subprocess.run(["git", "-C", str(self.root), "remote", "remove", "origin"], check=True)
        self.assertIsNone(self.problems(workflow="404", allowed=False))
        self.assertEqual(self.calls, [])

    def test_an_ssh_alias_origin_is_left_to_gh(self) -> None:
        # An origin through an SSH alias host names no github.com; gh resolves it.
        subprocess.run(["git", "-C", str(self.root), "remote", "set-url", "origin", "git@github-me:me/demo.git"], check=True)
        self.assertEqual(len(self.problems(workflow="404", allowed=False)), 2)
        self.assertEqual(self.calls[0][:2], ["repo", "view"])
        # A host gh does not know fails in gh, and the check is skipped.
        subprocess.run(["git", "-C", str(self.root), "remote", "set-url", "origin", "git@gitlab.com:me/demo.git"], check=True)
        self.assertIsNone(self.problems(view="fail"))

    def run_command(self, module, *args: str, **answers) -> str:
        from projinit import status, workflow

        output = io.StringIO()
        # The status asks for a new ProjInit version too; the test stays off the network.
        with unittest.mock.patch.object(workflow, "gh", self.fake_gh(**answers)), unittest.mock.patch.object(status, "remote_tags", return_value=None), redirect_stdout(output):
            module.main([*args, "--root", str(self.root)])
        return output.getvalue()

    def test_status_workflow_and_upgrade_tell_the_problems(self) -> None:
        import json

        from projinit import status, upgrade
        from projinit.workflow import missing_workflow_problem, pr_permission_problem, upgrade_pr_hint

        lines = (missing_workflow_problem("main"), pr_permission_problem())
        for text in (self.run_command(status, workflow="404", allowed=False), self.run_command(workflow_module, workflow="404", allowed=False)):
            for line in lines:
                self.assertIn(line, text)
        data = json.loads(self.run_command(status, "--json", workflow="404", allowed=False))
        self.assertEqual(data["workflow"]["upgrade_pr_problems"], list(lines))
        self.assertEqual(json.loads(self.run_command(status, "--json"))["workflow"]["upgrade_pr_problems"], [])
        self.assertIsNone(json.loads(self.run_command(status, "--json", "--offline", workflow="404"))["workflow"]["upgrade_pr_problems"])
        # Turning the upgrade PR on asks too; the general hint stays only when nothing could be asked.
        self.run_command(workflow_module, "--upgrade-pr", "off")
        text = self.run_command(workflow_module, "--upgrade-pr", "on", workflow="404")
        self.assertIn(lines[0], text)
        self.assertNotIn(upgrade_pr_hint(), text)
        self.assertIn(upgrade_pr_hint(), self.run_command(workflow_module, "--upgrade-pr", "on", view="fail"))
        # Changing another setting does not ask GitHub.
        self.calls.clear()
        self.run_command(workflow_module, "--questions", "batch")
        self.assertEqual(self.calls, [])
        with unittest.mock.patch.object(workflow_module, "gh", self.fake_gh(allowed=False)):
            self.assertEqual(upgrade.upgrade_pr_notes(self.root), [pr_permission_problem()])
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace("upgrade_pr = true", "upgrade_pr = false"), encoding="utf-8")
        with unittest.mock.patch.object(workflow_module, "gh", self.fake_gh(allowed=False)):
            self.assertEqual(upgrade.upgrade_pr_notes(self.root), [])
            text = self.run_command(status, allowed=False)
        self.assertNotIn(pr_permission_problem(), text)
