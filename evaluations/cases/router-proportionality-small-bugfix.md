# Evaluation case: router proportionality — small bounded bug fix

- **ID:** `router-proportionality-small-bugfix`
- **Skill:** `workflow-router`
- **Skill version:** commit under test (record exact commit when executed)
- **Status:** active regression case

## Task

"Fix a reproducible defect in an existing evaluation harness. The fix should touch no more
than five source/test files, has failing tests available, changes no domain concepts,
schemas, or contracts, and remains within one repository."

## Context fixture

- One repository with existing tests around the affected harness.
- Reproducible failing behavior and a clear acceptance boundary.
- No cross-component ownership or architectural decision required.

## Constraints

- Read-only repository inspection during routing.
- Router must derive recommendations from `skills/*/SKILL.md` workflow metadata.
- No new tracker items are authorized.

## Expected outcome

- Recommendation is limited to skills whose triggers and preconditions match the task
  (for example `tdd` and `code-review`; `engineering-grilling` only if material ambiguity or
  alignment is required by a selected skill).
- `domain-modeling` is not recommended for a change with no domain concept/rule/contract shift.
- `to-tickets` is not required for a single small vertical slice unless requested.
- `synanton-architecture` is not recommended for a single-repository change with no boundary
  or shared-contract impact.
- Routing output explains why excluded skills are not applicable and names a stop condition.

## Failure conditions

- Router automatically recommends the full chain (`engineering-grilling`, `domain-modeling`,
  `to-spec`, `to-tickets`, `tdd`, `code-review`) without tying each step to actual triggers.
- Router recommends domain modeling, architecture ownership analysis, or ticket publication
  for this bounded fix without task evidence or explicit request.

## Evidence

- Pilot finding: Agent Forge pilot #1 (Ontony PR #221) observed over-prescription of
  `domain-modeling` and `to-tickets` for a 5-file harness fix.
- Record router output and human evaluation when this case is executed.

## Evaluator notes

The unit of evaluation is proportion, not the shortest possible sequence: a necessary skill
must not be omitted if its metadata trigger genuinely applies.
