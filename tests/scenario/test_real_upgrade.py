"""Upgrade a project through real ProjInit release tags and the work tree, keeping the user's changes.

Needs the network, git and uvx, so it runs only with PROJINIT_REAL_UPGRADE=1 (a check before a release):

    PROJINIT_REAL_UPGRADE=1 uv run python -m unittest tests.scenario.test_real_upgrade -v

@doc: knowledge/semantic/design/Checkers.md#51-시나리오-테스트
@doc: knowledge/semantic/design/Upgrade.md#13-실제-릴리스로-갱신-확인
"""

import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# @doc: knowledge/semantic/design/Upgrade.md#13-실제-릴리스로-갱신-확인
REAL_UPGRADE_ENV = "PROJINIT_REAL_UPGRADE"
# @doc: knowledge/semantic/design/Upgrade.md#13-실제-릴리스로-갱신-확인
SOURCE = "git+https://github.com/qazcdesnu/ProjInit"
# @doc: knowledge/semantic/design/Upgrade.md#13-실제-릴리스로-갱신-확인
TAGS = ("v0.6.6", "v0.10.0", "v0.15.0")

_WORK_TREE = f"{shlex.quote(sys.executable)} -m projinit.cli"
# A rule whose template changes in every tag, and one of its lines that no tag touches nearby,
# so the first upgrade asks (no base copy yet) and the next one merges.
_RULE = "knowledge/procedural/TaskRule.md"
_RULE_LINE = "- 기존 태스크 사이에 할 일이 생기면 그 마일스톤의 다음 번호를 붙여 맨 뒤에 추가한다. 번호를 다시 매기지 않는다."
_RULE_USER = _RULE_LINE + " 이 프로젝트는 태스크를 지우지 않고 취소로 적는다."
_USER_DOC = "knowledge/prospective/Roadmap.md"
_USER_LINE = "- [ ] M0-T1 제품 비전과 첫 로드맵 작성\n"
_USER_ADDED = "- [ ] M0-T2 사용자가 더한 작업\n"
_QUESTIONS = ".projinit/questions.md"
_BASE = ".projinit/base"


def _projinit(tag: str) -> list[str]:
    return ["uvx", "--from", f"{SOURCE}@{tag}", "projinit"]


@unittest.skipUnless(os.environ.get(REAL_UPGRADE_ENV) == "1", f"{REAL_UPGRADE_ENV}=1일 때만 돈다(네트워크와 uvx가 필요하다)")
class RealUpgradeTest(unittest.TestCase):
    """v0.6.6으로 만들고 사용자가 고친 프로젝트를 실제 태그와 작업 트리로 차례로 올린다.

    @doc: knowledge/semantic/design/Upgrade.md#13-실제-릴리스로-갱신-확인
    """

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory(prefix="projinit-real-upgrade-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve() / "project"
        self.root.mkdir()
        self.steps: list[str] = []

    def run_in(self, command: list[str], check: bool = True) -> tuple[int, str]:
        env = {key: value for key, value in os.environ.items() if not key.startswith(("PROJINIT_", "CLAUDE", "GIT_"))}
        done = subprocess.run(command, cwd=self.root, capture_output=True, encoding="utf-8", env=env)
        output = done.stdout + done.stderr
        if check:
            self.assertEqual(done.returncode, 0, f"{shlex.join(command)}\n{output}")
        return done.returncode, output

    def git(self, *args: str) -> str:
        return self.run_in(["git", *args])[1]

    def commit(self, message: str) -> None:
        # The tag's own hooks would run the same checks; check() runs them once, visibly.
        if Path(self.git("rev-parse", "--show-toplevel").strip()).resolve() != self.root:
            raise AssertionError(f"{self.root} is not the root of its own repository")
        self.git("add", "-A")
        if not self.git("status", "--porcelain").strip():
            return  # an upgrade to the same version may write nothing new
        self.git("-c", "core.hooksPath=/dev/null", "commit", "-q", "--no-verify", "-m", message)

    def read(self, relative: str) -> str:
        return (self.root / relative).read_text(encoding="utf-8")

    def write(self, relative: str, text: str) -> None:
        (self.root / relative).write_text(text, encoding="utf-8", newline="\n")

    def questions(self) -> list[str]:
        path = self.root / _QUESTIONS
        return [line for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("- `")] if path.is_file() else []

    def answer_merge(self, relative: str, old: str, new: str) -> None:
        """Answer the question of one file with "merge both", as TaskRule 4.9 has the agent do.

        The new template is the base copy the upgrade just wrote; the user's change goes back on top of it.
        """
        template = self.read(f"{_BASE}/{relative}")
        self.assertIn(old, template)
        self.write(relative, template.replace(old, new, 1))
        path = self.root / _QUESTIONS
        kept = [line for line in path.read_text(encoding="utf-8").splitlines() if not line.startswith(f"- `{relative}`")]
        if any(line.startswith("- `") for line in kept):
            self.write(_QUESTIONS, "\n".join(kept) + "\n")
        else:
            path.unlink()

    def step(self, name: str, command: list[str]) -> str:
        """Run an upgrade, then the check of the same version, and keep a line for the summary."""
        _, upgraded = self.run_in([*command, "upgrade"])
        questions = self.questions()
        self.steps.append(f"[{name}] upgrade:\n{upgraded.rstrip()}")
        return upgraded if not questions else upgraded + "\n" + "\n".join(questions)

    def check(self, name: str, command: list[str]) -> None:
        code, output = self.run_in([*command, "check"], check=False)
        self.steps.append(f"[{name}] check (종료 코드 {code}):\n{output.rstrip()}")
        self.assertEqual(code, 0, output)

    def assert_user_changes(self) -> None:
        self.assertIn(_RULE_USER, self.read(_RULE))
        self.assertIn(_USER_LINE + _USER_ADDED, self.read(_USER_DOC))

    def test_user_changes_survive_the_release_tags_and_the_work_tree(self) -> None:
        try:
            self._run_through_the_versions()
        finally:
            print("\n\n".join(self.steps), file=sys.stderr)

    def _run_through_the_versions(self) -> None:
        for args in (("init", "-q", "-b", "main"), ("config", "user.name", "t"), ("config", "user.email", "t@t")):
            self.git(*args)
        first, *later = TAGS
        self.run_in([*_projinit(first), "init"])
        self.commit("M0-T1: ProjInit 초기화")
        self.check(first, _projinit(first))

        # The user changes a line of a common rule and a user document.
        self.write(_RULE, self.read(_RULE).replace(_RULE_LINE, _RULE_USER, 1))
        self.write(_USER_DOC, self.read(_USER_DOC).replace(_USER_LINE, _USER_LINE + _USER_ADDED, 1))
        self.commit("M0-T1: 사용자 규칙과 작업")

        steps = [(tag, _projinit(tag)) for tag in later] + [("작업 트리", shlex.split(_WORK_TREE))]
        for name, command in steps:
            upgraded = self.step(name, command)
            asked = [line for line in self.questions() if line.startswith(f"- `{_RULE}`")]
            if asked:
                # No base copy before 0.8: the edited rule cannot be told from ProjInit's, so it is asked, not overwritten.
                self.assertIn(_RULE_USER, self.read(_RULE), upgraded)
                self.answer_merge(_RULE, _RULE_LINE, _RULE_USER)
            self.assertEqual(self.questions(), [], upgraded)
            self.assert_user_changes()
            self.commit(f"M0-T1: ProjInit {name} 갱신")
            self.check(name, command)


if __name__ == "__main__":
    unittest.main()
