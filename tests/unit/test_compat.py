"""Tests of the 1.0 public surface list and its check (tests/compat.py).

@doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사
"""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests import compat


class SurfaceTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사"""

    @classmethod
    def setUpClass(cls) -> None:
        cls.listed = compat.load_surface()
        cls.current = compat.current_surface()

    def test_the_code_keeps_the_listed_surface_and_lists_everything_new(self) -> None:
        self.assertTrue(self.listed, compat.SURFACE_FILE)
        self.assertEqual(compat.compare(self.listed, self.current), [])

    def test_team_public_surface_is_kept_and_internals_and_orca_are_left_out(self) -> None:
        entries = [entry for values in self.listed.values() for entry in values]
        for word in ("orca", "TeamRule", "integrations.", "team-board", "team-guard", "team-report"):
            with self.subTest(left_out=word):
                self.assertEqual([entry for entry in entries if word in entry.lower() or word in entry], [])
        self.assertEqual([entry for entry in self.listed["commands"] if entry.startswith("worktree ")], [])
        for word in ("section_report", "field_result", "field_changed", "field_checks", "field_blockers", "field_worker", "field_verdict", "field_checked", "field_raise", "field_auto_reject"):
            with self.subTest(left_out_record=word):
                self.assertEqual([entry for entry in self.listed["records"] if f" {word}:" in entry], [])
        for kind, expected in (
            ("settings", "team.enabled"),
            ("settings", "team.slots"),
            ("settings", "team.isolation"),
            ("commands", "team [human]"),
            ("commands", "team on"),
            ("commands", "team role add --paths"),
            ("commands", "init --team"),
            ("folders", "knowledge/episodic/Board.md"),
            ("records", "ko section_assignments: 맡긴 일"),
            ("records", "en section_assignments: Assignments"),
            ("records", "ko section_shared: 공유 요약"),
            ("records", "ko field_goal: 목표"),
            ("records", "ko field_notes: 참고"),
            ("json", "status.team.enabled: boolean"),
            ("json", "status.team.roles: number"),
            ("json", "status.team.slots: number"),
        ):
            with self.subTest(promised=expected):
                self.assertIn(expected, self.listed[kind])

    def test_the_list_covers_every_promised_kind(self) -> None:
        self.assertEqual(set(self.listed), {"settings", "folders", "records", "pointers", "commands", "json"})
        self.assertIn("feedback.mode", self.listed["settings"])
        self.assertIn("knowledge/episodic/Events-M<n>.md", self.listed["folders"])
        self.assertIn("ko kind_user_request: 사용자 요청", self.listed["records"])
        self.assertIn("en kind_user_request: User request", self.listed["records"])
        self.assertIn("ko TaskRule#4.14", self.listed["records"])
        self.assertIn("@doc:", self.listed["pointers"])
        self.assertIn("task start --plan", self.listed["commands"])
        self.assertIn("task fold", self.listed["commands"])
        self.assertIn("knowledge/episodic/tasks/<ID>.md", self.listed["folders"])
        self.assertIn("ko fragment_title: # {id} 작업 기록 조각", self.listed["records"])
        self.assertIn("ko done: 완료", self.listed["records"])
        self.assertIn("tasks.result[].id: string", self.listed["json"])

    def without(self, kind: str, entry: str) -> dict[str, list[str]]:
        self.assertIn(entry, self.current[kind])
        return {**self.current, kind: [item for item in self.current[kind] if item != entry]}

    def test_a_removed_setting_option_or_json_key_fails(self) -> None:
        for kind, entry in (("settings", "workflow.pr_unit"), ("commands", "task start --plan"), ("json", "tasks.result[].id: string")):
            with self.subTest(entry=entry):
                messages = compat.compare(self.listed, self.without(kind, entry))
                self.assertEqual(len(messages), 1, messages)
                self.assertIn(f"{kind}: gone: {entry}.", messages[0])
                self.assertIn("cannot be removed within 1.x: add the new name and keep accepting the old one (Compatibility.md)", messages[0])

    def test_a_new_key_asks_to_add_it_and_adding_never_removes(self) -> None:
        current = {**self.current, "settings": [*self.current["settings"], "paths.new_folder"]}
        messages = compat.compare(self.listed, current)
        self.assertEqual(messages, [f"settings: new: paths.new_folder. Add it to the surface list: {compat.ADD_COMMAND}"])
        shrunk = self.without("commands", "task start --plan")
        added = compat.add_new(self.listed, {**shrunk, "settings": current["settings"]})
        self.assertIn("task start --plan", added["commands"])
        self.assertIn("paths.new_folder", added["settings"])

    def test_add_command_writes_new_entries_and_keeps_gone_ones(self) -> None:
        with tempfile.TemporaryDirectory() as holder:
            path = Path(holder) / "surface.json"
            path.write_text(json.dumps({**self.listed, "settings": [*self.listed["settings"], "paths.gone"]}), encoding="utf-8")
            out = io.StringIO()
            with mock.patch.object(compat, "SURFACE_FILE", path), mock.patch.object(compat, "load_surface", lambda: json.loads(path.read_text(encoding="utf-8"))), mock.patch.object(compat, "current_surface", lambda: self.current), contextlib.redirect_stdout(out):
                self.assertEqual(compat.main(["--add"]), 1)
            self.assertIn("settings: gone: paths.gone.", out.getvalue())
            self.assertIn("paths.gone", json.loads(path.read_text(encoding="utf-8"))["settings"])


if __name__ == "__main__":
    unittest.main()
