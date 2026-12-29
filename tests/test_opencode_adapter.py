"""Tests for OpenCode skill installation and verification helpers."""

from __future__ import annotations

import json
from pathlib import Path
import stat
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import opencode_adapter as oa  # noqa: E402

FAKE_OPENCODE = """#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

OMIT = set({omit!r})

if len(sys.argv) > 1 and sys.argv[1] == "--version":
    print("fake-opencode 0.1.0")
    raise SystemExit(0)

if sys.argv[1:3] == ["debug", "skill"]:
    entries = [{{"name": "customize-opencode", "description": "built-in", "location": "<built-in>", "content": "built-in"}}]
    for base in (".opencode/skills", ".agents/skills"):
        root = Path.cwd() / base
        if not root.is_dir():
            continue
        for skill_file in sorted(root.glob("*/SKILL.md")):
            text = skill_file.read_text(encoding="utf-8")
            if not text.startswith("---\\n"):
                continue
            parts = text.split("---", 2)
            if len(parts) < 3:
                continue
            frontmatter, body = parts[1], parts[2].strip()
            name_match = re.search(r"(?m)^name:\\s*(.+?)\\s*$", frontmatter)
            desc_match = re.search(r"(?m)^description:\\s*(.+?)\\s*$", frontmatter)
            if not name_match or not desc_match:
                continue
            name = name_match.group(1).strip().strip('"').strip("'")
            if name in OMIT:
                continue
            entries.append(
                {{
                    "name": name,
                    "description": desc_match.group(1).strip().strip('"').strip("'"),
                    "location": str(skill_file.resolve()),
                    "content": body,
                }}
            )
    print(json.dumps(entries))
    raise SystemExit(0)

print("unsupported command", file=sys.stderr)
raise SystemExit(2)
"""


def make_fake_opencode(path: Path, omit: set[str] | None = None) -> Path:
    path.write_text(FAKE_OPENCODE.format(omit=sorted(omit or set())), encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


class OpenCodeInstallTests(unittest.TestCase):
    def test_install_copies_all_skills_to_both_layouts(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "repo"
            target.mkdir()
            expected_ids = sorted(
                path.name for path in oa.discover_skill_dirs(oa.SKILLS_ROOT)
            )
            for layout, relative in (("opencode", ".opencode/skills"), ("agents", ".agents/skills")):
                summary = oa.install_skills(target, layout=layout)
                self.assertEqual(sorted(item["id"] for item in summary["installed"]), expected_ids)
                for skill_id in expected_ids:
                    self.assertTrue((target / relative / skill_id / "SKILL.md").is_file())
                self.assertFalse((target / relative / "README.md").exists())

    def test_install_preserves_supporting_files_and_requires_force_to_replace(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source"
            skill = source / "example-skill"
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: example-skill\ndescription: Example.\n---\n# Example\n",
                encoding="utf-8",
            )
            (skill / "references" / "policy.md").write_text("policy", encoding="utf-8")
            target = root / "repo"
            target.mkdir()
            summary = oa.install_skills(target, source=source)
            installed = Path(summary["installed"][0]["destination"])
            self.assertTrue((installed / "references" / "policy.md").is_file())
            with self.assertRaises(oa.OpenCodeAdapterError):
                oa.install_skills(target, source=source)
            (installed / "stale.txt").write_text("stale", encoding="utf-8")
            oa.install_skills(target, source=source, force=True)
            self.assertFalse((installed / "stale.txt").exists())

    def test_dry_run_does_not_write(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "repo"
            target.mkdir()
            summary = oa.install_skills(target, dry_run=True)
            self.assertTrue(summary["dry_run"])
            self.assertFalse((target / ".opencode").exists())


class OpenCodeVerifyTests(unittest.TestCase):
    def test_verify_both_layouts_with_fake_opencode(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = make_fake_opencode(Path(temp) / "opencode")
            report = oa.verify_adapter(str(fake))
            self.assertTrue(report["passed"], report)
            self.assertEqual([item["layout"] for item in report["layouts"]], ["opencode", "agents"])
            for layout_report in report["layouts"]:
                self.assertTrue(layout_report["passed"])
                self.assertEqual(layout_report["errors"], [])
                self.assertEqual(layout_report["opencode_version"], "fake-opencode 0.1.0")
                self.assertEqual(
                    layout_report["expected_skill_ids"],
                    layout_report["discovered_skill_ids"],
                )
                self.assertTrue(all(all(check.values()) for check in layout_report["checks"].values()))

    def test_verify_fails_when_skill_is_not_discovered(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = make_fake_opencode(Path(temp) / "opencode", omit={"tdd"})
            report = oa.verify_adapter(str(fake), layouts=("opencode",))
            self.assertFalse(report["passed"])
            self.assertIn(
                "tdd: not discovered by opencode debug skill",
                report["layouts"][0]["errors"],
            )


if __name__ == "__main__":
    unittest.main()
