"""OpenCode skill installation and clean-environment discovery verification."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "skills"
LAYOUTS = {
    "opencode": Path(".opencode") / "skills",
    "agents": Path(".agents") / "skills",
}


class OpenCodeAdapterError(ValueError):
    """Raised when OpenCode skill installation or verification fails."""


def discover_skill_dirs(source: Path = SKILLS_ROOT) -> list[Path]:
    source = Path(source)
    if not source.is_dir():
        raise OpenCodeAdapterError(f"skills source directory does not exist: {source}")
    skill_dirs = sorted(
        path for path in source.iterdir() if path.is_dir() and (path / "SKILL.md").is_file()
    )
    if not skill_dirs:
        raise OpenCodeAdapterError(f"no skills with SKILL.md found under {source}")
    return skill_dirs


def read_skill_metadata(skill_file: Path) -> dict[str, str]:
    text = Path(skill_file).read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise OpenCodeAdapterError(f"{skill_file}: missing YAML frontmatter")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise OpenCodeAdapterError(f"{skill_file}: unterminated frontmatter")
    frontmatter, body = parts[1], parts[2]
    name_match = re.search(r"(?m)^name:\s*(.+?)\s*$", frontmatter)
    description_match = re.search(r"(?m)^description:\s*(.+?)\s*$", frontmatter)
    if not name_match or not description_match:
        raise OpenCodeAdapterError(f"{skill_file}: frontmatter requires name and description")
    name = name_match.group(1).strip().strip('"').strip("'")
    description = description_match.group(1).strip().strip('"').strip("'")
    skill_id = Path(skill_file).parent.name
    if name != skill_id:
        raise OpenCodeAdapterError(
            f"{skill_file}: frontmatter name {name!r} does not match directory id {skill_id!r}"
        )
    if not description:
        raise OpenCodeAdapterError(f"{skill_file}: description must be non-empty")
    return {"id": skill_id, "name": name, "description": description, "body": body.strip()}


def install_skills(
    target_root: Path,
    *,
    source: Path = SKILLS_ROOT,
    layout: str = "opencode",
    force: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    if layout not in LAYOUTS:
        raise OpenCodeAdapterError(f"unknown layout {layout!r}; expected one of {sorted(LAYOUTS)}")
    target_root = Path(target_root)
    if not target_root.is_dir():
        raise OpenCodeAdapterError(f"target repository directory does not exist: {target_root}")
    target_base = target_root / LAYOUTS[layout]
    skill_dirs = discover_skill_dirs(source)
    installed: list[dict[str, str]] = []
    for skill_dir in skill_dirs:
        metadata = read_skill_metadata(skill_dir / "SKILL.md")
        destination = target_base / metadata["id"]
        if destination.exists():
            if not force:
                raise OpenCodeAdapterError(
                    f"skill destination already exists (use --force to replace): {destination}"
                )
        installed.append(
            {
                "id": metadata["id"],
                "description": metadata["description"],
                "source": str(skill_dir),
                "destination": str(destination),
            }
        )
        if dry_run:
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            shutil.rmtree(destination)
        shutil.copytree(
            skill_dir,
            destination,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    return {
        "layout": layout,
        "target_root": str(target_root.resolve()),
        "target_base": str(target_base),
        "skills_root": str(Path(source).resolve()),
        "dry_run": dry_run,
        "installed": installed,
    }


def _isolated_environment(home: Path) -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "HOME": str(home),
            "XDG_CONFIG_HOME": str(home / ".config"),
            "XDG_DATA_HOME": str(home / ".local" / "share"),
            "XDG_CACHE_HOME": str(home / ".cache"),
            "XDG_STATE_HOME": str(home / ".local" / "state"),
        }
    )
    for key in (
        "OPENCODE_CONFIG",
        "OPENCODE_CONFIG_CONTENT",
        "OPENCODE_DISABLE_PROJECT_CONFIG",
        "OPENCODE_DISABLE_EXTERNAL_SKILLS",
        "OPENCODE_DISABLE_CLAUDE_CODE_SKILLS",
    ):
        env.pop(key, None)
    return env


def _run_command(
    command: list[str], *, cwd: Path, env: dict[str, str], timeout: float
) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            command,
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as error:
        raise OpenCodeAdapterError(f"OpenCode executable not found: {command[0]}") from error
    except subprocess.TimeoutExpired as error:
        raise OpenCodeAdapterError(f"OpenCode command timed out after {timeout}s") from error


def verify_layout(
    opencode_bin: str = "opencode",
    *,
    layout: str = "opencode",
    source: Path = SKILLS_ROOT,
    timeout: float = 30.0,
) -> dict[str, Any]:
    if layout not in LAYOUTS:
        raise OpenCodeAdapterError(f"unknown layout {layout!r}; expected one of {sorted(LAYOUTS)}")
    skill_dirs = discover_skill_dirs(source)
    expected = {
        skill_dir.name: read_skill_metadata(skill_dir / "SKILL.md") for skill_dir in skill_dirs
    }
    with tempfile.TemporaryDirectory(prefix=f"agent-forge-opencode-{layout}-") as temp:
        root = Path(temp)
        home = root / "home"
        repo = root / "repo"
        home.mkdir()
        repo.mkdir()
        install_info = install_skills(repo, source=source, layout=layout)
        env = _isolated_environment(home)
        version_proc = _run_command([opencode_bin, "--version"], cwd=repo, env=env, timeout=timeout)
        if version_proc.returncode != 0:
            raise OpenCodeAdapterError(
                f"opencode --version failed ({version_proc.returncode}): "
                f"{version_proc.stdout}{version_proc.stderr}"
            )
        skill_proc = _run_command(
            [opencode_bin, "debug", "skill"], cwd=repo, env=env, timeout=timeout
        )
        if skill_proc.returncode != 0:
            raise OpenCodeAdapterError(
                f"opencode debug skill failed ({skill_proc.returncode}): "
                f"{skill_proc.stdout}{skill_proc.stderr}"
            )
        try:
            discovered = json.loads(skill_proc.stdout)
        except json.JSONDecodeError as error:
            raise OpenCodeAdapterError(
                f"opencode debug skill did not emit JSON: {error}\n{skill_proc.stdout}\n{skill_proc.stderr}"
            ) from error
        if not isinstance(discovered, list):
            raise OpenCodeAdapterError("opencode debug skill output must be a JSON list")
        by_name = {
            item.get("name"): item for item in discovered if isinstance(item, dict) and item.get("name")
        }
        checks: dict[str, dict[str, Any]] = {}
        errors: list[str] = []
        unexpected = sorted(
            name
            for name in by_name
            if name != "customize-opencode" and name not in expected
        )
        for name in unexpected:
            errors.append(f"{name}: unexpected project skill discovered in isolated environment")
        for skill_id, metadata in expected.items():
            entry = by_name.get(skill_id)
            expected_location = (Path(install_info["target_base"]) / skill_id / "SKILL.md").resolve()
            check = {
                "discovered": entry is not None,
                "description_matches": False,
                "location_matches": False,
                "content_matches": False,
            }
            if entry is None:
                errors.append(f"{skill_id}: not discovered by opencode debug skill")
            else:
                check["description_matches"] = entry.get("description") == metadata["description"]
                if not check["description_matches"]:
                    errors.append(f"{skill_id}: discovered description differs from SKILL.md frontmatter")
                try:
                    actual_location = Path(str(entry.get("location", ""))).resolve()
                except OSError:
                    actual_location = None
                check["location_matches"] = actual_location == expected_location
                if not check["location_matches"]:
                    errors.append(
                        f"{skill_id}: discovered location {entry.get('location')!r} "
                        f"does not match {str(expected_location)!r}"
                    )
                check["content_matches"] = str(entry.get("content", "")).strip() == metadata["body"]
                if not check["content_matches"]:
                    errors.append(f"{skill_id}: discovered content differs from SKILL.md body")
            checks[skill_id] = check
        return {
            "layout": layout,
            "opencode_version": version_proc.stdout.strip(),
            "target_base": install_info["target_base"],
            "expected_skill_ids": sorted(expected),
            "discovered_skill_ids": sorted(
                name for name in by_name if name != "customize-opencode"
            ),
            "checks": checks,
            "errors": errors,
            "passed": not errors,
        }


def verify_adapter(
    opencode_bin: str = "opencode",
    *,
    layouts: tuple[str, ...] = ("opencode", "agents"),
    source: Path = SKILLS_ROOT,
    timeout: float = 30.0,
) -> dict[str, Any]:
    results = [
        verify_layout(opencode_bin, layout=layout, source=source, timeout=timeout)
        for layout in layouts
    ]
    return {
        "opencode_bin": opencode_bin,
        "layouts": results,
        "passed": all(result["passed"] for result in results),
    }
