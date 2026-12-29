---
name: to-spec
description: Use when a problem has been clarified and needs an implementable, testable specification before coding; define scope, behavior, contracts, risks, and acceptance criteria.
workflow:
  triggers:
    - "A clarified problem needs an implementation-ready, testable specification."
  preconditions:
    alignment: "required for non-trivial or materially ambiguous scope"
    requires:
      - "Problem brief and relevant authoritative repository context"
  outputs:
    - "Implementation-ready specification"
    - "Explicit proposed documentation changes and unresolved decisions"
  failure_modes:
    - block
    - request_alignment
    - escalate
    - record_open_question
---

# To spec

## Purpose
Turn an agreed problem into a specification that an engineer or agent can implement and verify.

## Preconditions: alignment gate

Before specifying non-trivial or materially ambiguous work:

1. Locate the current task's alignment record under `.agent-forge/state/alignment/`.
2. Recompute its canonical scope hash from the current task scope using [the alignment record contract](../../docs/alignment-record.md). When available, `scripts/validate-alignment-record.py <record-path> --scope <current-scope>` can independently check structure, hash, and scope consistency.
3. Reuse it only if status is complete, the hash matches, it has credible grilling-derived evidence, and no material decision has been overturned.
4. If missing, untrusted, invalidated, stale in context, or mismatched, stop and request `engineering-grilling`.
5. Carry every open question forward. Do not invent answers in order to make the specification appear complete.
6. Block implementation readiness when an unresolved question materially affects domain meaning, scope, security, data semantics, architecture, or an external contract. For lower-impact uncertainty, carry it explicitly as an unapproved assumption with an owner and resolution point.
7. For precise, low-risk work where alignment is not required, state the reason.

A record's `source` field is provenance, not proof. These are workflow trust rules; a Markdown skill cannot enforce record authorship or integrity.

## Workflow

1. Summarize the problem, user impact, and desired outcome.
2. Link relevant repository context, domain definitions, glossary entries, contracts, and ADRs.
3. Define in-scope behavior and explicit non-goals.
4. Describe current and proposed behavior, including important edge cases and failure states.
5. Specify data/API/event changes, compatibility, migration, permissions, and security implications as applicable.
6. When the specification includes generated reports, manifests, or other digest-bearing artifacts, state whether their paths or SHA-256 digests are pinned in configs, manifests, docs, tests, or artifact metadata (for example, use the read-only `scripts/find-artifact-pins.py` helper when available), and specify explicit pin/version handling and approval requirements. Do not assume regeneration is harmless or silently update/rewrite pins or historical artifacts; if this was not resolved during alignment, request `engineering-grilling`.
7. Define observability and operational requirements.
8. Define accepted decisions separately from proposals, assumptions, and open questions.
9. Identify new or changed domain terms, invariants, contracts, and architectural decisions discovered during specification.
10. Prepare documentation proposals as a by-product of reasoning (see below).
11. Define acceptance criteria that are observable and testable.
12. Identify risks, dependencies, open decisions, and rollback considerations.
13. Review the specification against the original request and domain/architecture constraints.

## Documentation as a by-product of reasoning

When specification work changes shared meaning or decisions:

- Identify the owning repository's authoritative glossary, ADR, domain document, or contract.
- Produce a **Proposed documentation changes — awaiting approval** section with target path, exact proposed change, rationale, evidence, and status.
- Do not modify authoritative documentation as though a proposal were accepted.
- After explicit human approval, update the authoritative source and report the path/section changed.
- If approval is unavailable, preserve the proposal as pending and keep downstream work from treating it as accepted.
- Carry unresolved questions into the specification verbatim or with a faithful summary, including impact and owner. Never silently resolve them in a later step.

## Output

A structured specification with context, goals, non-goals, proposed behavior, contracts, acceptance criteria, test strategy, risks, dependencies, and unresolved questions. Include:
- Alignment record path, hash, and validation result, or the reason alignment was not required.
- Accepted decisions, proposed decisions, and assumptions as separate categories.
- Documentation created/updated after approval and proposals still awaiting approval.
- Pinned-artifact coupling and explicit pin/version handling plan when generated/digest-bearing artifacts are in scope.
- Questions that block implementation readiness and questions that can be carried forward.

## Safety

- Do not invent product decisions or external commitments.
- Mark unresolved decisions explicitly; do not disguise them as implementation details.
- Keep implementation prescriptions separate from required behavior.
- Do not publish or create external work items unless requested or authorized.
