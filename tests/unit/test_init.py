"""Tests for the projinit init command.

@doc: knowledge/semantic/design/Templates.md#9-초기화-명령
"""

import io
import os
import subprocess
import unittest.mock
from contextlib import redirect_stdout

from tests.support import RepoTestCase
from projinit.run_checks import run_all
from projinit.config import load_config, load_project
from projinit import lang
from projinit.init import DATA_OFF, FileAction, codex_approval_notes, codex_commands, codex_start_hint, data_off_notes, ensure_ignored, init_project, main, package_version, refresh_common, repository_url, start_hint
from projinit.config import Config
from projinit.lang import ko
from projinit.template import COMMON_FILES, EXECUTABLE_FILES, INITIAL_FILES, common_files

NO_REPOSITORY = ko.WORDS.not_yet


class InitTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Templates.md#9-초기화-명령"""

    def run_main(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root), *args])
        return code, output.getvalue()

    def test_initializes_an_empty_folder(self) -> None:
        target = self.root / "new"
        created = init_project(target, "git@github.com:me/demo.git")
        self.assertEqual(created, list(common_files(Config()) + INITIAL_FILES) + [".gitignore"])
        self.assertEqual(load_config(target).agents, ("claude",))
        self.assertEqual((target / ".gitignore").read_text(encoding="utf-8"), "/private/\n/localdata/\n")
        self.assertTrue((target / ".git").is_dir())
        config = load_config(target)
        self.assertEqual((config.version, config.template_values), (package_version(), {"repository": "git@github.com:me/demo.git"}))
        hooks_path = subprocess.run(["git", "config", "core.hooksPath"], cwd=target, capture_output=True, encoding="utf-8")
        self.assertEqual(hooks_path.stdout.strip(), ".githooks")
        for relative in EXECUTABLE_FILES:
            self.assertTrue(os.access(target / relative, os.X_OK), relative)
        results = run_all(load_project(target))
        self.assertEqual([(r.name, r.returncode) for r in results if r.returncode], [], [r.output for r in results])

    def test_initializes_for_codex(self) -> None:
        code, output = self.run_main("--agent", "codex", "--agent", "claude")
        self.assertEqual(code, 0, output)
        self.assertEqual(load_config(self.root).agents, ("claude", "codex"))
        for relative in ("AGENTS.md", ".agents/skills/start/SKILL.md", ".claude/settings.json"):
            self.assertTrue((self.root / relative).is_file(), relative)
        self.assertEqual(output.splitlines()[-2:], [start_hint(), codex_start_hint()])
        results = run_all(load_project(self.root))
        self.assertEqual([(r.name, r.returncode) for r in results if r.returncode], [], [r.output for r in results])

    def test_codex_only_project_has_no_claude_files(self) -> None:
        code, output = self.run_main("--agent", "codex")
        self.assertEqual(code, 0, output)
        self.assertFalse((self.root / ".claude").exists())
        self.assertFalse((self.root / "CLAUDE.md").exists())
        self.assertTrue((self.root / "AGENTS.md").is_file())
        self.assertEqual(output.splitlines()[-1], codex_start_hint())

    def test_hooks_folder_is_pinned_to_lf_in_new_and_older_projects(self) -> None:
        self.run_main()
        attributes = self.root / ".githooks/.gitattributes"
        self.assertEqual(attributes.read_bytes(), b"* text eol=lf\n")
        attributes.unlink()
        (self.root / ".projinit/base/.githooks/.gitattributes").unlink()
        self.assertEqual(refresh_common(load_project(self.root)), [".githooks/.gitattributes"])
        shown = subprocess.run(["git", "check-attr", "eol", ".githooks/pre-commit"], cwd=self.root, capture_output=True, encoding="utf-8")
        self.assertEqual(shown.stdout, ".githooks/pre-commit: eol: lf\n")

    def test_refresh_common_with_agents_writes_the_setting_and_adds_the_files(self) -> None:
        self.run_main()
        code, output = self.run_main("--refresh-common", "--agent", "codex", "--agent", "claude")
        self.assertEqual(code, 0, output)
        self.assertEqual(load_config(self.root).agents, ("claude", "codex"))
        self.assertTrue(self.root.joinpath(".agents/skills/guide/SKILL.md").is_file())
        self.assertIn("쓰기: .agents/skills/start/SKILL.md", output)

    def edit_codex_hooks(self, old: str, new: str) -> None:
        """Change the hooks file and its base copy, as another version would have written them."""
        for relative in (".codex/hooks.json", ".projinit/base/.codex/hooks.json"):
            text = self.root.joinpath(relative).read_text(encoding="utf-8")
            self.assertIn(old, text)
            self.write(relative, text.replace(old, new))

    def test_refresh_common_asks_to_approve_codex_hooks_only_when_their_command_changed(self) -> None:
        mark = "Trust all and continue"
        self.run_main("--agent", "claude")
        self.assertNotIn(mark, self.run_main("--refresh-common")[1])
        _, output = self.run_main("--refresh-common", "--agent", "codex", "--agent", "claude")
        self.assertEqual(output.count(mark), 1)
        # Codex on macOS and Linux does not run the Windows command, so a change there needs no approval.
        self.edit_codex_hooks(f"@v{package_version()} ", "@v0.0.9 ")
        with unittest.mock.patch("projinit.system.is_windows", return_value=False):
            for extra in (("--dry-run",), ()):
                _, output = self.run_main("--refresh-common", *extra)
                self.assertIn("쓰기: .codex/hooks.json", output)
                self.assertNotIn(mark, output)
        self.edit_codex_hooks("uvx --from", "uvx -q --from")
        for extra in (("--dry-run",), ()):
            _, output = self.run_main("--refresh-common", *extra)
            self.assertEqual(output.count(mark), 1, output)
        self.assertNotIn(mark, self.run_main("--refresh-common")[1])

    def test_codex_approval_follows_the_command_of_this_computer(self) -> None:
        self.assertEqual((codex_commands(self.root), codex_approval_notes(self.root, ["old"])), ([], []))
        self.run_main("--agent", "codex")
        text = self.root.joinpath(".codex/hooks.json").read_text(encoding="utf-8")
        for windows, count in ((False, 0), (True, 1)):
            with self.subTest(windows=windows), unittest.mock.patch("projinit.system.is_windows", return_value=windows):
                self.write(".codex/hooks.json", text)
                before = codex_commands(self.root)
                self.assertEqual(len(before), 3)
                self.write(".codex/hooks.json", text.replace(f"@v{package_version()} ", "@v0.0.9 "))
                self.assertEqual(len(codex_approval_notes(self.root, before)), count)
        self.write(".codex/hooks.json", "{broken")
        self.assertEqual(codex_commands(self.root), [])

    def test_codex_hints_tell_how_to_approve_in_both_languages(self) -> None:
        self.run_main("--agent", "codex")
        for language in lang.LANGUAGES:
            with lang.using(language):
                for text in (codex_start_hint(), *codex_approval_notes(self.root, [])):
                    with self.subTest(language=language, text=text):
                        self.assertIn(" /hooks", text)
                        self.assertIn("Trust all and continue", text)

    def test_refresh_common_with_agents_refuses_a_dry_run(self) -> None:
        self.run_main("--team")
        before = self.root.joinpath("projinit.toml").read_text(encoding="utf-8")
        code, output = self.run_main("--refresh-common", "--dry-run", "--agent", "codex")
        self.assertEqual(code, 1)
        self.assertIn("--dry-run과 함께 쓰지 않는다", output)
        self.assertEqual(self.root.joinpath("projinit.toml").read_text(encoding="utf-8"), before)

    def test_refresh_common_adds_the_files_of_a_newly_enabled_agent(self) -> None:
        self.run_main()
        self.write("projinit.toml", self.root.joinpath("projinit.toml").read_text(encoding="utf-8").replace('agents = ["claude"]', 'agents = ["claude", "codex"]'))
        changed = refresh_common(load_project(self.root))
        self.assertEqual(
            changed,
            [
                ".codex/hooks.json",
                ".agents/skills/start/SKILL.md",
                ".agents/skills/start/agents/openai.yaml",
                ".agents/skills/workflow/SKILL.md",
                ".agents/skills/review/SKILL.md",
                ".agents/skills/facts/SKILL.md",
                ".agents/skills/events/SKILL.md",
                ".agents/skills/recall/SKILL.md",
                ".agents/skills/team-setup/SKILL.md",
                ".agents/skills/feedback/SKILL.md",
                ".agents/skills/guide/SKILL.md",
            ],
        )

    def test_initializing_keeps_an_existing_gitignore(self) -> None:
        self.write(".gitignore", "node_modules/\n.env")
        code, output = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertIn("만듦: .gitignore", output)
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "node_modules/\n.env\n/private/\n/localdata/\n")

    def test_ensure_ignored(self) -> None:
        self.write("projinit.toml", "")
        self.assertTrue(ensure_ignored(load_project(self.root)))
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "/private/\n/localdata/\n")
        self.assertFalse(ensure_ignored(load_project(self.root)))
        for line in ("private/", "/private", "private", "  /private/  "):
            self.write(".gitignore", f"a\n{line}\nlocaldata/\n")
            self.assertFalse(ensure_ignored(load_project(self.root)), line)
        self.write("projinit.toml", '[paths]\nprivate = "secret-docs/"\n')
        self.write(".gitignore", "a\n/private/\n/localdata/\n")
        self.assertTrue(ensure_ignored(load_project(self.root)))
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "a\n/private/\n/localdata/\n/secret-docs/\n")

    def test_ensure_ignored_adds_the_worktree_folder_of_an_isolated_team(self) -> None:
        for agents, team, added in (
            ("claude", 'enabled = true\nisolation = "worktree"\n', True),
            ("claude", 'enabled = true\nisolation = "none"\n', False),
            ("claude", 'enabled = false\nisolation = "worktree"\n', False),
            ("antigravity", 'enabled = true\nisolation = "worktree"\n', False),
        ):
            with self.subTest(agents=agents, team=team):
                self.write("projinit.toml", f'[projinit]\nagents = ["{agents}"]\n[team]\n{team}')
                self.write(".gitignore", "/private/\n/localdata/\n")
                self.assertEqual(ensure_ignored(load_project(self.root)), added)
                self.assertEqual("/.claude/worktrees/\n" in (self.root / ".gitignore").read_text(encoding="utf-8"), added)

    def test_ensure_ignored_adds_the_data_folder_once(self) -> None:
        for folder, line in (("", "/localdata/"), ('[paths]\ndata = "var/app-data/"\n', "/var/app-data/")):
            with self.subTest(line=line):
                self.write("projinit.toml", folder)
                self.write(".gitignore", "dist/\n/private/")
                self.assertTrue(ensure_ignored(load_project(self.root)))
                self.assertFalse(ensure_ignored(load_project(self.root)))
                text = (self.root / ".gitignore").read_text(encoding="utf-8")
                self.assertEqual(text, f"dist/\n/private/\n{line}\n")
                self.assertFalse((self.root / line.strip("/")).exists())
        target = self.root / "new"
        init_project(target, None)
        self.assertEqual((target / ".gitignore").read_text(encoding="utf-8"), "/private/\n/localdata/\n")
        config = target / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace("[paths]\n", '[paths]\ndata = "var/app-data"\n'), encoding="utf-8")
        self.assertIn(".gitignore", refresh_common(load_project(target)))
        self.assertNotIn(".gitignore", refresh_common(load_project(target)))
        self.assertEqual((target / ".gitignore").read_text(encoding="utf-8"), "/private/\n/localdata/\n/var/app-data/\n")

    def test_refresh_common_turns_the_data_folder_off_when_git_tracks_files_in_it(self) -> None:
        self.run_main()
        self.write(".gitignore", "/private/\n")
        self.write("localdata/sample.csv", "a,b\n")
        subprocess.run(["git", "add", "localdata/sample.csv"], cwd=self.root, check=True)
        code, output = self.run_main("--refresh-common")
        self.assertEqual(code, 0, output)
        self.assertIn("데이터 폴더 끔: projinit.toml", output)
        self.assertIn("데이터 폴더(localdata/)에 이미 커밋된 파일이 있어 데이터 폴더를 껐다", output)
        self.assertEqual(load_project(self.root).config.data, "")
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "/private/\n")
        code, output = self.run_main("--refresh-common")
        self.assertNotIn("데이터 폴더", output)
        with lang.using("en"):
            self.assertEqual(data_off_notes([FileAction(DATA_OFF, "projinit.toml")])[0][:41], "The data folder (localdata/) already has ")

    def test_refresh_common_adds_a_missing_gitignore_line(self) -> None:
        self.run_main()
        self.write(".gitignore", "dist/\n")
        self.assertEqual(refresh_common(load_project(self.root)), [".gitignore"])
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "dist/\n/private/\n/localdata/\n")

    def test_repository_comes_from_argument_then_origin(self) -> None:
        self.assertEqual(repository_url(self.root, None), NO_REPOSITORY)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "remote", "add", "origin", "git@example.com:o.git"], cwd=self.root, check=True)
        self.assertEqual(repository_url(self.root, None), "git@example.com:o.git")
        self.assertEqual(repository_url(self.root, "given"), "given")

    def test_refuses_when_a_file_exists_and_writes_nothing(self) -> None:
        self.write("knowledge/index.md", "# 내 인덱스\n")
        code, output = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("init: 이미 있는 파일이 있어 초기화하지 않음: knowledge/index.md", output)
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertEqual((self.root / "knowledge/index.md").read_text(encoding="utf-8"), "# 내 인덱스\n")

    def test_refresh_common_restores_missing_files_and_keeps_user_changes(self) -> None:
        code, output = self.run_main()
        self.assertEqual((code, output.splitlines()[-1]), (0, start_hint()))
        self.write("knowledge/procedural/CodeRule.md", "손으로 고침\n")
        (self.root / ".githooks/pre-commit").unlink()
        self.write("knowledge/prospective/Roadmap.md", self.root.joinpath("knowledge/prospective/Roadmap.md").read_text(encoding="utf-8") + "- [ ] M0-T2 더함\n")
        self.assertEqual(refresh_common(load_project(self.root)), [".githooks/pre-commit"])
        self.assertEqual((self.root / "knowledge/procedural/CodeRule.md").read_text(encoding="utf-8"), "손으로 고침\n")
        self.assertIn("M0-T2 더함", (self.root / "knowledge/prospective/Roadmap.md").read_text(encoding="utf-8"))
        self.assertTrue((self.root / ".claude/skills/start/SKILL.md").is_file())

    def test_refresh_common_removes_retired_command_files_and_their_empty_folder(self) -> None:
        self.assertEqual(self.run_main()[0], 0)
        old = "---\ndescription: 옛 명령\n---\n"
        self.write(".claude/commands/start.md", old)
        self.write(".projinit/base/.claude/commands/start.md", old)
        self.assertIn(".claude/commands/start.md", refresh_common(load_project(self.root)))
        self.assertFalse((self.root / ".claude/commands").exists())
        self.assertTrue((self.root / ".claude/skills").is_dir())
        code, output = self.run_main("--refresh-common")
        self.assertEqual((code, output.splitlines()[-1]), (0, "init: 공통 문서 0개를 다시 씀"))

    def test_refresh_common_dry_run_reports_without_writing(self) -> None:
        self.assertEqual(self.run_main()[0], 0)
        (self.root / "knowledge/procedural/CodeRule.md").unlink()
        code, output = self.run_main("--refresh-common", "--dry-run")
        self.assertEqual(code, 0, output)
        self.assertIn("쓰기: knowledge/procedural/CodeRule.md", output)
        self.assertIn("미리 보기", output.splitlines()[-1])
        self.assertFalse((self.root / "knowledge/procedural/CodeRule.md").exists())
