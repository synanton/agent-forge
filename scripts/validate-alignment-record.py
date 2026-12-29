#!/usr/bin/env python3
"""Validate an Agent Forge alignment record and its canonical scope hash."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from alignment_record import (  # noqa: E402
    AlignmentRecordError,
    ValidationResult,
    parse_record_file,
    parse_record_text,
    validate_record,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path, help="alignment record YAML or JSON path")
    parser.add_argument(
        "--scope",
        type=Path,
        help="optional current-scope YAML/JSON file to compare against the record hash",
    )
    parser.add_argument(
        "--allow-invalidated",
        action="store_true",
        help="validate structure/hash of an invalidated record without requiring reuse",
    )
    parser.add_argument(
        "--allow-trivial",
        action="store_true",
        help="allow empty decisions_recorded and open_questions for genuinely trivial scope",
    )
    parser.add_argument("--json", action="store_true", help="emit a JSON report")
    args = parser.parse_args(argv)

    errors: list[str] = []
    record = None
    current_scope = None
    try:
        record = parse_record_file(args.record)
    except (OSError, AlignmentRecordError) as error:
        errors.append(str(error))
    if args.scope is not None:
        try:
            current_scope = parse_record_text(args.scope.read_text(encoding="utf-8"))
        except (OSError, AlignmentRecordError) as error:
            errors.append(f"cannot read current scope: {error}")

    if record is None:
        result = ValidationResult(
            errors=(),
            warnings=(),
            scope_hash=None,
            computed_scope_hash=None,
            reusable=False,
        )
    else:
        result = validate_record(
            record,
            current_scope=current_scope,
            allow_invalidated=args.allow_invalidated,
            allow_trivial=args.allow_trivial,
        )
    combined_errors = tuple(errors) + result.errors
    status = record.get("status") if isinstance(record, dict) else None
    report = {
        "record": str(args.record),
        "status": status,
        "valid": not combined_errors,
        "reusable": not combined_errors and result.reusable,
        "scope_hash": result.scope_hash,
        "computed_scope_hash": result.computed_scope_hash,
        "errors": list(combined_errors),
        "warnings": list(result.warnings),
    }
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    elif combined_errors:
        print(f"Alignment record validation failed: {args.record}")
        for error in combined_errors:
            print(f"- {error}")
        for warning in result.warnings:
            print(f"warning: {warning}")
    else:
        print(
            f"Alignment record valid: {args.record} "
            f"(status={status}, reusable={report['reusable']}, scope_hash={result.scope_hash})"
        )
        for warning in result.warnings:
            print(f"warning: {warning}")
    return 1 if combined_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
