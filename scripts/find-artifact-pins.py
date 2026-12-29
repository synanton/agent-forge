#!/usr/bin/env python3
"""Report repository references to candidate artifact paths or SHA-256 digests (read-only)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from artifact_pins import ArtifactPinError, find_artifact_pins, render_json  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path.cwd(),
        help="repository root to scan (default: current working directory)",
    )
    parser.add_argument(
        "candidates",
        nargs="+",
        type=Path,
        help="candidate file paths relative to repository root (or absolute paths inside it)",
    )
    args = parser.parse_args(argv)
    try:
        report = find_artifact_pins(args.repo_root, args.candidates)
    except ArtifactPinError as error:
        print(f"artifact pin scan failed: {error}", file=sys.stderr)
        return 1
    print(render_json(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
