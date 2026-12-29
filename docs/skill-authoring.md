# Skill Authoring Guide

## Skill format

A skill is a directory containing a `SKILL.md` file. Supporting references, scripts, examples, and evaluations may live beside it. Keep the core instructions readable and portable.

```text
skills/
└── example-skill/
    ├── SKILL.md
    ├── references/
    └── examples/
```

## Frontmatter

Use YAML frontmatter with a stable `name` and a concise `description`. The description should say what the skill does and when an agent should select it.

```yaml
---
name: example-skill
description: Use when ...; helps ... by ...
workflow:
  triggers:
    - "Concrete task condition"
  preconditions:
    alignment: "required | not-required | inherited"
    requires:
      - "Required context or artifact"
  outputs:
    - "Expected artifact"
  failure_modes:
    - block
    - request_alignment
---
```

The `workflow:` block is optional during the transition. Existing skills without it remain valid; the validator reports missing or unknown workflow metadata as warnings, not errors. Add metadata when a skill is created or materially revised, and prioritize skills used by workflow routing.

Recognized `workflow` keys are:
- `triggers`: conditions that make the skill applicable.
- `preconditions`: structured prerequisites, including alignment requirements and required inputs.
- `outputs`: artifacts or state produced.
- `failure_modes`: values from the closed vocabulary `block`, `request_alignment`, `escalate`, and `record_open_question`.

Unknown workflow keys and absent optional metadata are warnings. Malformed recognized values (including wrong types or a `failure_modes` entry outside the closed vocabulary) are errors. Legacy skills without `workflow:` remain valid. Keep trigger/precondition descriptions specific enough for a router to interpret; do not create a second hardcoded routing table.

## Skill as a workflow contract

A skill is more than reusable prose. It defines a workflow contract that an agent is expected to follow and whose outcomes can be evaluated.

Every mature skill should describe:

1. **Trigger** — when the skill should and should not be selected.
2. **Preconditions** — context, approvals, and artifacts required before acting.
3. **Alignment** — what must be agreed with a human, and when existing alignment may be reused.
4. **Procedure** — ordered steps, decision points, and tool-neutral instructions.
5. **Gates** — conditions that must be met before progressing.
6. **Artifacts** — outputs or authoritative documents created/updated.
7. **Evidence** — the specific artifact, command result, diff range, or confirmation proving each gate passed.
8. **Exceptions** — permitted bypasses, approval authority, and substitute evidence.
9. **Failure modes** — what to do when a trigger, precondition, or gate fails: block, request alignment, escalate, or record an open question.

A gate must state its failure behavior. "Stop if needed" is not sufficient. Define whether to block, return to a prior skill, request human input, escalate to an owner, or preserve an open question.

## Workflow contract, evaluation, and runtime enforcement

These are distinct levels; do not claim one provides the guarantees of another.

### 1. Workflow contract (policy)

The `SKILL.md` states the required behavior, gates, evidence, exception rules, and outputs. In Phase 1, alignment checks, documentation approval/update rules, TDD gates, and review gates are policy expressed by portable Markdown instructions.

A contract tells an agent what it must do. It does not technically prevent a non-compliant agent from proceeding or fabricating evidence.

### 2. Evaluation (measurement)

Evaluation cases test whether agents actually follow the contract. They should inspect observable outcomes: whether alignment was requested when required, questions were preserved, proposals remained unaccepted until approval, a failing test was observed before implementation, and review findings cite real diff ranges.

Evaluation measures behavior; it does not guarantee every future run will comply.

### 3. Runtime enforcement (technical control)

A runtime or adapter may use permissions, hooks, tool policies, approval prompts, protected paths, or other controls to prevent or constrain actions. These controls are environment-specific and must be documented and tested independently.

Do not claim a portable Markdown skill enforces a gate. State which requirements are policy-only, evaluated, or technically enforced in each supported runtime.

## Recommended structure

1. **Purpose** — one paragraph describing the outcome.
2. **When to use / when not to use** — concrete trigger and stop conditions.
3. **Inputs and context** — information required before acting.
4. **Preconditions and alignment** — required prior decisions or artifacts.
5. **Workflow** — ordered steps and decision points.
6. **Gates and failure modes** — pass evidence and defined behavior on failure.
7. **Outputs and documentation** — artifacts expected, including approval state.
8. **Verification** — evidence required to consider the task complete.
9. **Safety and escalation** — approval gates, permissions, and uncertainty handling.
10. **References** — links to authoritative project documentation, not copied snapshots.

## Authoring rules

- Make skills composable; avoid duplicating entire workflows.
- Prefer explicit conditions and observable checks over vague advice.
- Distinguish facts, assumptions, hypotheses, proposals, and accepted decisions.
- Do not invent repository paths, commands, APIs, test results, or project facts.
- Inspect local repository instructions before proposing edits.
- Do not treat successful tool invocation as proof of a correct outcome.
- Never claim an external action succeeded until its result is verified.
- Ask only for information that materially blocks safe progress.
- Keep secrets out of skill files, logs, examples, and evaluations.
- Require human confirmation for destructive, irreversible, externally visible, or privileged actions when the runtime does not provide an explicit approval mechanism.
- Avoid hardcoding GitHub or GitLab commands in portable skills; describe the operation and delegate syntax to the relevant adapter.

## Quality checklist

- [ ] Name and description are specific and discoverable.
- [ ] Trigger and non-trigger conditions are clear.
- [ ] Preconditions and required context are identified.
- [ ] Alignment requirements and reuse/invalidation rules are explicit where applicable.
- [ ] Workflow has actionable steps and decision points.
- [ ] Gates define observable evidence and failure behavior.
- [ ] Exceptions have structured approval and substitute evidence.
- [ ] Outputs distinguish proposed from accepted documentation.
- [ ] Tool and runtime assumptions are documented.
- [ ] Policy, evaluation, and runtime enforcement claims are distinguished.
- [ ] Security and approval boundaries are clear.
- [ ] At least one representative evaluation exists or its absence is explained.
- [ ] No product-specific truth is copied from a possibly stale source.
