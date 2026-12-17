"""Tests for the ProjInit plugin and its marketplace.

@doc: knowledge/semantic/design/Agents.md#84-플러그인
"""

import json
import re
import tomllib
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_PLUGIN = _ROOT / "plugins/projinit"


class PluginTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Agents.md#84-플러그인"""

    def test_marketplace_points_at_the_plugin(self) -> None:
        market = json.loads((_ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(market["name"], "projinit")
        self.assertEqual([(entry["name"], entry["source"]) for entry in market["plugins"]], [("projinit", "./plugins/projinit")])

    def test_both_manifests_carry_the_package_version(self) -> None:
        version = tomllib.loads((_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
        claude = json.loads((_PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        codex = json.loads((_PLUGIN / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(claude, codex)
        self.assertEqual((claude["name"], claude["version"]), ("projinit", version))

    def test_skills_follow_the_agent_skills_rules(self) -> None:
        names = sorted(path.parent.name for path in (_PLUGIN / "skills").glob("*/SKILL.md"))
        self.assertEqual(names, ["projinit-help", "projinit-init", "projinit-upgrade"])
        for name in names:
            text = (_PLUGIN / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            head = text.split("---\n")[1]
            fields = dict(line.split(": ", 1) for line in head.splitlines())
            self.assertEqual(fields["name"], name)
            self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertTrue(0 < len(fields["description"]) <= 1024)
            self.assertIn(f"/{name}", fields["description"])
            self.assertIn(f"${name}", fields["description"])


if __name__ == "__main__":
    unittest.main()
