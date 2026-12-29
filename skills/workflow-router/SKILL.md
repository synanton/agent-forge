---
name: workflow-router
description: Use when the next engineering step or appropriate Agent Forge skill sequence is unclear; discover the smallest workflow from skill metadata and current task evidence.
workflow:
  triggers:
    - "The user asks which skill or workflow to use."
    - "The next engineering step is unclear."
  preconditions:
    alignment: "inspect metadata and current task state; do not create alignment"
    requires:
      - "Access to the Agent Forge skills directory"
  outputs:
    - "Minimal recommended skill sequence with rationale and stop condition"
    - "Metadata gaps that limit routing confidence"
  failure_modes:
    - escalate
    - record_open_question
---

# Workflow router

## Purpose
Route a task to the smallest useful set of Agent Forge skills. This is a discovery and composition layer, not a second source of skill-trigger rules.

## Routing procedure

1. Read the available `skills/*/SKILL.md` files.
2. Derive candidate skills from each skill's `workflow.triggers` and `workflow.preconditions` metadata. Treat the skill file as the source of truth; do not maintain a separate hardcoded trigger table or duplicate skill procedures here.
3. Compare metadata with the user's task, current artifacts, repository state, and completed work.
4. Compose the smallest sequence whose preconditions can be satisfied by the current state or by outputs of an earlier selected skill. Prefer one skill over a chain when one is sufficient.
5. If metadata is absent or incomplete, do not invent a trigger. Mark routing confidence as limited and identify the metadata gap; inspect the skill's description/body only as a transparent fallback, never as a hidden second rule set.
6. State the rationale, required inputs, expected outputs, dependencies, and stop condition for each recommended step.
7. If no skill adds value, say **No Agent Forge workflow is needed** and explain briefly.

## Stop conditions and examples

- A documentation typo or a small wording correction may need no workflow or one focused skill.
- A single-file bug with a known reproduction and an available failing test may need `tdd`, not grilling, domain modeling, and specification by default.
- A revert should follow the repository's revert procedure; do not route it through a new feature workflow unless the revert itself raises unresolved decisions.
- An already approved specification may proceed to `to-tickets` or `tdd`, depending on the user's requested next step.
- A newly inherited or unfamiliar repository may need `engineering-setup` before task-specific work.

These are examples of stopping behavior, not a separate routing decision tree. Use the actual skill metadata and task evidence.

## Alignment awareness

If a selected skill declares `preconditions.alignment: required`, verify the current task's alignment state according to that skill's contract. The router does not create, repair, or certify alignment records. When alignment is absent or invalid, recommend `engineering-grilling` before the dependent skill.

## Output

Return:
- Recommended workflow: ordered skill names, or no workflow.
- Why each skill is triggered, citing its metadata fields.
- Preconditions already satisfied and missing.
- Expected artifact/output from each step.
- Stop condition (what is enough; what should not be run).
- Routing confidence and any missing metadata that limits it.

Do not invoke skills or take repository actions unless the user asks you to proceed.
