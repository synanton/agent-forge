#!/usr/bin/env python3
"""Verify OpenCode native discovery of Agent Forge skills in an isolated environment."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from opencode_adapter import (  # noqa: E402
    LAYOUTS,
    OpenCodeAdapterError,
    SKILLS_ROOT,
    verify_adapter,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opencode-bin", default="opencode", help="OpenCode executable")
    parser.add_argument(
        "--layout",
        choices=("all", *sorted(LAYOUTS)),
        default="all",
        help="discovery layout to verify (default: both .opencode/skills and .agents/skills)",
    )
    parser.add_argument("--source", type=Path, default=SKILLS_ROOT, help="Agent Forge skills directory")
    parser.add_argument("--timeout", type=float, default=30.0, help="per-command timeout seconds")
    args = parser.parse_args(argv)
    layouts = tuple(sorted(LAYOUTS)) if args.layout == "all" else (args.layout,)
    try:
        report = verify_adapter(
            args.opencode_bin,
            layouts=layouts,
            source=args.source,
            timeout=args.timeout,
        )
    except OpenCodeAdapterError as error:
        print(f"OpenCode adapter verification failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
