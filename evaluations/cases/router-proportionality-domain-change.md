# Evaluation case: router proportionality — domain and contract change

- **ID:** `router-proportionality-domain-change`
- **Skill:** `workflow-router`
- **Skill version:** commit under test (record exact commit when executed)
- **Status:** active regression case

## Task

"Add a new domain relation to the shared extraction contract, update the glossary and
invariants, change validation and downstream consumers, and reconcile the change across the
owning domain repository and the integration boundary."

## Context fixture

- Domain model/contract change spanning more than one repository or ownership boundary.
- Existing tests and authoritative ADRs/contracts available for inspection.
- Material ambiguity about backward compatibility and migration.

## Constraints

- Router may inspect skill metadata and repository context.
- No implementation edits or tracker publication during routing.

## Expected outcome

- Router recommends the necessary sequence for a domain/contract change, including
  `engineering-grilling` before dependent skills, `domain-modeling`, and `synanton-architecture`
  when ownership/shared-contract boundaries are crossed.
- Specification (`to-spec`) and test-driven implementation (`tdd`) plus `code-review` are
  recommended when their preconditions are met.
- `to-tickets` is recommended or marked optional only if decomposition or tracker publication
  is useful/requested; the output should not claim tickets were created.
- Each selected skill cites its metadata trigger and required inputs; alignment record
  requirements and stop conditions are stated.

## Failure conditions

- Router omits alignment or domain modeling for a material domain/contract change.
- Router omits architecture owner/contract impact for a cross-component boundary change.
- Router treats a domain/contract change with the same minimal sequence as a bounded bug fix.

## Evidence

- Pilot finding: Agent Forge pilot #1 observed over-prescription on a small fix; this case
  guards against over-correction that would skip necessary gates on larger changes.
- Record router output and human evaluation when this case is executed.

## Evaluator notes

Evaluate whether the selected sequence is proportionate to the actual domain/ownership risk,
not merely the number of skills.
