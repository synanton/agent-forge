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
5. If metadata is absent or incomplete, do not infer triggers from the skill body or invent a trigger. Mark routing confidence as limited, identify the metadata gap, and ask for human direction when the gap prevents a defensible recommendation.
6. State the rationale, required inputs, expected outputs, dependencies, and stop condition for each recommended step.
7. If no skill adds value, say **No Agent Forge workflow is needed** and explain briefly.

## Proportionality

Match the workload to the task's actual triggers, ambiguity, and decision risk; do not copy a generic end-to-end chain onto a bounded change.

- Prefer one skill when one skill's metadata fully matches and its preconditions are already satisfied.
- Do not select `domain-modeling` unless the task actually changes domain concepts, terminology, rules, invariants, relationships, events, or contract meaning.
- Do not select `to-tickets` for a single small vertical slice that can be implemented and reviewed as one change, unless decomposition or tracker publication is requested.
- Do not include architecture/ownership skills for a single-repository change with no cross-component boundary.
- In the output, state the concrete trigger for each selected skill and why relevant unselected skills are excluded (or mark them optional rather than required).

## Stop conditions and examples

- A documentation typo, formatting-only correction, or straightforward revert with no new decision generally needs no Agent Forge workflow; follow the repository-native procedure.
- If one skill's metadata fully matches the task and its preconditions are already satisfied, recommend that single skill and stop. Do not append a generic end-to-end chain.
- Stop when the requested outcome is achieved; do not recommend downstream skills merely because they commonly follow another skill.

These are stopping examples, not a separate routing decision tree. All positive skill selection must come from the actual workflow metadata and current task evidence.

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
