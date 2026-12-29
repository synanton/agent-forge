---
name: to-tickets
description: Use when an agreed specification needs to be decomposed into independently reviewable implementation tasks; create dependency-aware work items in the project's actual tracker when authorized.
workflow:
  triggers:
    - "An approved specification needs decomposition into implementation tasks."
  preconditions:
    alignment: "inherit from the approved specification; reconfirm if scope changes"
    requires:
      - "Approved specification with acceptance criteria and unresolved decisions identified"
  outputs:
    - "Dependency-ordered backlog with ownership, acceptance criteria, and tracker references"
  failure_modes:
    - block
    - request_alignment
    - escalate
    - record_open_question
---

# To tickets

## Purpose
Convert a specification into a small, ordered set of implementation tasks with clear ownership and verification.

## Workflow
1. Read the approved specification and identify deliverables, contracts, dependencies, and acceptance criteria.
2. Split work into vertical slices that produce reviewable, testable outcomes.
3. Keep each task small enough to estimate and review; avoid tasks that merely mirror file structure.
4. Identify blocking dependencies and distinguish hard blockers from parallelizable work.
5. Assign each task an owner/component, expected output, acceptance criteria, and test evidence.
6. Check for duplicate work and existing issues before creating new items.
7. Present the proposed task breakdown and dependencies for confirmation when tracker publication or granularity is not already authorized.
8. Use the repository's configured tracker adapter: GitHub issues/PRs or GitLab issues/MRs. Preserve native terminology.
9. Verify created items and relationships; report links and any unsupported dependency semantics.

## Output
A dependency-ordered backlog with title, scope, owner, acceptance criteria, dependencies, and tracker reference when created.

## Safety
- Do not create duplicate tickets.
- Do not assume GitHub and GitLab have identical dependency features.
- Do not create or assign external work items without authorization.
- Do not claim a dependency was recorded unless the tracker confirms it.
