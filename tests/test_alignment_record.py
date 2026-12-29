"""Tests for portable Agent Forge alignment-record validation and scope hashing."""

from __future__ import annotations

import copy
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

import alignment_record as ar  # noqa: E402

VALIDATOR = SCRIPTS / "validate-alignment-record.py"
SCOPE = {
    "scope_id": "customer-onboarding",
    "title": "Customer onboarding redesign",
    "in_scope": [
        "Define onboarding completion criteria",
        "Clarify customer identity during signup",
    ],
    "out_of_scope": ["Billing migration", "Legacy account cleanup"],
    "key_constraints": [
        "Preserve existing public API",
        "No change to authentication provider",
    ],
}


def valid_record(scope=None, *, status="complete", invalidated_by=None):
    scope = SCOPE if scope is None else scope
    return {
        "schema_version": 1,
        "status": status,
        "scope": copy.deepcopy(scope),
        "scope_hash": ar.compute_scope_hash(scope),
        "source": "engineering-grilling",
        "validated_at": "2026-12-29T12:00:00Z",
        "decisions_recorded": [
            {
                "id": "D-01",
                "summary": "Completion requires verified customer identity.",
                "evidence": "Explicitly confirmed during structured grilling.",
            }
        ],
        "open_questions": [
            {
                "id": "Q-01",
                "question": "Can an invited user resume onboarding on another device?",
                "impact": "Affects session and recovery behavior.",
            }
        ],
        "evidence": [
            {
                "type": "human-confirmation",
                "summary": "The user confirmed D-01 and identified Q-01 as unresolved.",
            }
        ],
        "invalidated_by": invalidated_by,
    }


def valid_yaml(scope=None):
    scope = SCOPE if scope is None else scope
    def bullet(items):
        return "\n".join(f"    - {json.dumps(item)}" for item in items)
    return f"""schema_version: 1
status: complete # complete | invalidated
scope:
  scope_id: {scope['scope_id']}
  title: {json.dumps(scope['title'])}
  in_scope:
{bullet(scope['in_scope'])}
  out_of_scope:
{bullet(scope['out_of_scope'])}
  key_constraints:
{bullet(scope['key_constraints'])}
scope_hash: "{ar.compute_scope_hash(scope)}"
source: engineering-grilling
validated_at: "2026-12-29T12:00:00Z"
decisions_recorded:
  - id: D-01
    summary: "Completion requires verified customer identity."
    evidence: "Explicitly confirmed during structured grilling."
open_questions:
  - id: Q-01
    question: "Can an invited user resume onboarding on another device?"
    impact: "Affects session and recovery behavior."
evidence:
  - type: human-confirmation
    summary: "The user confirmed D-01 and identified Q-01 as unresolved."
invalidated_by: null
"""


class CanonicalHashTests(unittest.TestCase):
    def test_worked_example_matches_documented_payload_and_digest(self):
        self.assertEqual(
            ar.canonical_scope_payload(SCOPE),
            '{"in_scope":["clarify customer identity during signup",'
            '"define onboarding completion criteria"],'
            '"key_constraints":["no change to authentication provider",'
            '"preserve existing public api"],'
            '"out_of_scope":["billing migration","legacy account cleanup"],'
            '"scope_id":"customer-onboarding",'
            '"title":"customer onboarding redesign"}',
        )
        self.assertEqual(
            ar.compute_scope_hash(SCOPE),
            "sha256:de3a6dd710cf545d58a4cdb125d1fc74fa1c850ee628196759b2b935e968b005",
        )

    def test_normalization_case_whitespace_unicode_and_order(self):
        variant = {
            "scope_id": "  Customer-Onboarding ",
            "title": "CUSTOMER ONBOARDING REDESIGN",
            "in_scope": [
                "  clarify customer identity during signup",
                "define onboarding completion criteria  ",
            ],
            "out_of_scope": ["legacy account cleanup", "BILLING MIGRATION"],
            "key_constraints": [
                "no change to authentication provider",
                "preserve existing public api",
            ],
        }
        self.assertEqual(ar.compute_scope_hash(SCOPE), ar.compute_scope_hash(variant))

    def test_duplicate_entries_are_not_deduplicated(self):
        duplicated = copy.deepcopy(SCOPE)
        duplicated["in_scope"].append("Define onboarding completion criteria")
        self.assertNotEqual(ar.compute_scope_hash(SCOPE), ar.compute_scope_hash(duplicated))

    def test_emoji_unicode_nfc_and_preserved_utf8(self):
        scope = copy.deepcopy(SCOPE)
        scope["title"] = "Caf\u00e9 \U0001f680 Onboarding"
        payload = ar.canonical_scope_payload(scope)
        self.assertIn("caf\u00e9 \U0001f680 onboarding", payload)
        decomposed = copy.deepcopy(scope)
        decomposed["title"] = "Cafe\u0301 \U0001f680 Onboarding"
        self.assertEqual(ar.compute_scope_hash(scope), ar.compute_scope_hash(decomposed))


class YamlParserTests(unittest.TestCase):
    def test_parses_valid_record_yaml_with_comments(self):
        record = ar.parse_record_text(valid_yaml())
        self.assertEqual(record["schema_version"], 1)
        self.assertEqual(record["scope"]["scope_id"], "customer-onboarding")
        self.assertEqual(record["decisions_recorded"][0]["id"], "D-01")
        self.assertIsNone(record["invalidated_by"])

    def test_parses_json_alignment_record(self):
        record = ar.parse_record_text(json.dumps(valid_record()))
        self.assertEqual(record["status"], "complete")

    def test_rejects_malformed_yaml(self):
        cases = [
            "schema_version: 1\n\tstatus: complete\n",
            'schema_version: 1\nstatus: "complete\n',
            "scope:\n  in_scope: [a, b]\n",
            "scope:\n  title: \"abc\" trailing\n",
            "a: 1\na: 2\n",
        ]
        for text in cases:
            with self.subTest(text=text):
                with self.assertRaises(ar.AlignmentRecordError):
                    ar.parse_record_text(text)


class ValidationTests(unittest.TestCase):
    def assert_error(self, record, fragment):
        result = ar.validate_record(record)
        self.assertFalse(result.reusable)
        self.assertTrue(
            any(fragment in error for error in result.errors),
            f"missing error containing {fragment!r}: {result.errors}",
        )

    def test_valid_record_is_reusable(self):
        result = ar.validate_record(valid_record())
        self.assertEqual(result.errors, ())
        self.assertTrue(result.reusable)
        self.assertEqual(result.scope_hash, result.computed_scope_hash)

    def test_hash_mismatch_is_rejected(self):
        record = valid_record()
        record["scope_hash"] = "sha256:" + "0" * 64
        self.assert_error(record, "scope_hash mismatch")

    def test_missing_required_top_level_field_is_rejected(self):
        record = valid_record()
        del record["scope_hash"]
        self.assert_error(record, "missing required fields: scope_hash")

    def test_unknown_top_level_and_scope_fields_rejected(self):
        record = valid_record()
        record["extra"] = True
        record["scope"]["extra"] = "x"
        result = ar.validate_record(record)
        self.assertTrue(any("unknown top-level fields" in e for e in result.errors))
        self.assertTrue(any("unknown scope fields" in e for e in result.errors))

    def test_wrong_types_and_values_rejected(self):
        cases = [
            ("schema_version", 2, "schema_version"),
            ("status", "pending", "status"),
            ("source", "someone-else", "source must be"),
            ("validated_at", "2026-12-29", "validated_at"),
            ("evidence", [], "complete record requires at least one evidence"),
        ]
        for field, value, fragment in cases:
            with self.subTest(field=field):
                record = valid_record()
                record[field] = value
                self.assert_error(record, fragment)

    def test_non_trivial_empty_decisions_and_questions_require_override(self):
        record = valid_record()
        record["decisions_recorded"] = []
        record["open_questions"] = []
        result = ar.validate_record(record)
        self.assertFalse(result.reusable)
        self.assertTrue(any("at least one recorded decision or open question" in e for e in result.errors))
        allowed = ar.validate_record(record, allow_trivial=True)
        self.assertEqual(allowed.errors, ())
        self.assertTrue(allowed.reusable)

    def test_duplicate_ids_rejected(self):
        record = valid_record()
        record["open_questions"][0]["id"] = "D-01"
        self.assert_error(record, "duplicate decision/question id")

    def test_invalidated_record_lifecycle(self):
        invalidated = valid_record(
            status="invalidated",
            invalidated_by={
                "at": "2026-12-29T13:15:00Z",
                "reason": "The scope now includes migration of legacy accounts.",
                "changed_fields": ["scope.in_scope"],
            },
        )
        result = ar.validate_record(invalidated)
        self.assertFalse(result.reusable)
        self.assertTrue(any("invalidated" in e for e in result.errors))
        allowed = ar.validate_record(invalidated, allow_invalidated=True)
        self.assertEqual(allowed.errors, ())
        self.assertFalse(allowed.reusable)

        missing_reason = copy.deepcopy(invalidated)
        missing_reason["invalidated_by"] = {"at": "2026-12-29T13:15:00Z", "changed_fields": ["scope.in_scope"]}
        self.assert_error(missing_reason, "invalidated_by.reason")

        complete_with_reason = valid_record()
        complete_with_reason["invalidated_by"] = {"at": "2026-12-29T13:15:00Z", "reason": "x", "changed_fields": ["scope.title"]}
        self.assert_error(complete_with_reason, "complete record must have invalidated_by: null")

    def test_current_scope_change_detected(self):
        record = valid_record()
        result = ar.validate_record(record, current_scope=SCOPE)
        self.assertEqual(result.errors, ())
        changed = copy.deepcopy(SCOPE)
        changed["in_scope"].append("New scope item")
        result = ar.validate_record(record, current_scope=changed)
        self.assertTrue(any("current scope does not match record" in e for e in result.errors))


class CliTests(unittest.TestCase):
    def run_cli(self, args):
        return subprocess.run(
            [sys.executable, str(VALIDATOR), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cli_valid_and_scope_match(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            record = root / "record.yaml"
            scope = root / "scope.yaml"
            record.write_text(valid_yaml(), encoding="utf-8")
            scope.write_text(valid_yaml(), encoding="utf-8")
            result = self.run_cli([str(record), "--scope", str(scope), "--json"])
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            self.assertTrue(payload["valid"])
            self.assertTrue(payload["reusable"])
            self.assertEqual(payload["scope_hash"], payload["computed_scope_hash"])

    def test_cli_scope_mismatch_and_malformed_record_fail(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            record = root / "record.yaml"
            scope = root / "scope.yaml"
            record.write_text(valid_yaml(), encoding="utf-8")
            changed = copy.deepcopy(SCOPE)
            changed["key_constraints"].append("New constraint")
            scope.write_text(valid_yaml(changed), encoding="utf-8")
            result = self.run_cli([str(record), "--scope", str(scope)])
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("current scope does not match record", result.stdout)

            record.write_text("schema_version: 1\nstatus: complete\n", encoding="utf-8")
            result = self.run_cli([str(record)])
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing required fields", result.stdout)


if __name__ == "__main__":
    unittest.main()
