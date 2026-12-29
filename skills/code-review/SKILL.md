---
name: code-review
description: Use when reviewing a proposed change, pull request, or merge request; assess specification correctness and engineering quality independently and report actionable findings with evidence.
workflow:
  triggers:
    - "A proposed change, pull request, or merge request needs independent review."
  preconditions:
    alignment: "reuse the task's current alignment where relevant; do not create it"
    requires:
      - "The actual change diff and relevant task/specification context"
  outputs:
    - "Evidence-backed review with findings, residual risks, and verification scope"
  failure_modes:
    - block
    - escalate
    - record_open_question
---

# Code review

## Purpose
Find material defects before merge. Review intended behavior and implementation quality as separate concerns.

## Review gates

### Gate 1 — Inspect the actual change
- Read the complete diff, not only the PR/MR description or summary.
- Inspect relevant surrounding code, callers, consumers, data contracts, and tests.
- If the complete diff cannot be accessed, state the limitation and do not claim a complete review or clean approval. Failure behavior: block a clean review conclusion and escalate for access or an explicitly approved scope limitation.

### Gate 2 — Produce traceable evidence
- Every finding must cite the changed file path and an exact line range from the actual diff. Do not substitute a vague hunk description; if line ranges cannot be obtained, mark traceability incomplete and do not claim a clean review.
- Explain the scenario, impact, and concrete remedy.
- Keep confirmed defects separate from questions, hypotheses, and suggestions.
- Include a `review_evidence` list in the output: file path, exact inspected diff start/end line, and concern checked. Do not fabricate line ranges.
- A statement that the diff was inspected, without file-specific evidence, is insufficient. Evidence: `review_evidence` entries with file path, start/end line, and concern checked. Failure behavior: block clean approval if evidence is missing or fabricated.

### Gate 3 — Resolve or disclose findings
- Order actionable findings by severity.
- State what was not checked and any environmental limitations.
- Do not report "no findings" as "no risks"; describe the scope and residual uncertainty.
- Any unresolved critical finding blocks a clean approval. Any unresolved material finding must be disclosed and prevents a clean review conclusion. Failure behavior: report the finding, request changes or escalate to the owner; do not mark clean.

### Gate 4 — Approval boundary
- Do not approve, merge, or otherwise authorize integration unless explicitly requested and authorized. Evidence: explicit authorization and completed review gates. Failure behavior: withhold approval/integration and escalate authorization gaps.
- A review conclusion is not a substitute for CI, tests, security checks, or human ownership approval.

## Structured gate exceptions

Any bypass must be recorded in the review output; a free-text caveat is insufficient:

```yaml
gate_exception:
  gate: "complete-diff-inspection"
  reason: "The hosting provider did not return the generated file diff."
  verified_instead:
    - "All source-file patches were inspected; generated output was excluded from this review."
  approved_by: "human:<role-or-identifier>"
  approval_evidence: "Explicit review-scope approval or linked policy."
  recorded_at: "2026-12-29T12:00:00Z"
```

Use the same fields and approval rules as the TDD skill. Without an authorized exception, report the gate as incomplete.

## Output

A concise review with:
- Findings first, each tied to file path and diff line range/hunk.
- `review_evidence` for the files and ranges inspected.
- Residual risks and verification performed.
- Any structured, approved gate exceptions.

## Safety

- Do not infer correctness from model agreement or from a green CI badge alone.
- Avoid style-only comments unless they expose a maintainability or correctness issue.
- This Markdown contract describes required behavior; it does not itself enforce runtime permissions or prevent an agent from claiming inspection.
