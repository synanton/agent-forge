# Skill Authoring Guide

## Skill format

A skill is a directory containing a `SKILL.md` file. Supporting references, scripts, examples, and evaluations may live beside it. Keep the core instructions readable and portable.

Example:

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
---
```

## Recommended structure

1. **Purpose** — one paragraph describing the outcome.
2. **When to use** — concrete trigger conditions.
3. **When not to use** — boundaries and alternatives.
4. **Inputs and context** — information required before acting.
5. **Workflow** — ordered steps, decision points, and tool-neutral instructions.
6. **Outputs** — artifacts or decisions expected.
7. **Verification** — evidence required to consider the task complete.
8. **Safety and escalation** — approval gates, permissions, and uncertainty handling.
9. **References** — links to authoritative project documentation, not copied snapshots.

## Authoring rules

- Make skills composable; avoid duplicating entire workflows.
- Prefer explicit conditions and observable checks over vague advice.
- Distinguish facts, assumptions, hypotheses, and recommendations.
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
- [ ] Required context is identified.
- [ ] Workflow has actionable steps and decision points.
- [ ] Outputs and verification criteria are explicit.
- [ ] Tool and runtime assumptions are documented.
- [ ] Security and approval boundaries are clear.
- [ ] At least one representative evaluation exists.
- [ ] No product-specific truth is copied from a possibly stale source.
