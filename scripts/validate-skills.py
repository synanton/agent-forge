#!/usr/bin/env python3
"""Validate the portable skill directory and minimal SKILL.md metadata."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
errors = []
count = 0

for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
    if skill_dir.name.startswith("."):
        continue
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        errors.append(f"{skill_dir.relative_to(ROOT)}: missing SKILL.md")
        continue

    content = skill_file.read_text(encoding="utf-8")
    if not content.startswith("---\n"):
        errors.append(f"{skill_file.relative_to(ROOT)}: missing YAML frontmatter")
        continue

    parts = content.split("---", 2)
    if len(parts) < 3:
        errors.append(f"{skill_file.relative_to(ROOT)}: unterminated frontmatter")
        continue

    frontmatter = parts[1]
    name = re.search(r"(?m)^name:\s*([a-z0-9][a-z0-9-]*)\s*$", frontmatter)
    description = re.search(r"(?m)^description:\s*(\S.*)$", frontmatter)
    if not name:
        errors.append(f"{skill_file.relative_to(ROOT)}: missing or invalid name")
    elif name.group(1) != skill_dir.name:
        errors.append(
            f"{skill_file.relative_to(ROOT)}: name '{name.group(1)}' "
            f"does not match directory '{skill_dir.name}'"
        )
    if not description:
        errors.append(f"{skill_file.relative_to(ROOT)}: missing description")
    if len(content.strip()) <= len(parts[1].strip()) + 8:
        errors.append(f"{skill_file.relative_to(ROOT)}: no meaningful skill body")
    count += 1

if errors:
    print("Skill validation failed:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

if count == 0:
    print("No skills found.")
    sys.exit(1)

print(f"Validated {count} skill(s).")
