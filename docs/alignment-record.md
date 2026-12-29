# Alignment Record Contract

## Purpose and status

An alignment record is a short-lived coordination artifact produced by `engineering-grilling` for a non-trivial task. It lets downstream skills determine whether the current task scope was discussed and whether material decisions or open questions were recorded.

It is not durable project documentation, an approval system, or a security boundary. Durable accepted knowledge belongs in the owning repository's glossary, ADRs, contracts, or specification.

## Storage and lifecycle

Store records at:

```text
.agent-forge/state/alignment/<scope-id>.yaml
```

The directory is gitignored and must not be committed. Reuse is limited to the same working copy: this storage does not provide cross-machine, cross-agent, or CI reuse. If the record is unavailable in another environment, use the committed decisions and authoritative documents as context and reconfirm alignment when required; do not imply that the ephemeral record travelled with them.

Lifecycle:

1. **Create:** `engineering-grilling` creates the record after structured alignment and human confirmation of recorded decisions/questions.
2. **Reuse:** downstream skills may reuse it while `status: complete`, the canonical scope hash matches, the context is still current, and no recorded decision has been overturned.
3. **Invalidate:** invalidate when any canonical scope input changes: `scope.scope_id`, `scope.title`, any entry in `scope.in_scope`, any entry in `scope.out_of_scope`, or any entry in `scope.key_constraints`. A changed canonical hash is an observable mismatch and the record must not be reused. Also invalidate when a recorded material decision is explicitly overturned, even if the scope fields are unchanged. Set `status: invalidated` and populate `invalidated_by`; re-run grilling for the changed scope or decision.
4. **Close:** before closing the task, confirm accepted decisions have been promoted to the owning repository's glossary, ADR, contract, or specification. Then discard the ephemeral record; do not commit it. The record itself is not project history.

A record's timestamp is a freshness signal, not a fixed TTL. Reconfirm when elapsed time or changed repository/product context makes the decisions potentially stale; this is a judgment call, not a deterministic age threshold.

## Schema

Version 1 uses this YAML shape:

```yaml
schema_version: 1
status: complete # complete | invalidated
scope:
  scope_id: customer-onboarding
  title: Customer onboarding redesign
  in_scope:
    - Define onboarding completion criteria
    - Clarify customer identity during signup
  out_of_scope:
    - Billing migration
    - Legacy account cleanup
  key_constraints:
    - Preserve existing public API
    - No change to authentication provider
scope_hash: "sha256:<64 lowercase hex characters>"
source: engineering-grilling
validated_at: "2026-12-29T12:00:00Z"
decisions_recorded:
  - id: D-01
    summary: "Completion requires verified customer identity."
    evidence: "Explicitly confirmed during structured grilling."
open_questions:
  - id: Q-01
    question: "Can an invited user resume onboarding on another device?"
    impact: "Affects session and recovery behavior."
evidence:
  - type: human-confirmation
    summary: "The user confirmed D-01 and identified Q-01 as unresolved."
invalidated_by: null
```

Required fields:
- `schema_version`: integer schema version.
- `status`: `complete` or `invalidated`.
- `scope`: the five canonical fields below.
- `scope_hash`: SHA-256 digest of the canonical scope payload.
- `source`: provenance; the designated writer is `engineering-grilling`.
- `validated_at`: RFC 3339 timestamp.
- `decisions_recorded`: accepted decisions with a summary and evidence; use an empty list only for a genuinely trivial scope.
- `open_questions`: unresolved questions with impact; an empty list is allowed when grilling established that none remain.
- `evidence`: concise evidence that structured grilling and confirmation occurred.
- `invalidated_by`: null while complete; otherwise an object containing `at`, `reason`, and `changed_fields`.

For non-trivial scope, a complete record must contain at least one recorded decision or open question and at least one meaningful evidence entry. A record with no decisions, no open questions, or no evidence is treated as untrusted for non-trivial work.

## Canonical scope hash

Hash exactly these fields from `scope`:

- `scope_id`
- `title`
- `in_scope`
- `out_of_scope`
- `key_constraints`

Canonicalization algorithm:

1. Normalize every string to Unicode NFC.
2. Trim leading/trailing whitespace and lowercase each string.
3. Normalize each list entry the same way, then sort each list lexicographically by its normalized UTF-8 string. Do not deduplicate entries.
4. Build a JSON object with the five field names above. Serialize as UTF-8 JSON with keys sorted lexicographically, no insignificant whitespace, and non-ASCII characters preserved (equivalent to `ensure_ascii=false`, separators `(',', ':')`).
5. Compute SHA-256 over those exact UTF-8 bytes. Store as `sha256:<hex>`.

Do not include decisions, evidence, timestamps, status, or source in the hash. They do not define task scope.

### Worked example

Input scope:

```yaml
scope_id: customer-onboarding
title: Customer onboarding redesign
in_scope:
  - Define onboarding completion criteria
  - Clarify customer identity during signup
out_of_scope:
  - Billing migration
  - Legacy account cleanup
key_constraints:
  - Preserve existing public API
  - No change to authentication provider
```

Canonical UTF-8 JSON (shown on one line):

```json
{"in_scope":["clarify customer identity during signup","define onboarding completion criteria"],"key_constraints":["no change to authentication provider","preserve existing public api"],"out_of_scope":["billing migration","legacy account cleanup"],"scope_id":"customer-onboarding","title":"customer onboarding redesign"}
```

Expected digest:

```text
sha256:de3a6dd710cf545d58a4cdb125d1fc74fa1c850ee628196759b2b935e968b005
```

A downstream skill recomputes this digest from the current task scope. A mismatch means the record does not describe the current scope.


## Validator

An independently executable validator lives at `scripts/validate-alignment-record.py`.
It uses only the Python standard library and supports the strict YAML subset used by
this contract (or JSON input).

```bash
python3 scripts/validate-alignment-record.py <record.yaml>
python3 scripts/validate-alignment-record.py <record.yaml> --scope <current-scope.yaml> --json
```

Options:
- `--scope <path>`: compare the record hash against a current scope file containing the
  five canonical scope fields (or a record-shaped object with a `scope` mapping).
- `--allow-invalidated`: validate structure/hash of an invalidated record without requiring
  reuse; such a record still reports `reusable: false`.
- `--allow-trivial`: allow empty `decisions_recorded` and `open_questions` for a genuinely
  trivial scope; evidence is still required.
- `--json`: emit a machine-readable report.

Exit code is `0` only when the record is structurally valid, hash-consistent, scope-consistent
when `--scope` is supplied, and reusable (`status: complete`, unless `--allow-invalidated`).
Malformed YAML, missing/invalid fields, duplicate IDs, invalid timestamps, invalidated records
by default, non-trivial records with no decisions/questions/evidence, and hash/scope mismatches
fail with a nonzero exit code.

The validator checks contract consistency. It does not prove human confirmation or record
authorship; those remain workflow trust conventions. Run its tests with
`python3 -m unittest discover -s tests -p "test_alignment_record.py" -v` (or the
repository-wide `python3 -m unittest discover -s tests -v`).

## Workflow trust convention (not a security guarantee)

- `engineering-grilling` is the only designated workflow writer.
- Downstream skills treat a record as untrusted if its provenance/evidence is missing, its scope hash differs, its status is invalidated, or its content is implausible for a non-trivial task.
- `source: engineering-grilling` is not proof of authorship. Evidence such as recorded decisions, open questions, and confirmation notes is a plausibility check, not cryptographic proof.
- A Markdown skill cannot enforce who created or edited a file, prevent an agent from fabricating evidence, or provide tamper resistance. Stronger guarantees require runtime permissions, signed artifacts, or an external trusted state service; those are outside Phase 1.

When a record is untrusted, do not repair or self-certify it. Request reconfirmation through `engineering-grilling`.

## Invalidation example

```yaml
status: invalidated
invalidated_by:
  at: "2026-12-29T13:15:00Z"
  reason: "The scope now includes migration of legacy accounts."
  changed_fields:
    - scope.in_scope
```

Create a new aligned record for the revised scope. Do not overwrite the old record's meaning without recording why it was invalidated.
