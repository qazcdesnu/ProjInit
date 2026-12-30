"""Tests for using the result of a project command that already passed on the same content.

@doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1
"""

import contextlib
import io
import json
import os
import subprocess
import unittest
from pathlib import Path
from unittest import mock

from projinit import reuse, run_checks
from projinit.config import AGENTS, load_project
from projinit.init import init_project
from projinit.run_checks import CHECKS, CheckResult, run_all
from tests.support import RepoTestCase


class ReuseTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1"""

    def setUp(self) -> None:
        super().setUp()
        clean = {key: value for key, value in os.environ.items() if key not in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")}
        clean["GIT_CEILING_DIRECTORIES"] = str(self.root)
        patcher = mock.patch.dict(os.environ, clean, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        # What the commands leave behind lies outside the repository, so that it is not a change of its content.
        self.runs = self.root / "runs"
        self.failing = self.root / "failing"
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.command = self.counting("one")
        self.settings(self.command)
        self.write("repo/a.txt", "one\n")
        self.write("repo/b.txt", "b\n")
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.git("config", "core.autocrlf", "false")
        self.commit()
        self.record = self.repo / ".git/projinit/passed.json"
        self.checkers = 0

    def git(self, *args: str, cwd: Path | None = None) -> str:
        done = subprocess.run(["git", "-C", str(cwd or self.repo), *args], check=True, capture_output=True, encoding="utf-8")
        return done.stdout

    def commit(self) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "commit")

    def counting(self, name: str) -> str:
        """A command that writes its name on each run and fails while the failing file is there."""
        return f"echo {name} >> '{self.runs.as_posix()}'; test ! -e '{self.failing.as_posix()}'"

    def settings(self, *commands: str, extra: str = "") -> None:
        self.write("repo/projinit.toml", f"[check]\ncommands = {json.dumps(commands)}\n{extra}")

    def count(self) -> int:
        return len(self.runs.read_text(encoding="utf-8").splitlines()) if self.runs.exists() else 0

    def check(self, *args: str, root: Path | None = None) -> int:
        def checker(name: str, *_: object) -> CheckResult:
            self.checkers += 1
            return CheckResult(name, 0, "")

        with (
            mock.patch.object(run_checks, "_run_checker", checker),
            mock.patch("sys.stdin", io.StringIO("{}")),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            return run_checks.main(["--root", str(root or self.repo), *args])

    def stop(self, agent: str = "claude", root: Path | None = None) -> int:
        return self.check("--hook", "stop", "--agent", agent, root=root)

    def assert_runs(self, ran: int, action) -> None:
        before = self.count()
        action()
        self.assertEqual(self.count() - before, ran)

    def assert_never_reused(self) -> None:
        self.assertIsNone(reuse.content_key(self.repo, self.command))
        self.assert_runs(1, self.stop)
        self.assert_runs(1, self.stop)
        self.assertFalse(self.record.exists())

    def test_the_stop_hook_of_every_agent_runs_a_command_once_and_the_checkers_each_time(self) -> None:
        for agent in AGENTS:
            with self.subTest(agent=agent):
                self.write("repo/a.txt", f"{agent}\n")
                before = self.checkers
                self.assert_runs(1, lambda: self.stop(agent))
                self.assert_runs(0, lambda: self.stop(agent))
                self.assert_runs(0, lambda: self.stop(agent))
                self.assertEqual(self.checkers - before, 3 * len(CHECKS))

    def test_a_real_project_passes_the_stop_hook_with_the_result(self) -> None:
        real = self.root / "real"
        with contextlib.redirect_stdout(io.StringIO()):
            init_project(real, None, AGENTS, "ko")
        text = (real / "projinit.toml").read_text(encoding="utf-8")
        self.assertIn("\nreuse_passed = true\n", text)
        (real / "projinit.toml").write_text(text.replace("commands = []", f"commands = [{json.dumps(self.command)}]"), encoding="utf-8")
        self.git("add", "-A", cwd=real)
        self.git("update-index", "--chmod=+x", ".githooks/pre-commit", ".githooks/commit-msg", cwd=real)
        identity = ("-c", "user.email=t@example.com", "-c", "user.name=t", "-c", "core.hooksPath=/dev/null")
        self.git(*identity, "commit", "-q", "-m", "M0-T1(진행 중): 처음", cwd=real)
        project = load_project(real)
        self.assertEqual([result.reused for result in run_all(project)], [False] * (len(CHECKS) + 1))
        results = run_all(project, reuse=True)
        self.assertEqual([result.name for result in results], [*(name for name, _ in CHECKS), self.command])
        self.assertEqual([result.reused for result in results], [False] * len(CHECKS) + [True])
        self.assertEqual([(result.name, result.output) for result in results if result.returncode], [])
        self.assertEqual(self.count(), 1)

    def test_any_change_of_the_content_runs_it_again(self) -> None:
        def executable() -> None:
            if self.git("config", "--default", "true", "core.fileMode").strip() == "true":
                (self.repo / "b.txt").chmod(0o755)
            else:
                self.git("update-index", "--chmod=+x", "b.txt")

        changes = {
            "tracked file": lambda: self.write("repo/a.txt", "two\n"),
            "new untracked file": lambda: self.write("repo/new.txt", "new\n"),
            "untracked file": lambda: self.write("repo/new.txt", "changed\n"),
            "renamed file": lambda: (self.repo / "new.txt").rename(self.repo / "newer.txt"),
            "case of a file name": lambda: (self.repo / "Mod.py").rename(self.repo / "mod.py"),
            "case of the name again": lambda: (self.repo / "mod.py").rename(self.repo / "MOD.py"),
            "case of a folder name": lambda: (self.repo / "Folder").rename(self.repo / "folder"),
            "deleted file": lambda: (self.repo / "a.txt").unlink(),
            "executable bit": executable,
            "commit": self.commit,
            "empty commit": self.commit,
        }
        self.write("repo/Mod.py", "x = 1\n")
        self.write("repo/Folder/c.txt", "c\n")
        self.commit()
        self.stop()
        for name, change in changes.items():
            with self.subTest(change=name):
                change()
                self.assert_runs(1, self.stop)
                self.assert_runs(0, self.stop)

    def test_a_change_right_after_staging_with_the_same_size_is_seen(self) -> None:
        for number in range(10, 30):
            self.write("repo/a.txt", f"{number}\n")
            self.git("add", "a.txt")
            before = reuse.content_state(self.repo)
            self.write("repo/a.txt", f"{number + 50}\n")
            self.assertNotEqual(reuse.content_state(self.repo), before)

    def test_another_command_or_projinit_version_runs_it_again(self) -> None:
        self.stop()
        key = reuse.content_key(self.repo, self.command)
        self.assertNotEqual(reuse.content_key(self.repo, self.command + " "), key)
        with mock.patch.object(reuse, "version", return_value="99.0.0"):
            self.assertNotEqual(reuse.content_key(self.repo, self.command), key)
            self.assert_runs(1, self.stop)
            self.assert_runs(0, self.stop)
        # An ignored settings file changes the command without changing the content.
        self.write("repo/.gitignore", "projinit.toml\n")
        self.git("rm", "-q", "--cached", "projinit.toml")
        self.stop()
        state = reuse.content_state(self.repo)
        self.settings(self.counting("other"))
        self.assertEqual(reuse.content_state(self.repo), state)
        self.assert_runs(1, self.stop)
        self.assert_runs(0, self.stop)

    def test_each_command_is_kept_apart(self) -> None:
        self.settings(self.command, f"test ! -e '{self.failing.as_posix()}2'", self.counting("two"))
        self.assert_runs(2, self.stop)
        self.assert_runs(0, self.stop)
        self.assertEqual(len(json.loads(self.record.read_text(encoding="utf-8"))), 3)
        with mock.patch.object(run_checks, "content_state", wraps=reuse.content_state) as measured:
            self.stop()
            self.assertEqual(measured.call_count, 1)
            measured.reset_mock()
            self.check()
            self.assertEqual(measured.call_count, 4)

    def test_no_key_outside_git(self) -> None:
        (self.repo / ".git").rename(self.root / "moved")
        self.assert_never_reused()

    def test_no_key_without_a_commit(self) -> None:
        self.git("update-ref", "-d", "HEAD")
        self.assert_never_reused()

    def test_no_key_when_git_fails(self) -> None:
        (self.repo / ".git/index").write_bytes(b"broken")
        self.assert_never_reused()
        with mock.patch.object(reuse.subprocess, "run", side_effect=FileNotFoundError("git")):
            self.assertIsNone(reuse.content_key(self.repo, self.command))

    def test_no_key_with_a_nested_repository_or_a_submodule(self) -> None:
        nested = self.repo / "nested"
        self.git("init", "-q", str(nested))
        self.git("-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "x", cwd=nested)
        self.assert_never_reused()
        self.git("add", "nested")
        self.assert_never_reused()

    def test_an_untracked_file_an_ignore_rule_keeps_whatever_its_case_is_seen(self) -> None:
        self.git("config", "core.ignoreCase", "true")
        self.write("repo/.gitignore", "*.log\n!keep.log\n")
        self.commit()
        self.write("repo/Keep.log", "one\n")
        self.assertIn("?? Keep.log", self.git("status", "--porcelain"))
        self.assert_runs(1, self.stop)
        self.assert_runs(0, self.stop)
        self.write("repo/Keep.log", "two\n")
        self.assert_runs(1, self.stop)
        self.assert_runs(0, self.stop)

    def test_a_tracked_folder_that_became_a_repository_is_still_seen(self) -> None:
        self.write("repo/pkg/a.txt", "a\n")
        self.commit()
        nested = self.repo / "pkg"
        self.git("init", "-q", cwd=nested)
        self.git("-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "x", cwd=nested)
        self.stop()
        for path, text in (("new.txt", "new\n"), ("new.txt", "changed\n"), ("a.txt", "changed\n"), ("deep/new.txt", "new\n")):
            with self.subTest(path=path, text=text):
                self.write(f"repo/pkg/{path}", text)
                self.assert_runs(1, self.stop)
                self.assert_runs(0, self.stop)

    def test_no_key_with_files_git_does_not_look_at(self) -> None:
        for flag in ("skip-worktree", "assume-unchanged"):
            with self.subTest(flag=flag):
                self.git("update-index", f"--{flag}", "a.txt")
                self.assert_never_reused()
                self.git("update-index", f"--no-{flag}", "a.txt")
        self.assertIsNotNone(reuse.content_key(self.repo, self.command))

    def test_a_file_changed_during_the_run_is_not_written_down(self) -> None:
        self.settings(self.command + "; echo x >> made.txt")
        self.assert_runs(1, self.stop)
        self.assert_runs(1, self.stop)
        self.assertFalse(self.record.exists())

    def test_a_direct_check_always_runs_and_the_stop_hook_uses_its_pass(self) -> None:
        self.assert_runs(1, self.check)
        self.assert_runs(0, self.stop)
        self.assert_runs(1, self.check)
        self.assert_runs(0, lambda: self.check("--staged"))
        self.assert_runs(0, lambda: self.check("--hook", "pre-commit"))

    def test_task_done_runs_it_again(self) -> None:
        from projinit.records import _run_check

        self.stop()
        self.assert_runs(1, lambda: _run_check(load_project(self.repo)))
        self.assert_runs(0, self.stop)

    def test_a_failure_drops_the_record(self) -> None:
        self.assertEqual(self.check(), 0)
        entry = json.loads(self.record.read_text(encoding="utf-8"))[self.command]
        self.assertEqual(sorted(entry), ["date", "key", "seconds"])
        self.write("failing", "")
        self.assertEqual(self.check(), 1)
        self.assertEqual(json.loads(self.record.read_text(encoding="utf-8")), {})
        self.assertEqual(self.stop(), 2)
        self.failing.unlink()
        self.assert_runs(1, self.stop)
        self.assert_runs(0, self.stop)

    def test_turned_off_it_neither_uses_nor_writes(self) -> None:
        self.settings(self.command, extra="reuse_passed = false\n")
        with mock.patch.object(run_checks, "content_state") as measured:
            for _ in range(2):
                self.assert_runs(1, self.stop)
                self.assert_runs(1, self.check)
            measured.assert_not_called()
        self.assertFalse(self.record.exists())
        reuse.remember(self.repo, self.command, reuse.content_key(self.repo, self.command), 1.0)
        self.assert_runs(1, self.stop)

    def test_the_index_and_the_objects_of_the_user_stay_as_they_were(self) -> None:
        self.write("repo/a.txt", "staged\n")
        self.git("add", "a.txt")
        self.write("repo/a.txt", "changed\n")
        self.write("repo/new.txt", "new\n")

        def seen() -> dict[str, bytes]:
            files = [self.repo / ".git/index", *(self.repo / ".git/objects").rglob("*")]
            return {str(path): path.read_bytes() if path.is_file() else b"" for path in files}

        before = seen()
        self.assertIsNotNone(reuse.content_key(self.repo, self.command))
        self.stop()
        self.stop()
        self.assertEqual(seen(), before)
        self.assertEqual(self.git("status", "--porcelain"), "MM a.txt\n?? new.txt\n")

    def test_a_broken_record_is_empty_and_one_that_cannot_be_written_changes_nothing(self) -> None:
        self.stop()
        for text in ("{", "[]", json.dumps({self.command: "x"}), json.dumps({self.command: {"key": None}})):
            with self.subTest(text=text):
                self.record.write_text(text, encoding="utf-8")
                self.assert_runs(1, self.stop)
                self.assert_runs(0, self.stop)
        self.record.unlink()
        self.record.parent.rmdir()
        self.record.parent.write_text("a file where the folder should be\n", encoding="utf-8")
        self.assertEqual(self.stop(), 0)
        self.assert_runs(1, self.stop)

    def test_worktrees_and_projects_in_one_repository_are_kept_apart(self) -> None:
        self.stop()
        linked = self.root / "linked"
        self.git("worktree", "add", "-q", "--detach", str(linked))
        self.assert_runs(1, lambda: self.stop(root=linked))
        self.assert_runs(0, lambda: self.stop(root=linked))
        self.assertTrue((self.repo / ".git/worktrees/linked/projinit/passed.json").is_file())
        inner = self.repo / "inner"
        self.write("repo/inner/projinit.toml", (self.repo / "projinit.toml").read_text(encoding="utf-8"))
        self.commit()
        self.stop()
        self.assert_runs(1, lambda: self.stop(root=inner))
        self.write("repo/a.txt", "outside the inner project\n")
        self.assert_runs(1, lambda: self.stop(root=inner))


if __name__ == "__main__":
    unittest.main()
