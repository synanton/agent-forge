"""Portable validation and canonical scope hashing for Agent Forge alignment records.

This module intentionally uses only the Python standard library. It implements a
small, strict YAML subset sufficient for the alignment-record contract in
`docs/alignment-record.md`; unsupported YAML constructs are rejected rather than
silently misread.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from typing import Any, Mapping

REQUIRED_TOP_LEVEL = {
    "schema_version",
    "status",
    "scope",
    "scope_hash",
    "source",
    "validated_at",
    "decisions_recorded",
    "open_questions",
    "evidence",
    "invalidated_by",
}
SCOPE_FIELDS = ("scope_id", "title", "in_scope", "out_of_scope", "key_constraints")
SCOPE_HASH_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
INTEGER_RE = re.compile(r"^[+-]?[0-9]+$")
RFC3339_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})$"
)


class AlignmentRecordError(ValueError):
    """Raised when an alignment record cannot be parsed or validated."""


class YamlSubsetError(AlignmentRecordError):
    """Raised when input is not valid in the supported alignment-record YAML subset."""


@dataclass(frozen=True)
class ValidationResult:
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    scope_hash: str | None
    computed_scope_hash: str | None
    reusable: bool


def _normalize(value: str) -> str:
    return unicodedata.normalize("NFC", value).strip().lower()


def canonical_scope_payload(scope: Mapping[str, Any]) -> str:
    missing = [field for field in SCOPE_FIELDS if field not in scope]
    if missing:
        raise AlignmentRecordError(f"scope missing required fields: {', '.join(missing)}")
    normalized: dict[str, Any] = {}
    for field in SCOPE_FIELDS:
        value = scope[field]
        if field in {"in_scope", "out_of_scope", "key_constraints"}:
            if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                raise AlignmentRecordError(f"scope.{field} must be a list of strings")
            normalized[field] = sorted(
                (_normalize(item) for item in value),
                key=lambda item: item.encode("utf-8"),
            )
        else:
            if not isinstance(value, str):
                raise AlignmentRecordError(f"scope.{field} must be a string")
            normalized[field] = _normalize(value)
    return json.dumps(normalized, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def compute_scope_hash(scope: Mapping[str, Any]) -> str:
    payload = canonical_scope_payload(scope)
    return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _strip_comment(line: str) -> str:
    quote: str | None = None
    escaped = False
    out: list[str] = []
    for index, char in enumerate(line):
        if escaped:
            out.append(char)
            escaped = False
            continue
        if quote == '"':
            if char == "\\":
                out.append(char)
                escaped = True
                continue
            if char == '"':
                quote = None
            out.append(char)
            continue
        if quote == "'":
            if char == "'":
                if index + 1 < len(line) and line[index + 1] == "'":
                    out.append("''")
                    continue
                quote = None
            out.append(char)
            continue
        if char in {"'", '"'}:
            quote = char
            out.append(char)
            continue
        if char == "#" and (index == 0 or line[index - 1].isspace()):
            break
        out.append(char)
    return "".join(out).rstrip()


def _split_key_value(text: str) -> tuple[str, str] | None:
    quote: str | None = None
    escaped = False
    for index, char in enumerate(text):
        if escaped:
            escaped = False
            continue
        if quote == '"':
            if char == "\\":
                escaped = True
            elif char == '"':
                quote = None
            continue
        if quote == "'":
            if char == "'":
                quote = None
            continue
        if char in {"'", '"'}:
            quote = char
            continue
        if char == ":":
            if index + 1 == len(text) or text[index + 1].isspace():
                key = text[:index].strip()
                value = text[index + 1 :].strip()
                if not key:
                    raise YamlSubsetError("empty mapping key")
                return key, value
    return None


def _parse_double_quoted(value: str, line_no: int) -> str:
    if len(value) < 2 or value[0] != '"':
        raise YamlSubsetError(f"line {line_no}: malformed double-quoted string")
    result: list[str] = []
    escaped = False
    for index in range(1, len(value)):
        char = value[index]
        if escaped:
            mapping = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\"}
            if char not in mapping:
                raise YamlSubsetError(f"line {line_no}: unsupported escape sequence \\{char}")
            result.append(mapping[char])
            escaped = False
            continue
        if char == "\\":
            escaped = True
            continue
        if char == '"':
            if index != len(value) - 1:
                raise YamlSubsetError(f"line {line_no}: trailing content after quoted string")
            return "".join(result)
        result.append(char)
    raise YamlSubsetError(f"line {line_no}: unterminated double-quoted string")


def _parse_single_quoted(value: str, line_no: int) -> str:
    if len(value) < 2 or value[-1] != "'":
        raise YamlSubsetError(f"line {line_no}: unterminated single-quoted string")
    inner = value[1:-1]
    result: list[str] = []
    index = 0
    while index < len(inner):
        if inner[index] == "'":
            if index + 1 < len(inner) and inner[index + 1] == "'":
                result.append("'")
                index += 2
                continue
            raise YamlSubsetError(f"line {line_no}: trailing content after quoted string")
        result.append(inner[index])
        index += 1
    return "".join(result)


def _parse_scalar(value: str, line_no: int) -> Any:
    text = value.strip()
    if not text:
        raise YamlSubsetError(f"line {line_no}: empty scalar")
    if text[0] == '"':
        return _parse_double_quoted(text, line_no)
    if text[0] == "'":
        return _parse_single_quoted(text, line_no)
    if text in {"null", "Null", "NULL", "~"}:
        return None
    if text in {"true", "True", "TRUE"}:
        return True
    if text in {"false", "False", "FALSE"}:
        return False
    if text == "[]":
        return []
    if text == "{}":
        return {}
    if text[0] in "[{":
        raise YamlSubsetError(f"line {line_no}: flow collections are not supported")
    if text[0] in "&*!|>":
        raise YamlSubsetError(f"line {line_no}: YAML anchors, tags and block scalars are not supported")
    if INTEGER_RE.fullmatch(text):
        return int(text)
    return text


class _YamlSubsetParser:
    def __init__(self, text: str):
        self.lines: list[tuple[int, int, str]] = []
        for line_no, raw in enumerate(text.splitlines(), start=1):
            stripped = _strip_comment(raw)
            if not stripped.strip():
                continue
            leading = stripped[: len(stripped) - len(stripped.lstrip(" \t"))]
            if "\t" in leading:
                raise YamlSubsetError(f"line {line_no}: tabs are not valid indentation")
            indent = len(leading)
            content = stripped[indent:]
            if content in {"---", "..."}:
                raise YamlSubsetError(f"line {line_no}: YAML document markers are not supported here")
            self.lines.append((line_no, indent, content))
        self.index = 0

    def parse(self) -> Any:
        if not self.lines:
            raise YamlSubsetError("empty alignment record")
        value = self._parse_block(self.lines[0][1])
        if self.index != len(self.lines):
            line_no, _, content = self.lines[self.index]
            raise YamlSubsetError(f"line {line_no}: unexpected content: {content}")
        return value

    def _parse_block(self, indent: int) -> Any:
        line_no, current_indent, content = self.lines[self.index]
        if current_indent != indent:
            raise YamlSubsetError(f"line {line_no}: inconsistent indentation")
        if content == "-" or content.startswith("- "):
            return self._parse_list(indent)
        return self._parse_mapping(indent)

    def _parse_mapping(self, indent: int) -> dict[str, Any]:
        result: dict[str, Any] = {}
        while self.index < len(self.lines):
            line_no, current_indent, content = self.lines[self.index]
            if current_indent < indent:
                break
            if current_indent > indent:
                raise YamlSubsetError(f"line {line_no}: unexpected indentation")
            if content == "-" or content.startswith("- "):
                break
            pair = _split_key_value(content)
            if pair is None:
                raise YamlSubsetError(f"line {line_no}: expected key: value")
            key, remainder = pair
            if key in result:
                raise YamlSubsetError(f"line {line_no}: duplicate key {key!r}")
            self.index += 1
            if remainder == "":
                if self.index < len(self.lines) and self.lines[self.index][1] > indent:
                    value = self._parse_block(self.lines[self.index][1])
                else:
                    value = None
            else:
                value = _parse_scalar(remainder, line_no)
            result[key] = value
        return result

    def _parse_list(self, indent: int) -> list[Any]:
        result: list[Any] = []
        while self.index < len(self.lines):
            line_no, current_indent, content = self.lines[self.index]
            if current_indent < indent:
                break
            if current_indent > indent:
                raise YamlSubsetError(f"line {line_no}: unexpected indentation")
            if not (content == "-" or content.startswith("- ")):
                break
            remainder = content[1:].lstrip()
            if remainder == "":
                self.index += 1
                if self.index < len(self.lines) and self.lines[self.index][1] > indent:
                    result.append(self._parse_block(self.lines[self.index][1]))
                else:
                    result.append(None)
                continue
            pair = _split_key_value(remainder) if remainder[0] not in {'"', "'"} else None
            if pair is None:
                result.append(_parse_scalar(remainder, line_no))
                self.index += 1
                continue
            key, first_remainder = pair
            item: dict[str, Any] = {}
            self.index += 1
            if first_remainder == "":
                if self.index < len(self.lines) and self.lines[self.index][1] > indent:
                    item[key] = self._parse_block(self.lines[self.index][1])
                else:
                    item[key] = None
            else:
                item[key] = _parse_scalar(first_remainder, line_no)
            if self.index < len(self.lines) and self.lines[self.index][1] > indent:
                extra_indent = self.lines[self.index][1]
                extra = self._parse_mapping(extra_indent)
                for extra_key, extra_value in extra.items():
                    if extra_key in item:
                        raise YamlSubsetError(
                            f"line {line_no}: duplicate key {extra_key!r} in list mapping"
                        )
                    item[extra_key] = extra_value
            result.append(item)
        return result


def parse_record_text(text: str) -> Any:
    stripped = text.lstrip()
    if stripped.startswith("{"):
        try:
            return json.loads(text)
        except json.JSONDecodeError as error:
            raise YamlSubsetError(f"invalid JSON alignment record: {error}") from error
    return _YamlSubsetParser(text).parse()


def parse_record_file(path: Path) -> Any:
    return parse_record_text(Path(path).read_text(encoding="utf-8"))


def _validate_timestamp(value: Any, field_name: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not RFC3339_RE.fullmatch(value):
        errors.append(f"{field_name} must be an RFC 3339 timestamp with timezone")
        return
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00").replace("z", "+00:00"))
    except ValueError:
        errors.append(f"{field_name} is not a valid RFC 3339 timestamp")
        return
    if parsed.tzinfo is None:
        errors.append(f"{field_name} must include a timezone offset")


def _validate_string_list(value: Any, field_name: str, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append(f"{field_name} must be a list")
        return
    for index, item in enumerate(value):
        if not isinstance(item, str):
            errors.append(f"{field_name}[{index}] must be a string")
        elif not item.strip():
            errors.append(f"{field_name}[{index}] must be non-empty")


def _validate_named_entries(
    value: Any,
    field_name: str,
    required_fields: tuple[str, ...],
    errors: list[str],
    seen_ids: set[str],
) -> None:
    if not isinstance(value, list):
        errors.append(f"{field_name} must be a list")
        return
    for index, item in enumerate(value):
        if not isinstance(item, Mapping):
            errors.append(f"{field_name}[{index}] must be a mapping")
            continue
        for key in required_fields:
            field_value = item.get(key)
            if not isinstance(field_value, str) or not field_value.strip():
                errors.append(f"{field_name}[{index}].{key} must be a non-empty string")
        item_id = item.get("id")
        if isinstance(item_id, str) and item_id.strip():
            if item_id in seen_ids:
                errors.append(f"duplicate decision/question id {item_id!r}")
            seen_ids.add(item_id)


def validate_record(
    record: Any,
    *,
    current_scope: Mapping[str, Any] | None = None,
    allow_invalidated: bool = False,
    allow_trivial: bool = False,
) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []
    computed_hash: str | None = None
    stored_hash: str | None = None

    if not isinstance(record, Mapping):
        return ValidationResult(
            errors=("alignment record must be a mapping",),
            warnings=(),
            scope_hash=None,
            computed_scope_hash=None,
            reusable=False,
        )

    unknown_top_level = sorted(set(record) - REQUIRED_TOP_LEVEL)
    if unknown_top_level:
        errors.append(f"unknown top-level fields: {', '.join(unknown_top_level)}")
    missing_top_level = sorted(REQUIRED_TOP_LEVEL - set(record))
    if missing_top_level:
        errors.append(f"missing required fields: {', '.join(missing_top_level)}")

    if record.get("schema_version") != 1 or isinstance(record.get("schema_version"), bool):
        errors.append("schema_version must be integer 1")
    status = record.get("status")
    if status not in {"complete", "invalidated"}:
        errors.append("status must be 'complete' or 'invalidated'")
    if status == "invalidated" and not allow_invalidated:
        errors.append("record status is 'invalidated' and must not be reused")

    source = record.get("source")
    if not isinstance(source, str) or not source.strip():
        errors.append("source must be a non-empty string")
    elif source != "engineering-grilling":
        errors.append("source must be 'engineering-grilling' (the designated writer)")

    _validate_timestamp(record.get("validated_at"), "validated_at", errors)

    scope = record.get("scope")
    if not isinstance(scope, Mapping):
        errors.append("scope must be a mapping")
    else:
        unknown_scope = sorted(set(scope) - set(SCOPE_FIELDS))
        if unknown_scope:
            errors.append(f"unknown scope fields: {', '.join(unknown_scope)}")
        missing_scope = [field for field in SCOPE_FIELDS if field not in scope]
        if missing_scope:
            errors.append(f"scope missing required fields: {', '.join(missing_scope)}")
        else:
            for field in ("scope_id", "title"):
                value = scope.get(field)
                if not isinstance(value, str) or not value.strip():
                    errors.append(f"scope.{field} must be a non-empty string")
            for field in ("in_scope", "out_of_scope", "key_constraints"):
                _validate_string_list(scope.get(field), f"scope.{field}", errors)
            if not any(error.startswith("scope.") for error in errors):
                try:
                    computed_hash = compute_scope_hash(scope)
                except AlignmentRecordError as error:
                    errors.append(str(error))

    stored_hash_value = record.get("scope_hash")
    if not isinstance(stored_hash_value, str) or not SCOPE_HASH_RE.fullmatch(stored_hash_value):
        errors.append("scope_hash must match 'sha256:' followed by 64 lowercase hex characters")
    else:
        stored_hash = stored_hash_value
        if computed_hash is not None and stored_hash != computed_hash:
            errors.append(
                f"scope_hash mismatch: record has {stored_hash}, computed {computed_hash}"
            )

    if current_scope is not None:
        current = current_scope.get("scope") if isinstance(current_scope, Mapping) and "scope" in current_scope else current_scope
        if not isinstance(current, Mapping):
            errors.append("current scope must be a mapping")
        else:
            try:
                current_hash = compute_scope_hash(current)
            except AlignmentRecordError as error:
                errors.append(f"current scope invalid: {error}")
            else:
                if stored_hash is not None and current_hash != stored_hash:
                    errors.append(
                        f"current scope does not match record: record {stored_hash}, current {current_hash}"
                    )

    seen_ids: set[str] = set()
    _validate_named_entries(
        record.get("decisions_recorded"),
        "decisions_recorded",
        ("id", "summary", "evidence"),
        errors,
        seen_ids,
    )
    _validate_named_entries(
        record.get("open_questions"),
        "open_questions",
        ("id", "question", "impact"),
        errors,
        seen_ids,
    )

    evidence = record.get("evidence")
    if not isinstance(evidence, list):
        errors.append("evidence must be a list")
    else:
        for index, item in enumerate(evidence):
            if not isinstance(item, Mapping):
                errors.append(f"evidence[{index}] must be a mapping")
                continue
            for key in ("type", "summary"):
                field_value = item.get(key)
                if not isinstance(field_value, str) or not field_value.strip():
                    errors.append(f"evidence[{index}].{key} must be a non-empty string")

    if status == "complete":
        if not allow_trivial:
            has_decisions = isinstance(record.get("decisions_recorded"), list) and len(record["decisions_recorded"]) > 0
            has_questions = isinstance(record.get("open_questions"), list) and len(record["open_questions"]) > 0
            if not has_decisions and not has_questions:
                errors.append(
                    "complete non-trivial record requires at least one recorded decision or open question "
                    "(use --allow-trivial only for genuinely trivial scope)"
                )
        if not isinstance(evidence, list) or len(evidence) == 0:
            errors.append("complete record requires at least one evidence entry")
        if record.get("invalidated_by") is not None:
            errors.append("complete record must have invalidated_by: null")
    elif status == "invalidated":
        invalidated_by = record.get("invalidated_by")
        if not isinstance(invalidated_by, Mapping):
            errors.append("invalidated record requires invalidated_by mapping")
        else:
            allowed = {"at", "reason", "changed_fields"}
            unknown = sorted(set(invalidated_by) - allowed)
            if unknown:
                errors.append(f"invalidated_by has unknown fields: {', '.join(unknown)}")
            _validate_timestamp(invalidated_by.get("at"), "invalidated_by.at", errors)
            reason = invalidated_by.get("reason")
            if not isinstance(reason, str) or not reason.strip():
                errors.append("invalidated_by.reason must be a non-empty string")
            changed = invalidated_by.get("changed_fields")
            if not isinstance(changed, list) or not changed:
                errors.append("invalidated_by.changed_fields must be a non-empty list")
            else:
                _validate_string_list(changed, "invalidated_by.changed_fields", errors)
        if record.get("decisions_recorded") == [] and record.get("open_questions") == []:
            warnings.append("record has no recorded decisions or open questions")

    reusable = not errors and status == "complete"
    return ValidationResult(
        errors=tuple(errors),
        warnings=tuple(warnings),
        scope_hash=stored_hash,
        computed_scope_hash=computed_hash,
        reusable=reusable,
    )
