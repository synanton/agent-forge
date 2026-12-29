---
name: tdd
description: Use when implementing or fixing behavior that can be expressed through automated tests; drive the change through a focused failing test, minimal implementation, and verification.
---

# Test-driven development

## Purpose
Make behavior changes verifiable and reduce regressions through a tight test-feedback loop.

## Workflow
1. Inspect existing tests, conventions, and the smallest relevant test target.
2. Identify the expected behavior and relevant edge cases from the specification or bug reproduction.
3. Add or adjust a focused test that fails for the intended reason.
4. Run that test and inspect the failure. If it does not fail as expected, correct the test or diagnosis before proceeding.
5. Implement the smallest change that makes the test pass.
6. Run the focused test again, then relevant neighboring tests.
7. Run applicable lint, type-check, integration, and full-suite checks according to repository guidance and task risk.
8. Review the diff for unrelated changes, brittle assertions, and missing cases.

## Output
Summarize tests added or changed, commands executed, results, and remaining gaps.

## Safety
- Do not weaken or delete tests merely to obtain a passing build.
- Do not claim tests passed if they were not run.
- If a test cannot run, explain why and identify the best available alternative.
- Preserve user changes and avoid broad refactors during a focused fix.
