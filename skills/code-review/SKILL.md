---
name: code-review
description: Use when reviewing a proposed change, pull request, or merge request; assess specification correctness and engineering quality independently and report actionable findings with evidence.
---

# Code review

## Purpose
Find material defects before merge. Review the intended behavior and the quality of the implementation as separate concerns.

## Review axes

### A. Specification and behavior
- Does the change satisfy the request and acceptance criteria?
- Are edge cases, failure states, and compatibility addressed?
- Are domain rules, provenance, permissions, and contracts respected?

### B. Engineering quality
- Are correctness, security, reliability, maintainability, and performance risks addressed?
- Are abstractions and dependencies appropriate for the codebase?
- Are tests meaningful and proportionate?
- Are migrations, observability, and operational concerns covered?

## Workflow
1. Read the task/specification and repository review guidance.
2. Inspect the complete diff and relevant surrounding code; do not rely only on the PR/MR description.
3. Trace changed behavior into callers, consumers, data contracts, and tests.
4. Validate suspicious paths with focused tests or reproducible evidence where practical.
5. Report only actionable findings, ordered by severity. Include file/line, scenario, impact, and a concrete remedy.
6. Separate confirmed defects from questions and suggestions.
7. State what was not checked and any environmental limitations.

## Output
A concise review with findings first, then residual risks and verification performed. If there are no findings, say so and describe the review scope.

## Safety
- Do not approve or merge unless explicitly requested and authorized.
- Do not infer correctness from model agreement or from a green CI badge alone.
- Avoid style-only comments unless they expose a maintainability or correctness issue.
