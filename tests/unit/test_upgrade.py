"""Tests for the projinit upgrade command.

@doc: knowledge/semantic/design/Templates.md#10-갱신-명령
"""

import io
import json
import re
import shutil
import subprocess
import tempfile
import unittest.mock
from contextlib import redirect_stdout
from pathlib import Path

from tests.support import RepoTestCase
from projinit import lang
from projinit.config import load_config, load_project
from projinit.init import init_project, package_version, refresh_common
from projinit.upgrade import dry_run_note, main, next_step, set_version


class UpgradeTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Templates.md#10-갱신-명령"""

    _base: Path

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        holder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(holder.cleanup)
        base = Path(holder.name).resolve() / "base"
        base.mkdir()
        before_lang = lang._current
        try:
            init_project(base, "git@github.com:me/demo.git")
        finally:
            lang.use(before_lang)
        config = base / "projinit.toml"
        config.write_text(
            config.read_text(encoding="utf-8").replace(f'version = "{package_version()}"', 'version = "0.0.9"'),
            encoding="utf-8",
            newline="\n",
        )
        (base / "knowledge/procedural/CodeRule.md").write_text("이전 버전의 규칙\n", encoding="utf-8", newline="\n")
        # A project from before base copies: the common files are what that version wrote.
        shutil.rmtree(base / ".projinit")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null"]
        subprocess.run([*git, "add", "-A"], cwd=base, check=True)
        subprocess.run([*git, "commit", "-q", "-m", "M0-T1: 이전 버전"], cwd=base, check=True)
        cls._base = base

    def setUp(self) -> None:
        super().setUp()
        shutil.copytree(self._base, self.root, dirs_exist_ok=True, symlinks=True)

    def commit_all(self) -> None:
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null"]
        subprocess.run([*git, "add", "-A"], cwd=self.root, check=True)
        subprocess.run([*git, "commit", "-q", "-m", "M0-T1: 이전 버전"], cwd=self.root, check=True)

    def run_main(self, *extra: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), *extra])
        return code, output.getvalue()

    def test_moves_an_older_project_to_the_running_version(self) -> None:
        code, output = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertIn(f"upgrade: 0.0.9 → {package_version()}", output)
        self.assertIn("쓰기: knowledge/procedural/CodeRule.md", output)
        self.assertTrue(output.rstrip().endswith(next_step()))
        config = load_config(self.root)
        self.assertEqual((config.version, config.template_values), (package_version(), {"repository": "git@github.com:me/demo.git"}))
        self.assertNotEqual((self.root / "knowledge/procedural/CodeRule.md").read_text(encoding="utf-8"), "이전 버전의 규칙\n")

    def test_refuses_with_uncommitted_changes(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", "작업 중\n")
        code, output = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("upgrade: 커밋하지 않은 변경이 있다", output)
        self.assertEqual(load_config(self.root).version, "0.0.9")

    def test_refuses_when_a_command_is_set(self) -> None:
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace("[projinit]\n", '[projinit]\ncommand = "uv run projinit"\n'), encoding="utf-8")
        self.commit_all()
        code, output = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("실행 명령(projinit.command)이 있어", output)

    def test_set_version_keeps_other_lines(self) -> None:
        text = '# 설정\n[projinit]\nsource = "s"\nversion = "0.1.0"\n\n[check]\nversion = "x"\n'
        self.assertEqual(set_version(text, "0.2.0"), '# 설정\n[projinit]\nsource = "s"\nversion = "0.2.0"\n\n[check]\nversion = "x"\n')
        self.assertEqual(set_version('[projinit]\nsource = "s"\n', "0.2.0"), '[projinit]\nversion = "0.2.0"\nsource = "s"\n')

    def test_dry_run_changes_nothing_and_reports_what_the_upgrade_does(self) -> None:
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file() and ".git" not in path.parts}
        code, preview = self.run_main("--dry-run")
        self.assertEqual(code, 0, preview)
        self.assertIn("(미리 보기)", preview)
        self.assertTrue(preview.rstrip().endswith(dry_run_note()))
        after = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file() and ".git" not in path.parts}
        self.assertEqual(before, after)
        code, output = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertEqual(preview.splitlines()[1:-1], output.splitlines()[1:-1])

    def test_asks_to_approve_codex_hooks_only_when_their_command_changed(self) -> None:
        mark = "Trust all and continue"
        settings = self.root.joinpath("projinit.toml").read_text(encoding="utf-8")
        self.write("projinit.toml", settings.replace('agents = ["claude"]', 'agents = ["claude", "codex"]'))
        refresh_common(load_project(self.root))
        self.commit_all()
        with unittest.mock.patch("projinit.system.is_windows", return_value=False):
            for extra in (("--dry-run",), ()):
                code, output = self.run_main(*extra)
                self.assertEqual(code, 0, output)
                self.assertIn("쓰기: .codex/hooks.json", output)
                self.assertNotIn(mark, output)
        # The hooks of a version that wrote its number into the command.
        for relative in (".codex/hooks.json", ".projinit/base/.codex/hooks.json"):
            table = json.loads(self.root.joinpath(relative).read_text(encoding="utf-8"))
            for groups in table["hooks"].values():
                handler = groups[0]["hooks"][0]
                handler["command"] = handler.pop("commandWindows").replace(f"@v{package_version()} ", "@v0.0.9 ")
            self.write(relative, json.dumps(table, ensure_ascii=False, indent=2) + "\n")
        self.commit_all()
        for extra in (("--dry-run",), ()):
            code, output = self.run_main(*extra)
            self.assertEqual(code, 0, output)
            self.assertEqual(output.count(mark), 1, output)

    def test_adds_the_data_folder_line_once(self) -> None:
        for folder, line in (("localdata", "/localdata/"), ("var/app-data", "/var/app-data/")):
            with self.subTest(line=line):
                config = self.root / "projinit.toml"
                text = config.read_text(encoding="utf-8")
                if folder != "localdata":
                    text = text.replace("[paths]\n", f'[paths]\ndata = "{folder}"\n')
                config.write_text(text.replace(f'version = "{package_version()}"', 'version = "0.0.9"'), encoding="utf-8")
                self.write(".gitignore", "/private/\n")
                self.commit_all()
                code, output = self.run_main()
                self.assertEqual(code, 0, output)
                self.assertIn("쓰기: .gitignore", output)
                self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), f"/private/\n{line}\n")
                self.assertFalse((self.root / folder).exists())
                self.commit_all()
                config.write_text(config.read_text(encoding="utf-8").replace(f'version = "{package_version()}"', 'version = "0.0.9"'), encoding="utf-8")
                self.commit_all()
                code, output = self.run_main()
                self.assertEqual(code, 0, output)
                self.assertNotIn(".gitignore", output)
                self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8").splitlines().count(line), 1)
                self.commit_all()

    def test_turns_the_data_folder_off_when_git_tracks_files_in_it(self) -> None:
        from projinit.check_materials import check_data
        from projinit.config import load_project

        self.write(".gitignore", "/private/\n")
        self.write("localdata/sample.csv", "a,b\n")
        self.commit_all()
        code, output = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertIn('데이터 폴더(localdata/)에 이미 커밋된 파일이 있어 데이터 폴더를 껐다(projinit.toml의 [paths] data = ""). 쓰려면 paths.data에 다른 이름을 적는다.', output)
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "/private/\n")
        self.assertEqual(load_config(self.root).data, "")
        self.assertIn('[paths]\nknowledge = "knowledge"', (self.root / "projinit.toml").read_text(encoding="utf-8"))
        self.assertEqual(check_data(load_project(self.root)), [])

    def test_keeps_a_written_data_value_and_leaves_its_tracked_files(self) -> None:
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace("[paths]\n", '[paths]\ndata = "localdata"\n'), encoding="utf-8")
        self.write(".gitignore", "/private/\n")
        self.write("localdata/sample.csv", "a,b\n")
        self.commit_all()
        code, output = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertNotIn("데이터 폴더를 껐다", output)
        self.assertEqual(load_config(self.root).data, "localdata")
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "/private/\n")

    def test_tells_about_secret_like_files_without_moving_them(self) -> None:
        self.write("private/.env", "API_KEY=x\n")
        self.write("private/contract.pdf", "x\n")
        self.write("localdata/login.session", "x\n")
        code, output = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertIn("비밀값처럼 보이는 파일 2개: 에이전트가 읽으면 모델로 전송된다. 저장소 밖(사용자 설정 폴더나 비밀 보관소)으로 옮긴다.", output)
        self.assertIn("- private/.env", output)
        self.assertIn("- localdata/login.session", output)
        self.assertNotIn("contract.pdf", output)
        self.assertTrue((self.root / "private/.env").is_file())
        self.assertTrue((self.root / "localdata/login.session").is_file())

    def test_dry_run_works_with_uncommitted_changes(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", "작업 중\n")
        code, output = self.run_main("--dry-run")
        self.assertEqual(code, 0, output)
        self.assertIn("쓰기: knowledge/procedural/CodeRule.md", output)
        self.assertEqual(load_config(self.root).version, "0.0.9")


class MultiVersionTest(RepoTestCase):
    """Skip several versions while the user keeps changing a common rule.

    @doc: knowledge/semantic/design/Upgrade.md#5-갱신-계획
    """

    _RULE = "knowledge/procedural/TaskRule.md"

    def git(self, *args: str) -> None:
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null"]
        subprocess.run([*git, *args], cwd=self.root, check=True, capture_output=True)

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def release(self, version: str, change=None):
        """Patch in a ProjInit release whose rule template is changed by change(text)."""
        import projinit.check_template
        import projinit.managed
        from projinit.template import render_common

        def rendered(relative, config, values):
            text = render_common(relative, config, values)
            return change(text) if change and relative == self._RULE else text

        patches = [
            unittest.mock.patch.object(projinit.managed, "render_common", rendered),
            unittest.mock.patch.object(projinit.check_template, "render_common", rendered),
            unittest.mock.patch("projinit.upgrade.package_version", return_value=version),
            unittest.mock.patch("projinit.check_template.package_version", return_value=version),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def problems(self) -> list[str]:
        from projinit.check_template import check_common_files, check_version, package_version
        from projinit.config import load_project

        project = load_project(self.root)
        return [problem.message for problem in check_common_files(project) + check_version(project, package_version())]

    def upgrade(self) -> str:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root)])
        self.assertEqual(code, 0, output.getvalue())
        return output.getvalue()

    def test_user_rule_survives_three_versions_and_a_conflict_is_asked(self) -> None:
        # 0.4.0: the docs/ layout, before base copies.
        init_project(self.root, None)
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace('knowledge = "knowledge"', 'docs = "docs"').replace(f'version = "{package_version()}"', 'version = "0.4.0"'), encoding="utf-8")
        (self.root / "knowledge").rename(self.root / "old")
        (self.root / "docs").mkdir()
        for path in sorted((self.root / "old").rglob("*.md")):
            (self.root / "docs" / path.name).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
        subprocess.run(["rm", "-rf", str(self.root / "old"), str(self.root / ".projinit")], check=True)
        self.commit("M0-T1: 0.4.0")
        # First upgrade: layout migration, base copies, no questions.
        self.release("0.8.0")
        output = self.upgrade()
        self.assertIn("이전: knowledge-layout", output)
        self.assertNotIn("질문", output)
        self.assertEqual(self.problems(), [])
        self.commit("I1: 0.8.0")
        # The user adds a project rule to a common document.
        rule = self.root / self._RULE
        rule.write_text(rule.read_text(encoding="utf-8") + "\n프로젝트 규칙: 배포 전에 스테이징에서 확인한다.\n", encoding="utf-8")
        self.assertEqual(self.problems(), [])
        self.commit("I2: 프로젝트 규칙")
        # 0.9.0 changes the first line: merged cleanly with the user's rule.
        first = rule.read_text(encoding="utf-8").splitlines()[0]
        self.release("0.9.0", lambda text: text.replace(first, first + " (0.9)", 1))
        self.assertIn(f"병합: {self._RULE}", self.upgrade())
        text = rule.read_text(encoding="utf-8")
        self.assertIn(first + " (0.9)", text)
        self.assertIn("프로젝트 규칙: 배포 전에", text)
        self.assertEqual(self.problems(), [])
        self.commit("I3: 0.9.0")
        # The user rewrites that first line; 1.0.0 changes it too: a conflict is asked, not decided.
        rule.write_text(text.replace(first + " (0.9)", "# 우리 작업 규칙", 1), encoding="utf-8")
        self.commit("I4: 제목")
        self.release("1.0.0", lambda text: text.replace(first, first + " (1.0)", 1))
        self.assertIn(f"질문: {self._RULE}", self.upgrade())
        self.assertIn("<<<<<<< 프로젝트", rule.read_text(encoding="utf-8"))
        self.assertTrue(any("충돌 표시" in message for message in self.problems()))
        self.assertTrue(any("갱신 질문이 남아 있음" in message for message in self.problems()))
        # The user's answer: keep their title. The agent resolves and removes the question.
        resolved = re.sub(r"<<<<<<< 프로젝트\n(.*?)\n=======\n.*?\n>>>>>>> 새 템플릿\n", r"\1\n", rule.read_text(encoding="utf-8"), flags=re.S)
        rule.write_text(resolved, encoding="utf-8")
        questions = self.root / ".projinit/questions.md"
        questions.write_text("\n".join(line for line in questions.read_text(encoding="utf-8").splitlines() if not line.startswith("- `")) + "\n", encoding="utf-8")
        self.assertEqual(self.problems(), [])
        self.assertTrue(rule.read_text(encoding="utf-8").startswith("# 우리 작업 규칙"))
        self.assertIn("프로젝트 규칙: 배포 전에", rule.read_text(encoding="utf-8"))
