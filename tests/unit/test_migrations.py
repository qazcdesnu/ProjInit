"""Tests for the migration list of projinit upgrade.

@doc: knowledge/semantic/design/Templates.md#101-이전-목록
"""

from unittest import mock

from tests.support import RepoTestCase
from projinit import migrations
from projinit.migrations import Migration, pending_migrations, version_key


class VersionKeyTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Templates.md#101-이전-목록"""

    def test_orders_versions_numerically(self) -> None:
        self.assertLess(version_key("0.4.0"), version_key("0.5.0"))
        self.assertLess(version_key("0.6.9"), version_key("0.6.10"))
        self.assertEqual(version_key("v0.7.0"), (0, 7, 0))

    def test_unreadable_versions_are_empty(self) -> None:
        self.assertEqual(version_key(None), ())
        self.assertEqual(version_key("abc"), ())


class PendingTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Templates.md#101-이전-목록"""

    def setUp(self) -> None:
        super().setUp()
        self.items = (
            Migration("old", "0.5.0", lambda root: True, lambda root: [], lambda root: ([], [])),
            Migration("new", "0.8.0", lambda root: True, lambda root: [], lambda root: ([], [])),
            Migration("unneeded", "0.9.0", lambda root: False, lambda root: [], lambda root: ([], [])),
        )

    def pending(self, old: str | None) -> list[str]:
        with mock.patch.object(migrations, "MIGRATIONS", self.items):
            return [item.id for item in pending_migrations(self.root, old)]

    def test_picks_migrations_newer_than_the_old_version_that_are_needed(self) -> None:
        self.assertEqual(self.pending("0.4.0"), ["old", "new"])
        self.assertEqual(self.pending("0.5.0"), ["new"])
        self.assertEqual(self.pending("0.8.0"), [])

    def test_without_an_old_version_all_needed_migrations_run(self) -> None:
        self.assertEqual(self.pending(None), ["old", "new"])

    def test_layout_migration_skips_a_project_that_is_already_new(self) -> None:
        self.write("docs/notes.md", "사용자 문서\n")
        self.write("knowledge/index.md", "# 인덱스\n")
        self.assertEqual([item.id for item in pending_migrations(self.root, "0.4.0")], [])


class AgentsEntryTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Templates.md#101-이전-목록"""

    def test_switches_the_default_entry_and_leaves_a_custom_one(self) -> None:
        self.write("projinit.toml", '[projinit]\nversion = "0.8.0"\n\n[paths]\nentry = "CLAUDE.md"   # 진입 문서\n')
        found = [item for item in pending_migrations(self.root, "0.8.0") if item.id == "agents-entry"]
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].apply(self.root), (["projinit.toml"], []))
        self.assertIn('entry = "AGENTS.md"   # 진입 문서', (self.root / "projinit.toml").read_text(encoding="utf-8"))
        self.assertEqual([item.id for item in pending_migrations(self.root, "0.8.0")], [])
        self.write("projinit.toml", '[projinit]\nversion = "0.8.0"\n\n[paths]\nentry = "README.md"\n')
        self.assertEqual([item.id for item in pending_migrations(self.root, "0.8.0")], [])
