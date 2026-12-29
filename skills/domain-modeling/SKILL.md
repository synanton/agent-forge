---
name: domain-modeling
description: Use when changing domain concepts, terminology, business rules, entity relationships, events, or invariants; align the change with authoritative domain documentation and code.
workflow:
  triggers:
    - "A change affects domain concepts, terminology, business rules, relationships, events, or invariants."
  preconditions:
    alignment: "required for non-trivial or materially ambiguous domain changes"
    requires:
      - "Owning repository and authoritative domain sources identified"
  outputs:
    - "Domain change summary"
    - "Proposed or approved glossary, ADR, schema, and contract updates"
  failure_modes:
    - block
    - request_alignment
    - escalate
    - record_open_question
---

# Domain modeling

## Purpose
Make domain changes explicit, coherent, and consistent across language, rules, data, and implementation.

## Preconditions: alignment gate

Before modeling a non-trivial or materially ambiguous change:

1. Locate the current task's alignment record under `.agent-forge/state/alignment/`.
2. Recompute the canonical scope hash from the current scope using [the alignment record contract](../../docs/alignment-record.md). When available, `scripts/validate-alignment-record.py <record-path> --scope <current-scope>` can independently check structure, hash, and scope consistency.
3. Reuse the record only if it is complete, hash-matched, current, and contains credible grilling-derived evidence.
4. If the record is missing, untrusted, invalidated, stale in context, or mismatched, stop domain decisions and request `engineering-grilling`.
5. Carry every open question forward. Do not resolve it by inference. If it affects domain meaning, invariants, contracts, security, or scope, block the affected decision and escalate to the domain owner.
6. For a precise, low-risk task where alignment is not required, state the reason in the output.

A record's `source` field alone is not proof. The integrity rule is a workflow trust convention, not a technical security boundary.

## Workflow

1. Locate the authoritative glossary, domain model, ADRs, schemas, contracts, and relevant code. Prefer the owning repository's current sources.
2. Identify domain concepts and distinguish entities, value objects, events, commands, policies, and derived measures where applicable.
3. Check that terms have stable, unambiguous meanings. Identify synonyms, overloaded terms, and conflicting definitions.
4. State invariants and business rules independently of implementation details.
5. Trace relationships, lifecycle transitions, ownership, provenance, and relevant permissions.
6. Check existing data and API compatibility, migrations, downstream consumers, and observability implications.
7. Identify any new or changed terms, definitions, invariants, or architectural decisions discovered during reasoning.
8. Prepare documentation changes as explicit proposals (see below). Do not defer discovery to a separate generic documentation task.
9. Verify that tests and contracts express the intended domain behavior, without pretending unresolved decisions are settled.

## Documentation as a by-product of reasoning

When the work changes shared domain understanding, identify the authoritative destination and prepare the corresponding update:

| Discovery | Documentation destination |
|---|---|
| New or changed domain term | Owning repository glossary |
| Changed business invariant or domain rule | Domain documentation and relevant tests/contracts |
| Architectural decision | ADR |
| New or changed interface contract | Contract or specification |
| Unresolved question | Open-question section in the working output/specification; do not invent a definition |

Use an approval handoff:

1. Output a clearly delimited **Proposed documentation changes — awaiting approval** section with target path, exact proposed change, rationale, evidence, and status.
2. Do not write a proposal into an authoritative glossary or ADR as an accepted fact.
3. After explicit human approval, update the authoritative source and report the changed path and relevant section.
4. If approval is not granted or unavailable, leave the proposal uncommitted and report it as pending.
5. Never silently promote an assumption or an alignment question into an authoritative definition.

## Output

A concise domain change summary: terms, definitions, invariants, relationships, affected contracts, compatibility concerns, open questions, and documentation updates. Explicitly list:
- Created or updated authoritative documents after approval.
- Proposed changes awaiting approval.
- Questions carried forward or decisions blocked.
- Alignment record reused, revalidated, or sent back for reconfirmation.

## Safety

- Do not invent business definitions to fill gaps; flag them for the domain owner.
- Do not treat database structure as the domain model by itself.
- Keep glossary definitions free of transient implementation details.
- Preserve provenance and distinguish observed data from inferred meaning.
