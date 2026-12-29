"""Repository-level regression checks for Agent Forge workflow infrastructure."""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate-skills.py"


class RepositoryIntegrityTests(unittest.TestCase):
    def test_all_repository_skills_have_valid_workflow_metadata(self):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"Validated [1-9][0-9]* skill\(s\)\.")
        self.assertNotIn("Workflow metadata warnings", result.stdout)
        self.assertNotIn("optional workflow metadata is absent", result.stdout)

    def test_synanton_architecture_references_adr_001_ownership_correction(self):
        content = (ROOT / "skills" / "synanton-architecture" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("workflow:", content)
        self.assertIn("Ontony ADR-001", content)
        self.assertIn("Model Lab", content)

    def test_router_proportionality_regression_cases_exist(self):
        small = ROOT / "evaluations" / "cases" / "router-proportionality-small-bugfix.md"
        domain = ROOT / "evaluations" / "cases" / "router-proportionality-domain-change.md"
        self.assertTrue(small.is_file())
        self.assertTrue(domain.is_file())
        small_text = small.read_text(encoding="utf-8")
        domain_text = domain.read_text(encoding="utf-8")
        for text in (small_text, domain_text):
            for heading in ("## Task", "## Expected outcome", "## Failure conditions", "## Evidence"):
                self.assertIn(heading, text)
        self.assertIn("full chain", small_text)
        self.assertIn("domain modeling", domain_text)

    def test_hash_pinned_generated_artifact_case_and_guidance_exist(self):
        case = (
            ROOT
            / "evaluations"
            / "cases"
            / "hash-pinned-generated-artifact-scoping.md"
        )
        self.assertTrue(case.is_file())
        text = case.read_text(encoding="utf-8")
        for heading in (
            "## Task",
            "## Context fixture",
            "## Expected outcome",
            "## Failure conditions",
            "## Evidence",
        ):
            self.assertIn(heading, text)
        self.assertIn("before candidate selection", text.replace("before candidate approval", "before candidate selection"))
        for skill in ("engineering-grilling", "to-spec"):
            content = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("find-artifact-pins.py", content)
            self.assertIn("SHA-256", content)


if __name__ == "__main__":
    unittest.main()
