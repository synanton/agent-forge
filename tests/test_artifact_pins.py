"""Tests for read-only generated-artifact hash/path pin detection."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import artifact_pins as ap  # noqa: E402

CLI = SCRIPTS / "find-artifact-pins.py"


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class ArtifactPinTests(unittest.TestCase):
    def make_repo(self, root: Path) -> tuple[Path, str]:
        report = root / "docs" / "research" / "report.json"
        report.parent.mkdir(parents=True)
        report_text = '{"status": "ALIGNED", "count": 1}\n'
        report.write_text(report_text, encoding="utf-8")
        digest = _sha256(report_text)
        config = root / "config" / "run.json"
        config.parent.mkdir(parents=True)
        config.write_text(
            json.dumps(
                {
                    "report_path": "docs/research/report.json",
                    "report_sha256": digest,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        note = root / "docs" / "notes.md"
        note.write_text("See docs/research/report.json for details.\n", encoding="utf-8")
        artifact = root / "artifacts" / "old" / "manifest.json"
        artifact.parent.mkdir(parents=True)
        artifact.write_text(json.dumps({"pinned": digest}) + "\n", encoding="utf-8")
        return report, digest

    def test_detects_path_and_hash_pins_with_locations(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report, digest = self.make_repo(root)
            report_before = report.read_bytes()
            report_result = ap.find_artifact_pins(root, ["docs/research/report.json"])
            self.assertTrue(report_result["has_pins"])
            entry = report_result["candidates"][0]
            self.assertTrue(entry["exists"])
            self.assertEqual(entry["sha256"], digest)
            matches = entry["matches"]
            by_file = {(item["file"], item["line"], tuple(item["kinds"])) for item in matches}
            self.assertIn(("config/run.json", 2, ("path",)), by_file)
            self.assertIn(("config/run.json", 3, ("hash",)), by_file)
            self.assertIn(("docs/notes.md", 1, ("path",)), by_file)
            self.assertIn(("artifacts/old/manifest.json", 1, ("hash",)), by_file)
            self.assertEqual(
                entry["reference_files"],
                ["artifacts/old/manifest.json", "config/run.json", "docs/notes.md"],
            )
            self.assertEqual(
                report.read_bytes(),
                report_before,
                "pin scan must not modify candidate files",
            )

    def test_path_pin_detected_even_when_digest_pin_is_stale(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report, old_digest = self.make_repo(root)
            report.write_text('{"status": "DRIFT", "count": 2}\n', encoding="utf-8")
            result = ap.find_artifact_pins(root, ["docs/research/report.json"])
            entry = result["candidates"][0]
            self.assertTrue(result["has_pins"])
            self.assertNotEqual(entry["sha256"], old_digest)
            self.assertTrue(any("path" in item["kinds"] for item in entry["matches"]))

    def test_unpinned_and_missing_candidates(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            unpinned = root / "docs" / "new-report.md"
            unpinned.write_text("# Unpinned report\n", encoding="utf-8")
            result = ap.find_artifact_pins(root, ["docs/new-report.md"])
            self.assertFalse(result["has_pins"])
            self.assertEqual(result["candidates"][0]["matches"], [])
            self.assertEqual(result["candidates"][0]["sha256"], _sha256("# Unpinned report\n"))

            missing_result = ap.find_artifact_pins(root, ["docs/not-created.json"])
            missing = missing_result["candidates"][0]
            self.assertFalse(missing["exists"])
            self.assertIsNone(missing["sha256"])

    def test_skips_binary_files_and_ignored_directories(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            (root / "binary.bin").write_bytes(b"docs/research/report.json\x00")
            ignored = root / ".git"
            ignored.mkdir()
            (ignored / "config").write_text("docs/research/report.json\n", encoding="utf-8")
            result = ap.find_artifact_pins(root, ["docs/research/report.json"])
            self.assertFalse(any(item["file"] == "binary.bin" for item in result["candidates"][0]["matches"]))
            self.assertFalse(any(item["file"].startswith(".git/") for item in result["candidates"][0]["matches"]))
            self.assertTrue(any(item["path"] == "binary.bin" for item in result["skipped_files"]))


class ArtifactPinCliTests(unittest.TestCase):
    def test_cli_emits_json_and_does_not_modify_tree(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report, _ = ArtifactPinTests().make_repo(root)
            before = {
                path.relative_to(root).as_posix(): path.read_bytes()
                for path in root.rglob("*")
                if path.is_file()
            }
            result = subprocess.run(
                [sys.executable, str(CLI), "--repo-root", str(root), "docs/research/report.json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            self.assertTrue(payload["has_pins"])
            self.assertEqual(payload["schema_version"], ap.SCHEMA_VERSION)
            after = {
                path.relative_to(root).as_posix(): path.read_bytes()
                for path in root.rglob("*")
                if path.is_file()
            }
            self.assertEqual(before, after)
            self.assertIn(report.read_text(encoding="utf-8"), after["docs/research/report.json"].decode("utf-8"))

    def test_cli_rejects_candidate_outside_repo(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            root.mkdir()
            result = subprocess.run(
                [sys.executable, str(CLI), "--repo-root", str(root), "../outside.json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("outside repository root", result.stderr)


if __name__ == "__main__":
    unittest.main()
