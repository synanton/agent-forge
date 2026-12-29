#!/usr/bin/env python3
"""Validate portable skill structure and optional workflow metadata."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
ERRORS = []
WARNINGS = []
COUNT = 0

WORKFLOW_KEYS = {"triggers", "preconditions", "outputs", "failure_modes"}
LIST_KEYS = {"triggers", "outputs", "failure_modes"}
FAILURE_MODES = {"block", "request_alignment", "escalate", "record_open_question"}


def is_string_scalar(value):
    """Reject YAML values that resolve to non-string scalar or collection types."""
    if value.startswith(('"', "'")):
        return len(value) >= 2 and value[-1:] == value[:1]
    if value.lower() in {"null", "true", "false", "~"}:
        return False
    if re.fullmatch(r"[-+]?(?:[0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(?:[eE][-+]?\\d+)?", value):
        return False
    if value.startswith(("[", "{", "&", "*", "!", "|", ">")) or ": " in value:
        return False
    return bool(value)


def workflow_warnings(frontmatter, relative_path):
    """Warn on optional/unknown metadata; reject malformed recognized values."""
    lines = frontmatter.splitlines()
    workflow_index = next(
        (i for i, line in enumerate(lines) if re.match(r"^workflow:", line)),
        None,
    )
    if workflow_index is None:
        WARNINGS.append(
            f"{relative_path}: optional workflow metadata is absent; "
            "router coverage may be limited"
        )
        return

    if not re.fullmatch(r"workflow:\s*", lines[workflow_index]):
        ERRORS.append(f"{relative_path}: workflow must be a YAML mapping")
        return

    block = []
    for line in lines[workflow_index + 1:]:
        if line.strip() and not line.startswith((" ", "\t", "#")):
            break
        block.append(line)

    found = set()
    values = {}
    for i, line in enumerate(block):
        key_match = re.match(r"^  ([a-zA-Z0-9_-]+):(.*)$", line)
        if not key_match:
            continue
        key, tail = key_match.group(1), key_match.group(2).strip()
        found.add(key)
        if key not in WORKFLOW_KEYS:
            WARNINGS.append(f"{relative_path}: unknown workflow key '{key}'")
            continue

        if key in LIST_KEYS:
            if tail:
                ERRORS.append(
                    f"{relative_path}: workflow.{key} must be a YAML block list"
                )
                continue
            items = []
            j = i + 1
            while j < len(block):
                candidate = block[j]
                if candidate.strip() and not candidate.startswith((" ", "\t", "#")):
                    break
                if re.match(r"^  [a-zA-Z0-9_-]+:", candidate):
                    break
                if not candidate.strip() or candidate.lstrip().startswith("#"):
                    j += 1
                    continue
                item = re.match(r"^    -\s+(.+?)\s*(?:#.*)?$", candidate)
                if not item:
                    ERRORS.append(
                        f"{relative_path}: malformed workflow.{key} list item: {candidate.strip()}"
                    )
                else:
                    value = item.group(1).strip()
                    if value.startswith(('"', "'")) and value[-1:] == value[:1]:
                        value = value[1:-1]
                    if not is_string_scalar(value):
                        ERRORS.append(
                            f"{relative_path}: workflow.{key} entries must be string scalars"
                        )
                    else:
                        items.append(value)
                j += 1
            values[key] = items

        elif key == "preconditions":
            if tail:
                ERRORS.append(
                    f"{relative_path}: workflow.preconditions must be a YAML mapping"
                )
                continue
            j = i + 1
            while j < len(block):
                candidate = block[j]
                if candidate.strip() and not candidate.startswith((" ", "\t", "#")):
                    break
                if re.match(r"^  [a-zA-Z0-9_-]+:", candidate):
                    break
                sub = re.match(r"^    ([a-zA-Z0-9_-]+):(.*)$", candidate)
                if sub:
                    subkey, subtail = sub.group(1), sub.group(2).strip()
                    if subkey == "requires":
                        if subtail:
                            ERRORS.append(
                                f"{relative_path}: workflow.preconditions.requires must be a YAML block list"
                            )
                        else:
                            k = j + 1
                            while k < len(block):
                                entry = block[k]
                                if entry.strip() and not entry.startswith((" ", "\t", "#")):
                                    break
                                if re.match(r"^  [a-zA-Z0-9_-]+:", entry):
                                    break
                                if re.match(r"^    [a-zA-Z0-9_-]+:", entry):
                                    break
                                if entry.strip() and not entry.lstrip().startswith("#"):
                                    item = re.match(r"^      -\s+(.+?)\s*(?:#.*)?$", entry)
                                    if not item or not is_string_scalar(item.group(1).strip().strip('"').strip("'")):
                                        ERRORS.append(
                                            f"{relative_path}: workflow.preconditions.requires entries must be string scalars"
                                        )
                                k += 1
                            j = k - 1
                    elif subkey == "alignment":
                        alignment_value = subtail.strip('"').strip("'")
                        if not is_string_scalar(alignment_value):
                            ERRORS.append(
                                f"{relative_path}: workflow.preconditions.alignment must be a string scalar"
                            )
                    else:
                        WARNINGS.append(
                            f"{relative_path}: unknown workflow.preconditions key '{subkey}'"
                        )
                        if not subtail:
                            ERRORS.append(
                                f"{relative_path}: workflow.preconditions.{subkey} must have a value"
                            )
                elif candidate.strip() and not candidate.lstrip().startswith("#"):
                    ERRORS.append(
                        f"{relative_path}: malformed workflow.preconditions entry: {candidate.strip()}"
                    )
                j += 1

    for key in sorted(WORKFLOW_KEYS - found):
        WARNINGS.append(
            f"{relative_path}: workflow key '{key}' is absent (recommended)"
        )

    for value in values.get("failure_modes", []):
        if value not in FAILURE_MODES:
            ERRORS.append(
                f"{relative_path}: invalid workflow.failure_modes value '{value}'; "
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
    if WARNINGS:
        print(f"Workflow metadata warnings ({len(WARNINGS)}):")
        for warning in WARNINGS:
            print(f"- {warning}")
    sys.exit(1)

if COUNT == 0:
    print("No skills found.")
    sys.exit(1)

print(f"Validated {COUNT} skill(s).")
if WARNINGS:
    print(f"Workflow metadata warnings ({len(WARNINGS)}):")
    for warning in WARNINGS:
        print(f"- {warning}")
