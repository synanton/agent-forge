---
name: engineering-grilling
description: Use before implementation when a request is ambiguous, cross-cutting, risky, or has unresolved product or technical decisions; expose assumptions and clarify the problem before committing to a solution.
workflow:
  triggers:
    - "The task is materially ambiguous, cross-cutting, risky, or has unresolved decisions."
    - "A downstream skill requires alignment and no current trusted alignment exists."
  preconditions:
    alignment: "not-required; this skill establishes alignment"
    requires:
      - "The current task and relevant repository context"
  outputs:
    - "Problem brief with decisions, risks, and open questions"
    - "Repo-local alignment record when alignment is required"
  failure_modes:
    - block
    - escalate
    - record_open_question
---

# Engineering grilling

## Purpose
Establish shared understanding before consequential work. Alignment is a decision-quality gate, not a ritual that every task must repeat.

## Entry conditions

Classify the task before deciding how much grilling is needed:

1. **Unclear:** outcome, scope, constraints, or material decisions are ambiguous. Conduct structured grilling before downstream specification or domain work.
2. **Partially aligned:** the goal is understood but material assumptions or decisions remain. Grill only the unresolved areas and preserve the rest.
3. **Already aligned / precise low-risk:** inspect existing authoritative context and a current alignment record if one is required. Reuse valid alignment without repeating questions. A precise, low-risk task may proceed without creating a record; state why alignment is not required.

Require an alignment record for non-trivial work that changes domain meaning, contracts, architecture, security, data semantics, or cross-component behavior. Do not make a trivial documentation correction or isolated low-risk fix perform a full interview.

## Workflow

1. Restate the requested outcome in concrete, observable terms.
2. Inspect relevant repository context before asking questions.
3. Before scoping changes to generated reports, manifests, coverage artifacts, or other digest-bearing files, run a read-only check for references to their paths and current SHA-256 digests in configs, docs, tests, schemas, and artifact metadata (for example `python3 scripts/find-artifact-pins.py --repo-root . <paths>` when available). If pinned references exist, record them as material scope/immutability decisions—affected referencing files, whether to update pins explicitly, build a versioned successor, or abort—and require human direction before specification or implementation. Never modify pins, generated artifacts, or historical evidence during this check.
4. Separate known facts, assumptions, hypotheses, proposed decisions, accepted decisions, and open questions.
5. Identify affected users, workflows, data, contracts, components, owners, and failure modes.
6. Explore edge cases, backwards compatibility, permissions, operational impact, and rollback.
7. Ask the highest-value unanswered questions. Ask one at a time when the answer materially changes the design or safety.
8. Record the human-confirmed decisions and unresolved questions with evidence of how alignment was reached.
9. For non-trivial aligned scope, create or update `.agent-forge/state/alignment/<scope-id>.yaml` using [the alignment record contract](../../docs/alignment-record.md). If the Agent Forge validator is available, run `python3 scripts/validate-alignment-record.py <record-path>` from the Agent Forge repository to check structure and scope hash (the check does not prove authorship or human confirmation).
10. Report the scope hash, decisions, open questions, and any assumptions that remain unapproved.

## Alignment record integrity and lifecycle

- This skill is the designated workflow writer for alignment records. Downstream skills must not create or self-certify one.
- `source: engineering-grilling` is provenance, not proof. Include grilling-derived evidence and meaningful decisions or open questions for a non-trivial scope.
- A downstream skill treats a missing, incomplete, stale, hash-mismatched, or unsupported record as untrusted and requests reconfirmation through this skill.
- Reuse a complete record only while the canonical scope hash still matches and no recorded decision has been overturned. Because the record is gitignored, reuse is limited to the same working copy; do not imply cross-machine, cross-agent, or CI persistence.
- On material scope change or an overturned decision, mark the record invalidated and re-align.
- When the scope closes, discard the ephemeral record. Promote accepted decisions into the owning repository's glossary, ADR, contract, or specification first.
- This is a workflow trust convention. A Markdown skill cannot enforce who wrote a file, prevent fabrication, or provide cryptographic integrity.

## Output

A concise problem brief containing:
- Desired outcome and scope.
- In-scope and out-of-scope items.
- Key constraints.
- Accepted decisions and their evidence.
- Proposed decisions awaiting approval.
- Open questions and their impact.
- Risks, owners, and acceptance signals.
- Pinned-artifact references and scope/immutability implications discovered during inspection.
- Alignment record path and scope hash, when created or reused.

## Boundaries

- Do not turn every task into a long interview. Proceed with explicit, low-risk assumptions when reasonable.
- Do not ask the user to repeat facts already available in repository context.
- Do not silently convert a hypothesis into a requirement or a proposal into an accepted decision.
- Do not close an open question by guessing.
- If the task is already precise and low-risk, skip this skill and state the reason.
