"""Read-only detection of repository references to candidate artifact paths/hashes."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Iterable

SCHEMA_VERSION = "agent-forge-artifact-pins-0.1.0"
IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "node_modules",
}
MAX_SCAN_BYTES = 5_000_000


class ArtifactPinError(ValueError):
    """Raised when the read-only pin scan cannot be performed."""


def _relative_candidate(repo_root: Path, candidate: Path) -> Path:
    root = repo_root.resolve()
    raw = Path(candidate)
    resolved = raw.resolve() if raw.is_absolute() else (root / raw).resolve()
    try:
        relative = resolved.relative_to(root)
    except ValueError as error:
        raise ArtifactPinError(f"candidate is outside repository root: {candidate}") from error
    if not relative.parts:
        raise ArtifactPinError(f"candidate must be a file path, not repository root: {candidate}")
    return relative


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _is_text_file(path: Path) -> bool:
    try:
        if path.stat().st_size > MAX_SCAN_BYTES:
            return False
        sample = path.read_bytes()
    except OSError:
        return False
    return b"\x00" not in sample


def find_artifact_pins(
    repo_root: Path | str, candidates: Iterable[Path | str]
) -> dict[str, Any]:
    root = Path(repo_root).resolve()
    if not root.is_dir():
        raise ArtifactPinError(f"repository root is not a directory: {repo_root}")

    candidate_entries: list[dict[str, Any]] = []
    seen: set[Path] = set()
    for candidate in candidates:
        relative = _relative_candidate(root, Path(candidate))
        if relative in seen:
            continue
        seen.add(relative)
        path = root / relative
        exists = path.is_file()
        if path.exists() and not exists:
            raise ArtifactPinError(f"candidate is not a regular file: {candidate}")
        candidate_entries.append(
            {
                "path": relative.as_posix(),
                "exists": exists,
                "sha256": _sha256_file(path) if exists else None,
                "matches": [],
                "reference_files": [],
            }
        )
    if not candidate_entries:
        raise ArtifactPinError("at least one candidate path is required")

    scanned_files = 0
    skipped_files: list[dict[str, str]] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(name for name in dirnames if name not in IGNORED_DIRS)
        for filename in sorted(filenames):
            path = Path(dirpath) / filename
            relative = path.relative_to(root)
            if not _is_text_file(path):
                skipped_files.append(
                    {"path": relative.as_posix(), "reason": "binary or larger than scan limit"}
                )
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                skipped_files.append(
                    {"path": relative.as_posix(), "reason": "not UTF-8 text or unreadable"}
                )
                continue
            scanned_files += 1
            lower_text = text.lower()
            for entry in candidate_entries:
                if relative.as_posix() == entry["path"]:
                    continue
                path_needle = entry["path"]
                hash_needle = entry["sha256"]
                if path_needle not in text and (not hash_needle or hash_needle not in lower_text):
                    continue
                for line_number, line in enumerate(text.splitlines(), start=1):
                    kinds: list[str] = []
                    if path_needle in line:
                        kinds.append("path")
                    if hash_needle and hash_needle in line.lower():
                        kinds.append("hash")
                    if kinds:
                        entry["matches"].append(
                            {
                                "file": relative.as_posix(),
                                "line": line_number,
                                "kinds": kinds,
                                "text": line.strip()[:240],
                            }
                        )

    for entry in candidate_entries:
        entry["matches"].sort(key=lambda item: (item["file"], item["line"], item["kinds"]))
        entry["reference_files"] = sorted({item["file"] for item in entry["matches"]})

    return {
        "schema_version": SCHEMA_VERSION,
        "repo_root": str(root),
        "candidates": candidate_entries,
        "has_pins": any(entry["matches"] for entry in candidate_entries),
        "scanned_files": scanned_files,
        "skipped_files": sorted(skipped_files, key=lambda item: item["path"]),
    }


def render_json(report: dict[str, Any]) -> str:
    return json.dumps(report, indent=2, sort_keys=True) + "\n"
