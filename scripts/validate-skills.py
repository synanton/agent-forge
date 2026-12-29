#!/usr/bin/env python3
"""Validate portable skill structure; workflow metadata is advisory during migration."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
ERRORS = []
WARNINGS = []
COUNT = 0

WORKFLOW_KEYS = {"triggers", "preconditions", "outputs", "failure_modes"}
FAILURE_MODES = {
    "block",
    "request_alignment",
    "escalate",
    "record_open_question",
}


def workflow_warnings(frontmatter, relative_path):
    """Report metadata gaps without making optional workflow metadata a hard error."""
    lines = frontmatter.splitlines()
    workflow_index = next(
        (i for i, line in enumerate(lines) if re.match(r"^workflow:\s*$", line)),
        None,
    )
    if workflow_index is None:
        WARNINGS.append(
            f"{relative_path}: optional workflow metadata is absent; "
            "router coverage may be limited"
        )
        return

    block = []
    for line in lines[workflow_index + 1:]:
        if line.strip() and not line.startswith((" ", "\t", "#")):
            break
        block.append(line)

    found = set()
    for line in block:
        match = re.match(r"^  ([a-zA-Z0-9_-]+):(?:\s|$)", line)
        if match:
            key = match.group(1)
            found.add(key)
            if key not in WORKFLOW_KEYS:
                WARNINGS.append(
                    f"{relative_path}: unknown workflow key '{key}'"
                )

    for key in sorted(WORKFLOW_KEYS - found):
        WARNINGS.append(
            f"{relative_path}: workflow key '{key}' is absent (recommended)"
        )

    if "failure_modes" in found:
        failure_index = next(
            (i for i, line in enumerate(block)
             if re.match(r"^  failure_modes:\s*$", line)),
            None,
        )
        values = []
        if failure_index is not None:
            for line in block[failure_index + 1:]:
                if line.strip() and not line.startswith((" ", "\t", "#")):
                    break
                item = re.match(r"^    -\s*([a-zA-Z0-9_-]+)\s*(?:#.*)?$", line)
                if item:
                    values.append(item.group(1))
        if not values:
            WARNINGS.append(
                f"{relative_path}: workflow.failure_modes has no recognized list values"
            )
        for value in values:
            if value not in FAILURE_MODES:
                WARNINGS.append(
                    f"{relative_path}: unknown failure mode '{value}'; "
                    f"allowed: {', '.join(sorted(FAILURE_MODES))}"
                )


for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
    if skill_dir.name.startswith("."):
        continue
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        ERRORS.append(f"{skill_dir.relative_to(ROOT)}: missing SKILL.md")
        continue

    content = skill_file.read_text(encoding="utf-8")
    if not content.startswith("---\n"):
        ERRORS.append(f"{skill_file.relative_to(ROOT)}: missing YAML frontmatter")
        continue

    parts = content.split("---", 2)
    if len(parts) < 3:
        ERRORS.append(f"{skill_file.relative_to(ROOT)}: unterminated frontmatter")
        continue

    frontmatter = parts[1]
    name = re.search(r"(?m)^name:\s*([a-z0-9][a-z0-9-]*)\s*$", frontmatter)
    description = re.search(r"(?m)^description:\s*(\S.*)$", frontmatter)
    if not name:
        ERRORS.append(f"{skill_file.relative_to(ROOT)}: missing or invalid name")
    elif name.group(1) != skill_dir.name:
        ERRORS.append(
            f"{skill_file.relative_to(ROOT)}: name '{name.group(1)}' "
            f"does not match directory '{skill_dir.name}'"
        )
    if not description:
        ERRORS.append(f"{skill_file.relative_to(ROOT)}: missing description")
    if len(content.strip()) <= len(parts[1].strip()) + 8:
        ERRORS.append(f"{skill_file.relative_to(ROOT)}: no meaningful skill body")

    workflow_warnings(frontmatter, skill_file.relative_to(ROOT))
    COUNT += 1

if ERRORS:
    print("Skill validation failed:")
    for error in ERRORS:
        print(f"- {error}")
    sys.exit(1)

if COUNT == 0:
    print("No skills found.")
    sys.exit(1)

print(f"Validated {COUNT} skill(s).")
if WARNINGS:
    print(f"Workflow metadata warnings ({len(WARNINGS)}):")
    for warning in WARNINGS:
        print(f"- {warning}")
