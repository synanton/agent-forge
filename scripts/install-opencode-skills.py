#!/usr/bin/env python3
"""Install Agent Forge skills into an OpenCode repository-local skill directory."""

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
    install_skills,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True, help="target repository root")
    parser.add_argument(
        "--layout",
        choices=sorted(LAYOUTS),
        default="opencode",
        help="target discovery layout (default: .opencode/skills)",
    )
    parser.add_argument("--source", type=Path, default=SKILLS_ROOT, help="Agent Forge skills directory")
    parser.add_argument("--force", action="store_true", help="replace existing skill directories")
    parser.add_argument("--dry-run", action="store_true", help="report planned installation only")
    args = parser.parse_args(argv)
    try:
        summary = install_skills(
            args.target,
            source=args.source,
            layout=args.layout,
            force=args.force,
            dry_run=args.dry_run,
        )
    except OpenCodeAdapterError as error:
        print(f"OpenCode skill installation failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
