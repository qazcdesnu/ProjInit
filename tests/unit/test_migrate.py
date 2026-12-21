"""Tests for moving a project from the docs/ layout to the knowledge/ layout.

@doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관
"""

import io
import subprocess
from contextlib import redirect_stdout
from pathlib import Path

from tests.support import RepoTestCase
from projinit.config import load_config
from projinit.init import init_project, package_version
from projinit.migrate import (
    find_old_paths,
    migrate,
    needs_migration,
    new_doc_path,
    old_doc_path,
    rewrite_links,
    rewrite_plain_paths,
    rewrite_pointers,
)
from projinit.upgrade import main as upgrade_main


class PathTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관"""

    def test_new_doc_path_sorts_documents_by_kind(self) -> None:
        cases = {
            "index.md": "index.md",
            "CodeRule.md": "procedural/CodeRule.md",
            "Roadmap.md": "prospective/Roadmap.md",
            "ReviewQueue.md": "prospective/ReviewQueue.md",
            "Done-M3.md": "episodic/Done-M3.md",
            "AutonomousRunLog.md": "episodic/AutonomousRunLog.md",
            "design/Feature.md": "semantic/design/Feature.md",
            "Legacy.md": "semantic/Legacy.md",
        }
        for old, new in cases.items():
            self.assertEqual(new_doc_path(old), new, old)

    def test_old_doc_path_reverses_the_move(self) -> None:
        self.assertEqual(old_doc_path("knowledge/procedural/CodeRule.md"), "docs/CodeRule.md")
        self.assertEqual(old_doc_path("knowledge/semantic/design/Feature.md"), "docs/design/Feature.md")
        self.assertEqual(old_doc_path("knowledge/index.md"), "docs/index.md")
        self.assertIsNone(old_doc_path("src/app.py"))

    def test_rewrite_links_recomputes_relative_targets(self) -> None:
        old_dir, new_dir = self.root / "docs", self.root / "knowledge"

        def mapping(path: Path) -> Path:
            if not path.is_relative_to(old_dir):
                return path
            return new_dir / new_doc_path(path.relative_to(old_dir).as_posix())

        text = (
            "[규칙](../CodeRule.md#1-a) [밖](https://x.y) [앵커](#here) [코드](../../src/app.py#run) "
            '[선택](../Reference.md "선택") `[인라인](Roadmap.md)`\n```\n[펜스](Roadmap.md)\n```\n'
        )
        fixed = rewrite_links(text, old_dir / "design/Feature.md", new_dir / "semantic/design/Feature.md", mapping)
        self.assertEqual(
            fixed,
            "[규칙](../../procedural/CodeRule.md#1-a) [밖](https://x.y) [앵커](#here) [코드](../../../src/app.py#run) "
            '[선택](../Reference.md "선택") `[인라인](Roadmap.md)`\n```\n[펜스](Roadmap.md)\n```\n',
        )

    def test_rewrite_pointers_moves_doc_pointers(self) -> None:
        text = "# @doc: docs/design/Feature.md#1-기능\n# @doc: docs/CodeRule.md\n# docs/Roadmap.md\n"
        self.assertEqual(
            rewrite_pointers(text),
            "# @doc: knowledge/semantic/design/Feature.md#1-기능\n# @doc: knowledge/procedural/CodeRule.md\n# docs/Roadmap.md\n",
        )

    def test_rewrite_plain_paths_moves_paths_outside_links(self) -> None:
        text = "# 형식은 docs/VerificationTools.md 11절과 docs/design/Feature.md에 있다. src/docs/a.md는 그대로.\n"
        self.assertEqual(
            rewrite_plain_paths(text),
            "# 형식은 knowledge/procedural/VerificationTools.md 11절과 knowledge/semantic/design/Feature.md에 있다. src/docs/a.md는 그대로.\n",
        )


class MigrateTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관"""

    def setUp(self) -> None:
        super().setUp()
        self.write("projinit.toml", '[paths]\ndocs = "docs"\ncode_roots = ["src"]\n')
        self.write("AGENTS.md", "# C\n\n- [인덱스](docs/index.md)를 읽는다.\n")
        self.write("docs/index.md", "# I\n\n[로드맵](Roadmap.md) [설계](design/Feature.md)\n")
        self.write("docs/Roadmap.md", "# R\n\n[인덱스](index.md)\n")
        self.write("docs/design/Feature.md", "# F\n\n[인덱스](../index.md) [앱](../../src/app.py)\n")
        self.write("docs/img/a.png", "png")
        self.write("src/app.py", '"""A.\n\n@doc: docs/design/Feature.md\n"""\n')

    def test_copy_keeps_the_old_folder(self) -> None:
        migrate(self.root, "copy")
        self.assertTrue((self.root / "docs/Roadmap.md").is_file())
        self.assertEqual((self.root / "knowledge/prospective/Roadmap.md").read_text(encoding="utf-8"), "# R\n\n[인덱스](../index.md)\n")
        self.assertEqual(
            (self.root / "knowledge/semantic/design/Feature.md").read_text(encoding="utf-8"),
            "# F\n\n[인덱스](../../index.md) [앱](../../../src/app.py)\n",
        )
        self.assertEqual(
            (self.root / "knowledge/index.md").read_text(encoding="utf-8"),
            "# I\n\n[로드맵](prospective/Roadmap.md) [설계](semantic/design/Feature.md)\n",
        )
        self.assertEqual((self.root / "knowledge/semantic/img/a.png").read_text(encoding="utf-8"), "png")
        self.assertIn("[인덱스](knowledge/index.md)", (self.root / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertIn("@doc: knowledge/semantic/design/Feature.md", (self.root / "src/app.py").read_text(encoding="utf-8"))
        self.assertEqual(load_config(self.root).knowledge, "knowledge")
        self.assertFalse(needs_migration(self.root))

    def test_reference_links_and_settings_comment_are_moved(self) -> None:
        self.write("projinit.toml", '# 형식은 docs/VerificationTools.md 11절에 있다.\n[paths]\ndocs = "docs"\ncode_roots = ["src"]\n')
        self.write("reference/notes/study.md", "# S\n\n[설계](../../docs/design/Feature.md#f) [자료](other.md)\n")
        migrate(self.root, "move")
        self.assertEqual(
            (self.root / "reference/notes/study.md").read_text(encoding="utf-8"),
            "# S\n\n[설계](../../knowledge/semantic/design/Feature.md#f) [자료](other.md)\n",
        )
        self.assertTrue((self.root / "projinit.toml").read_text(encoding="utf-8").startswith("# 형식은 knowledge/procedural/VerificationTools.md 11절"))

    def test_find_old_paths_lists_without_fixing(self) -> None:
        self.write("deploy/compose.yaml", "# docs/design/Feature.md 참고\nimage: app\n")
        self.write("legacy/old/a.md", "docs/x.md\n")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        migrate(self.root, "move")
        self.write("knowledge/episodic/Done.md", "- docs/를 옮겼다.\n")
        found = find_old_paths(self.root)
        self.assertEqual(found, [("deploy/compose.yaml", 1, "# docs/design/Feature.md 참고")])
        self.assertIn("docs/design", (self.root / "deploy/compose.yaml").read_text(encoding="utf-8"))

    def test_move_removes_the_old_folder(self) -> None:
        self.assertTrue(needs_migration(self.root))
        migrate(self.root, "move")
        self.assertFalse((self.root / "docs").exists())
        self.assertTrue((self.root / "knowledge/prospective/Roadmap.md").is_file())

    def test_custom_old_folder_name(self) -> None:
        self.write("projinit.toml", '[paths]\ndocs = "notes"\ncode_roots = ["src"]\n')
        (self.root / "docs").rename(self.root / "notes")
        self.write("src/app.py", '"""A.\n\n@doc: notes/design/Feature.md\n"""\n')
        migrate(self.root, "move")
        self.assertFalse((self.root / "notes").exists())
        self.assertTrue((self.root / "knowledge/semantic/design/Feature.md").is_file())
        self.assertIn("@doc: knowledge/semantic/design/Feature.md", (self.root / "src/app.py").read_text(encoding="utf-8"))


class UpgradeMigrationTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#17-지식-저장소-이관"""

    def test_upgrade_moves_an_old_layout_project(self) -> None:
        init_project(self.root, None)
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace('knowledge = "knowledge"', 'docs = "docs"').replace(f'version = "{package_version()}"', 'version = "0.4.0"'), encoding="utf-8")
        (self.root / "knowledge").rename(self.root / "old")
        (self.root / "docs").mkdir()
        for path in sorted((self.root / "old").rglob("*.md")):
            (self.root / "docs" / path.name).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
        subprocess.run(["rm", "-rf", str(self.root / "old")], check=True)
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null"]
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run([*git, "add", "-A"], cwd=self.root, check=True)
        subprocess.run([*git, "commit", "-q", "-m", "M0-T1: 이전"], cwd=self.root, check=True)
        output = io.StringIO()
        with redirect_stdout(output):
            code = upgrade_main(["--root", str(self.root)])
        self.assertEqual(code, 0, output.getvalue())
        self.assertFalse((self.root / "docs").exists())
        self.assertTrue((self.root / "knowledge/prospective/Roadmap.md").is_file())
        self.assertIn("이전: knowledge-layout", output.getvalue())
        self.assertIn("이전: knowledge/prospective/Roadmap.md", output.getvalue())
        self.assertEqual(load_config(self.root).version, package_version())

    def test_upgrade_reports_index_rows_and_old_paths(self) -> None:
        init_project(self.root, None)
        index = self.root / "knowledge/index.md"
        index.write_text("\n".join(line for line in index.read_text(encoding="utf-8").splitlines() if "TeamRule.md" not in line and "Facts.md" not in line) + "\n", encoding="utf-8")
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace(f'version = "{package_version()}"', 'version = "0.4.0"'), encoding="utf-8")
        self.write("tools/run.sh", "# see docs/index.md\n")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null"]
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run([*git, "add", "-A"], cwd=self.root, check=True)
        subprocess.run([*git, "commit", "-q", "-m", "M0-T1: 이전"], cwd=self.root, check=True)
        output = io.StringIO()
        with redirect_stdout(output):
            code = upgrade_main(["--root", str(self.root)])
        text = output.getvalue()
        self.assertEqual(code, 0, text)
        self.assertIn("knowledge/index.md에 링크가 없는 문서가 있다", text)
        self.assertIn("| [팀 규칙](procedural/TeamRule.md) |", text)
        self.assertIn("| [사실·결정 목록](semantic/Facts.md \"선택\") |", text)
        self.assertNotIn("| [로드맵](prospective/Roadmap.md) |", text)
        self.assertNotIn("옛 문서 경로", text)
        self.assertNotIn("TeamRule.md", index.read_text(encoding="utf-8"))
