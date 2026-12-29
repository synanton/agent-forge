---
name: to-spec
description: Use when a problem has been clarified and needs an implementable, testable specification before coding; define scope, behavior, contracts, risks, and acceptance criteria.
---

# To spec

## Purpose
Turn an agreed problem into a specification that an engineer or agent can implement and verify.

## Workflow
1. Summarize the problem, user impact, and desired outcome.
2. Link relevant repository context, domain definitions, and ADRs.
3. Define in-scope behavior and explicit non-goals.
4. Describe current and proposed behavior, including important edge cases and failure states.
5. Specify data/API/event changes, compatibility, migration, permissions, and security implications as applicable.
6. Define observability and operational requirements.
7. Write acceptance criteria that are observable and testable.
8. Identify risks, dependencies, open decisions, and rollback considerations.
9. Review the specification against the original request and domain/architecture constraints.

## Output
A structured spec with context, goals, non-goals, proposed behavior, contracts, acceptance criteria, test strategy, risks, dependencies, and unresolved questions.

## Safety
- Do not invent product decisions or external commitments.
- Mark unresolved decisions explicitly; do not disguise them as implementation details.
- Keep implementation prescriptions separate from required behavior.
- Do not publish or create external work items unless requested or authorized.
