"""Regression tests for optional workflow metadata validation."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO_VALIDATOR = Path(__file__).resolve().parents[1] / "scripts" / "validate-skills.py"

BASE = """---
name: example
description: Example skill.
workflow:
  triggers:
    - "Use for an example task."
  preconditions:
    alignment: "not-required"
    requires:
      - "Repository access"
  outputs:
    - "Example result"
  failure_modes:
    - block
---
# Example

A meaningful skill body for validator tests.
"""


class WorkflowMetadataValidationTests(unittest.TestCase):
    def run_validator(self, frontmatter):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "scripts").mkdir()
            (root / "skills" / "example").mkdir(parents=True)
            validator = root / "scripts" / "validate-skills.py"
            validator.write_text(REPO_VALIDATOR.read_text(encoding="utf-8"), encoding="utf-8")
            (root / "skills" / "example" / "SKILL.md").write_text(
                frontmatter, encoding="utf-8"
            )
            return subprocess.run(
                [sys.executable, str(validator)],
                capture_output=True,
                text=True,
                check=False,
            )

    def test_absent_optional_workflow_is_warning(self):
        content = BASE.replace(
            BASE[BASE.index("workflow:"):BASE.index("---\n# Example")], ""
        )
        result = self.run_validator(content)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("optional workflow metadata is absent", result.stdout)

    def test_unknown_workflow_key_is_warning(self):
        content = BASE.replace("  outputs:\n", "  future_field: enabled\n  outputs:\n")
        result = self.run_validator(content)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("unknown workflow key 'future_field'", result.stdout)

    def test_malformed_list_type_is_error(self):
        content = BASE.replace(
            '  triggers:\n    - "Use for an example task."',
            '  triggers: "not-a-list"',
        )
        result = self.run_validator(content)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must be a YAML block list", result.stdout)

    def test_invalid_failure_mode_is_error(self):
        content = BASE.replace("    - block", "    - continue_anyway")
        result = self.run_validator(content)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid workflow.failure_modes value", result.stdout)

    def test_malformed_preconditions_requires_type_is_error(self):
        content = BASE.replace(
            '    requires:\n      - "Repository access"',
            '    requires: "Repository access"',
        )
        result = self.run_validator(content)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires must be a YAML block list", result.stdout)


if __name__ == "__main__":
    unittest.main()
