"""Tests for the role definitions and the team-guard hook.

@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
"""

import io
import json
import subprocess
import sys
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from tests.support import RepoTestCase
from projinit.check_template import check_team_agents
from projinit.config import load_project
from projinit.guard import agent_worktree, guard, linked_worktrees, locate, team_guard_main
from projinit.init import init_project, write_team_agents

TEAM = '\n[team]\nenabled = true\nevaluator_model = "haiku"\nslots = 2\n\n[team.roles.api]\ndescription = "API"\npaths = ["src/api/**"]\nread = ["docs/**"]\n'


class GuardTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제"""

    def setUp(self) -> None:
        super().setUp()
        init_project(self.root, "git@github.com:me/demo.git")
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace("\n[template]", TEAM + "\n[template]"), encoding="utf-8")
        self.project = load_project(self.root)

    def check(self, tool: str, agent: str | None, **tool_input: str) -> str | None:
        event: dict = {"tool_name": tool, "tool_input": tool_input}
        if agent is not None:
            event.update(agent_id="x1", agent_type=agent)
        return guard(self.project, event)

    def test_writes_and_checks_role_definitions(self) -> None:
        self.write(".claude/agents/mine.md", "---\nname: mine\ndescription: 내 것\n---\n")
        old = "---\nname: old\n---\n\n<!-- projinit이 projinit.toml의 [team]에서 만든다. 손으로 고치지 않고 projinit team으로 바꾼다. -->\n"
        self.write(".claude/agents/old.md", old)
        self.write(".projinit/base/.claude/agents/old.md", old)
        self.assertEqual(len(check_team_agents(self.project)), 4)
        changed = [action.path for action in write_team_agents(self.project)]
        self.assertEqual(changed, [".claude/agents/evaluator.md", ".claude/agents/worker-1.md", ".claude/agents/worker-2.md", ".claude/agents/old.md"])
        self.assertEqual(check_team_agents(self.project), [])
        self.assertTrue((self.root / ".claude/agents/mine.md").is_file())
        self.assertFalse((self.root / ".claude/agents/api.md").exists())
        worker = (self.root / ".claude/agents/worker-1.md").read_text(encoding="utf-8")
        self.assertTrue(worker.startswith("---\nname: worker-1\ndescription: \"리드·작업자 팀의 작업자 칸."))
        self.assertIn("tools: Read, Grep, Glob, Edit, Write, Bash, Skill, WebSearch, WebFetch\n---\n\n<!--", worker)
        self.assertNotIn("model:", worker)
        self.assertIn("작업자 칸 `worker-1`", worker)
        self.assertIn("`knowledge/procedural/**`", worker)
        evaluator = (self.root / ".claude/agents/evaluator.md").read_text(encoding="utf-8")
        self.assertIn("tools: Read, Grep, Glob, Bash, Skill\nmodel: haiku\n", evaluator)
        (self.root / ".claude/agents/worker-1.md").write_text(worker + "고침\n", encoding="utf-8")
        self.assertEqual([p.message for p in check_team_agents(self.project)], ["설정에서 만든 역할 정의와 다름 (init --refresh-common으로 다시 만든다)"])

    def test_lead_writes_only_lead_paths(self) -> None:
        self.assertIsNone(self.check("Write", None, file_path=str(self.root / "knowledge/episodic/Board.md")))
        self.assertIn("리드는 리드 쓰기 범위", self.check("Edit", None, file_path=str(self.root / "src/api/a.py")))
        self.assertIsNone(self.check("Read", None, file_path=str(self.root / "src/api/a.py")))
        self.assertIsNone(self.check("Write", None, file_path="/tmp/outside.txt"))
        self.assertIsNone(self.check("Bash", None, command="git commit -m x"))

    def test_worker_scope(self) -> None:
        self.assertIsNone(self.check("Edit", "worker-1", file_path=str(self.root / "src/api/a.py")))
        self.assertIsNone(self.check("Write", "worker-1", file_path="src/api/new/b.py"))
        self.assertIn("api(worker-1)는 자기 범위", self.check("Write", "worker-1", file_path=str(self.root / "src/web/a.py")))
        self.assertIn("api(worker-1)는 자기 범위", self.check("Write", "worker-1", file_path="/tmp/x.py"))
        for path in ("knowledge/procedural/TaskRule.md", "knowledge/episodic/Board.md", "docs/a.md", "src/api/a.py", "CLAUDE.md", "AGENTS.md"):
            self.assertIsNone(self.check("Read", "worker-1", file_path=str(self.root / path)), path)
        self.assertIn("공통 읽기와 자기 범위", self.check("Read", "worker-1", file_path=str(self.root / "knowledge/episodic/Ongoing.md")))
        self.assertIsNone(self.check("Grep", "worker-1", pattern="x", path=str(self.root / "src/api")))
        self.assertIn("path로 범위를 정한다", self.check("Grep", "worker-1", pattern="x"))
        self.assertIsNotNone(self.check("Glob", "worker-1", pattern="*.py", path=str(self.root / "src")))
        self.assertIn("git commit", self.check("Bash", "worker-1", command="cd x && git -C . commit -m y"))
        self.assertIsNone(self.check("Bash", "worker-1", command="git status && git diff"))
        self.assertIsNone(self.check("Bash", "worker-1", command="python -m unittest"))

    def test_git_write_guard_blocks_extended_subcommands_and_path_prefixed_git(self) -> None:
        blocked = (
            "/usr/bin/git commit -m y",
            "cd x && /opt/homebrew/bin/git -C . push",
            "git restore src/api/a.py",
            "git clean -fd",
            "git cherry-pick abc123",
            "git revert abc123",
            "sh -c 'git commit -m y'",
            "git apply a.patch",
            "git am 0001.patch",
            "git mv a.py b.py",
            "git rm a.py",
            "git branch -d old",
            "git branch -D old",
            "git branch -m a b",
            "git branch -M a b",
            "git branch -f main",
            "git tag v1.0",
            "git tag -d v1.0",
            "git tag -a v1.0 -m msg",
        )
        for command in blocked:
            with self.subTest(blocked=command):
                self.assertIn("worker-1는 git", self.check("Bash", "worker-1", command=command))
        allowed = (
            "git status",
            "git diff",
            "git clean -nd",
            "sh -c 'git status'",
            "git log -n 5",
            "git branch",
            "git branch -a",
            "git branch --show-current",
            "git tag",
            "git tag -l",
            "git tag --list",
            "git tag && echo ok",
        )
        for command in allowed:
            with self.subTest(allowed=command):
                self.assertIsNone(self.check("Bash", "worker-1", command=command))

    def test_git_write_guard_blocks_writes_after_global_options(self) -> None:
        blocked = (
            ("commit", "git --no-pager commit -m x"),
            ("commit", 'git -c "user.name=a b" commit -m x'),
            ("commit", "git -c 'user.name=a b' commit -m x"),
            ("commit", "git -c user.name='a b' commit -m x"),
            ("commit", "git -P commit"),
            ("add", 'git -C "a b" add .'),
            ("add", r"git -C a\ b add ."),
            ("add", "git -C $(git rev-parse --show-toplevel) add ."),
            ("add", "git --no-optional-locks add a"),
            ("add", "git --literal-pathspecs add ."),
            ("add", 'git --git-dir "a b/.git" --work-tree=. add .'),
            ("push", "git --namespace=x push"),
            ("commit", "git --exec-path=/x commit"),
            ("commit", "git --config-env=a=b commit"),
            ("tag", "git --no-pager tag v1"),
            ("commit", "git \\\n  commit -m x"),
            ("commit", "git -C . \\\n  --no-pager \\\n  commit -m x"),
        )
        for name, command in blocked:
            with self.subTest(blocked=command):
                self.assertIn(f"git {name}", self.check("Bash", "worker-1", command=command) or "")
        allowed = (
            "git --no-pager log",
            "git --no-pager diff -- add",
            "git log --grep commit",
            'git -c "alias.x=a commit" status',
            'git -C "a add b" status',
            "git --help commit",
            "git --version\necho commit",
        )
        for command in allowed:
            with self.subTest(allowed=command):
                self.assertIsNone(self.check("Bash", "worker-1", command=command))

    def test_git_tag_and_branch_guard_allows_reading(self) -> None:
        allowed = (
            "git tag --contains HEAD",
            "git tag --no-contains HEAD",
            "git tag --sort=-creatordate",
            "git tag --sort -creatordate | head",
            "git tag -n",
            "git tag -n5",
            "git tag --points-at HEAD",
            "git tag --merged main",
            "git tag --no-merged main",
            "git tag --format='%(refname) %(objectname)'",
            "git tag --column",
            "git tag -v v1",
            "git tag --verify v1",
            "git tag -l 'v*'",
            "git tag --sort=refname --list 'v*'",
            "git tag 2>/dev/null",
            "git tag > out 2>&1",
            "git tag # 주석",
            "git tag\necho ok",
            "git tag --sort=refname\necho ok",
            "git branch\n-d",
            "git branch --contains HEAD",
            "git branch --merged main",
            "git branch --format='%(refname)'",
        )
        for command in allowed:
            with self.subTest(allowed=command):
                self.assertIsNone(self.check("Bash", "worker-1", command=command))
        blocked = (
            ("tag", "git tag -a v1 -m x"),
            ("tag", "git tag -f v1"),
            ("tag", "git tag -s v1"),
            ("tag", "git tag --delete v1"),
            ("tag", 'git tag "v1"'),
            ("tag", "git tag \\\n  v1"),
            ("tag", "git tag --sort=refname v1"),
            ("tag", "git tag --format='a b' -d v1"),
            ("tag", "git tag 2>/dev/null v1"),
            ("tag", "git tag -l; git tag v1"),
            ("commit", "git tag -l && git commit -m x"),
            ("commit", "git tag\ngit commit -m x"),
            ("branch", "git branch \\\n  -d old"),
        )
        for name, command in blocked:
            with self.subTest(blocked=command):
                self.assertIn(f"git {name}", self.check("Bash", "worker-1", command=command) or "")

    def test_symlink_escape_is_blocked(self) -> None:
        self.write("src/web/secret.py", "x = 1\n")
        (self.root / "src/api").mkdir(parents=True, exist_ok=True)
        in_repo = self.root / "src/api/sneak.py"
        in_repo.symlink_to(self.root / "src/web/secret.py")
        self.assertIn("자기 범위", self.check("Write", "worker-1", file_path=str(in_repo)))
        self.assertIn("공통 읽기와 자기 범위", self.check("Read", "worker-1", file_path=str(in_repo)))
        outside_dir = self.root.parent / f"{self.root.name}-outside"
        outside_dir.mkdir(exist_ok=True)
        self.addCleanup(lambda: outside_dir.rmdir() if outside_dir.is_dir() and not any(outside_dir.iterdir()) else None)
        escape = self.root / "src/api/escape"
        escape.symlink_to(outside_dir)
        self.assertIn("자기 범위", self.check("Write", "worker-1", file_path=str(escape / "new.py")))
        self.assertIn("평가자는 프로젝트 안만 읽는다", self.check("Read", "evaluator", file_path=str(escape / "new.py")))

    def test_slot_without_role_and_role_changes(self) -> None:
        self.assertIn("배정된 역할이 없어 쓰지 않는다", self.check("Write", "worker-2", file_path=str(self.root / "src/api/a.py")))
        self.assertIsNone(self.check("Read", "worker-2", file_path=str(self.root / "knowledge/procedural/TaskRule.md")))
        self.assertIn("공통 읽기만", self.check("Read", "worker-2", file_path=str(self.root / "src/api/a.py")))
        self.assertIn("git commit", self.check("Bash", "worker-2", command="git commit -m x"))
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace('read = ["docs/**"]\n', 'read = ["docs/**"]\n\n[team.roles.web]\npaths = ["src/web/**"]\n'), encoding="utf-8")
        self.project = load_project(self.root)
        self.assertIsNone(self.check("Write", "worker-2", file_path=str(self.root / "src/web/a.py")))
        self.assertIn("web(worker-2)는 자기 범위", self.check("Write", "worker-2", file_path=str(self.root / "src/api/a.py")))

    def test_evaluator_and_other_agents(self) -> None:
        self.assertIsNone(self.check("Read", "evaluator", file_path=str(self.root / "src/web/a.py")))
        self.assertIsNone(self.check("Grep", "evaluator", pattern="x"))
        self.assertIn("평가자는 프로젝트 안만 읽는다", self.check("Read", "evaluator", file_path="/etc/hosts"))
        self.assertIn("평가자는 아무것도 쓰지 않는다", self.check("Edit", "evaluator", file_path=str(self.root / "src/a.py")))
        self.assertIn("git push", self.check("Bash", "evaluator", command="git push"))
        self.assertIn("작업자 칸이 아닌 서브에이전트(Explore)", self.check("Write", "Explore", file_path=str(self.root / "a.md")))
        self.assertIsNone(self.check("Read", "Explore", file_path=str(self.root / "src/web/a.py")))
        self.assertIsNone(self.check("Write", "", file_path=str(self.root / "src/web/a.py")))

    def test_evaluator_reads_private_but_still_writes_nothing(self) -> None:
        self.write("private/contract.md", "x\n")
        self.assertIsNone(self.check("Read", "evaluator", file_path=str(self.root / "private/contract.md")))
        self.assertIsNone(self.check("Grep", "evaluator", pattern="x", path=str(self.root / "private")))
        self.assertIsNone(self.check("Glob", "evaluator", pattern="*", path=str(self.root / "private")))
        self.assertIn("평가자는 아무것도 쓰지 않는다", self.check("Write", "evaluator", file_path=str(self.root / "private/contract.md")))
        self.assertIn("평가자는 아무것도 쓰지 않는다", self.check("Edit", "evaluator", file_path=str(self.root / "private/contract.md")))
        for command in ("git commit -m x", "git add private/contract.md", "git stash"):
            self.assertIn("evaluator는 git", self.check("Bash", "evaluator", command=command))

    def test_off_team_and_command(self) -> None:
        event = {"tool_name": "Write", "tool_input": {"file_path": str(self.root / "src/web/a.py")}, "agent_id": "x", "agent_type": "worker-1", "cwd": str(self.root)}
        error = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(event))), redirect_stderr(error):
            self.assertEqual(team_guard_main([]), 2)
        self.assertIn("team-guard: api(worker-1)는 자기 범위", error.getvalue())
        with mock.patch.object(sys, "stdin", io.StringIO("{")):
            self.assertEqual(team_guard_main([]), 0)
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace("enabled = true", "enabled = false"), encoding="utf-8")
        self.assertIsNone(guard(load_project(self.root), event))
        self.assertEqual(write_team_agents(load_project(Path(self.root))), [])


def make_worktree(root: Path, name: str = "w1") -> Path:
    """Commit everything in a repository and add a linked worktree under .claude/worktrees/.

    @doc: knowledge/semantic/design/Team.md#165-테스트
    """
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-q", "--no-verify", "-m", "start"], check=True)
    worktree = root / ".claude/worktrees" / name
    subprocess.run([*git, "worktree", "add", "-q", "-b", f"worktree-{name}", str(worktree)], check=True, capture_output=True)
    return worktree


class WorktreeGuardTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Team.md#165-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("projinit.toml", '[projinit]\nagents = ["claude"]\n\n[team]\nenabled = true\nisolation = "worktree"\n\n[team.roles.api]\npaths = ["src/api/**"]\n')
        self.write("src/api/a.py", "x = 1\n")
        self.worktree = make_worktree(self.root)
        self.project = load_project(self.root)

    def check(self, tool: str, agent: str | None, path: Path, cwd: Path | None = None) -> str | None:
        event: dict = {"tool_name": tool, "tool_input": {"file_path": str(path)}, "cwd": str(cwd or self.root)}
        if agent is not None:
            event.update(agent_id="a1", agent_type=agent)
        return guard(self.project, event)

    def test_paths_in_a_worktree_are_judged_from_its_root(self) -> None:
        self.assertEqual(linked_worktrees(self.project), [self.worktree])
        self.assertEqual(locate(self.project, self.worktree / "src/api/a.py"), (self.worktree, "src/api/a.py"))
        self.assertIsNone(locate(self.project, self.root / "src/api/a.py"))
        self.assertIsNone(self.check("Edit", "worker-1", self.worktree / "src/api/a.py"))
        self.assertIsNone(self.check("Read", "worker-1", self.worktree / "projinit.toml"))
        self.assertIn("자기 범위", self.check("Write", "worker-1", self.worktree / "src/web/b.py"))
        self.assertIsNone(self.check("Edit", "worker-1", self.root / "src/api/a.py"))
        self.assertIsNone(self.check("Read", "evaluator", self.worktree / "src/web/b.py"))
        self.assertIn("리드는 리드 쓰기 범위", self.check("Write", None, self.worktree / "src/api/a.py"))

    def test_remembers_the_worktree_of_a_worker(self) -> None:
        self.assertIsNone(agent_worktree(self.project, {"agent_id": "a1", "cwd": str(self.root)}))
        self.check("Edit", "worker-1", self.worktree / "src/api/a.py")
        self.assertEqual(agent_worktree(self.project, {"agent_id": "a1", "cwd": str(self.root)}), self.worktree)
        self.assertEqual(agent_worktree(self.project, {"agent_id": "a2", "cwd": str(self.worktree / "src")}), self.worktree)
        self.check("Bash", "worker-2", self.root / "x", cwd=self.worktree)
        self.assertEqual(agent_worktree(self.project, {"agent_id": "a1"}), self.worktree)

    def test_no_isolation_keeps_the_project_root(self) -> None:
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace('isolation = "worktree"', 'isolation = "none"'), encoding="utf-8")
        self.project = load_project(self.root)
        self.assertIsNone(locate(self.project, self.worktree / "src/api/a.py"))
        self.assertIn("자기 범위", self.check("Edit", "worker-1", self.worktree / "src/api/a.py"))
        self.assertIsNone(agent_worktree(self.project, {"agent_id": "a1", "cwd": str(self.worktree)}))

    def test_worktree_symlink_escape_is_blocked(self) -> None:
        target = self.worktree / "src/web/b.py"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("y = 2\n", encoding="utf-8")
        link = self.worktree / "src/api/sneak.py"
        link.symlink_to(target)
        self.assertIn("자기 범위", self.check("Write", "worker-1", link))
        outside = self.worktree / "src/api/out.txt"
        outside.symlink_to(Path("/etc/hosts"))
        self.assertIn("자기 범위", self.check("Write", "worker-1", outside))
        self.assertIn("평가자는 프로젝트 안만 읽는다", self.check("Read", "evaluator", outside))
