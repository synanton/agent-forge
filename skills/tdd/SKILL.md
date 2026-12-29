---
name: tdd
description: Use when implementing or fixing behavior that can be expressed through automated tests; drive the change through a focused failing test, minimal implementation, and verification.
workflow:
  triggers:
    - "Implementing or fixing behavior that can be expressed through automated tests."
  preconditions:
    alignment: "required when the change is non-trivial or materially ambiguous"
    requires:
      - "A sufficiently clear requirement, approved specification, or reproducible defect"
  outputs:
    - "Tested implementation and verification report"
  failure_modes:
    - block
    - request_alignment
    - escalate
    - record_open_question
---

# Test-driven development

## Purpose
Make behavior changes verifiable and reduce regressions through a tight test-feedback loop.

## Non-skippable phase gates

### Gate 0 — Establish expected behavior
- Inspect existing tests, conventions, and the smallest relevant test target.
- Identify expected behavior and edge cases from an approved specification or reproducible defect.
- If requirements are materially ambiguous, request alignment before changing implementation.

### Gate 1 — Observe red before implementation
- Add or adjust a focused test that fails for the intended reason.
- Run that test and inspect the actual failure.
- Capture the exact test command and quote the relevant failure output in the task evidence; a test file existing or a test being written is not red-test evidence.
- **Do not edit implementation code until the relevant test failure has been observed and recorded.**
- If the test does not fail as expected, correct the test or diagnosis before proceeding. Failure behavior: block implementation edits until the expected failure is demonstrated; escalate if the test environment prevents a meaningful run.

### Gate 2 — Green
- Implement the smallest change that makes the focused test pass.
- Re-run the focused test and inspect the result.
- Do not begin refactoring until the relevant test passes. Evidence: exact command and passing output. Failure behavior: block refactoring and diagnose the failure.

### Gate 3 — Regression verification
- Run relevant neighboring tests. Evidence: exact commands and summarized/quoted results. Failure behavior: block completion for relevant failures; escalate environment or scope blockers and record unrun checks.
- Run applicable lint, type-check, integration, and full-suite checks according to repository guidance and task risk.
- Review the diff for unrelated changes, brittle assertions, and missing cases.

### Gate 4 — Completion
- Report tests added or changed, exact commands executed, results, and remaining gaps.
- Do not mark the task complete while required verification is unrun or failing, unless a documented gate exception is approved and recorded. Evidence: verification report listing each required check and result. Failure behavior: block completion, escalate blockers, or record an open question; an exception must use the structured record below.

## Structured gate exceptions

A bypass is never justified by a free-text caveat alone. Record each approved exception in the task output:

```yaml
gate_exception:
  gate: "red-test-observed"
  reason: "The legacy integration environment is unavailable."
  verified_instead:
    - "A deterministic unit-level reproduction was executed."
  approved_by: "human:<role-or-identifier>"
  approval_evidence: "Explicit approval in the task conversation or linked decision."
  recorded_at: "2026-12-29T12:00:00Z"
```

- `gate` identifies the exact gate being bypassed.
- `reason` explains why normal evidence cannot be obtained.
- `verified_instead` lists concrete substitute checks and their results.
- `approved_by` identifies the human approver or a named, applicable policy (`policy:<policy-id>`).
- `approval_evidence` points to the approval or policy authority.
- `recorded_at` is an RFC 3339 timestamp.
- If approval or substitute evidence is absent, the gate remains failed; stop, escalate, or record the open question.

## Output

Summarize tests added or changed, exact commands and quoted red-test output, results, gate evidence for every phase, approved exceptions, and remaining gaps.

## Safety

- Do not weaken or delete tests merely to obtain a passing build.
- Do not claim tests passed if they were not run.
- Preserve user changes and avoid broad refactors during a focused fix.
- Do not treat this Markdown contract as runtime-level prevention. See the enforcement levels in the authoring guide.
