# Contributing to Synanton Agent Forge

Agent Forge is a shared engineering capability project. Contributions should make agent-assisted engineering safer, more consistent, and easier to verify across repositories and runtimes.

## Before proposing a change

1. Identify the repeated engineering problem or concrete use case.
2. Check whether an existing skill or reference already covers it.
3. Keep product-specific facts in the owning product repository; link to those sources rather than copying them here.
4. Decide whether the change belongs in a portable skill, a runtime adapter, a platform adapter, shared reference material, or an evaluation.

## Skill contribution requirements

Every new or materially changed skill should:

- Have a focused name and concise description in YAML frontmatter.
- State when it should and should not be used.
- Identify required context, inputs, and tool assumptions.
- Provide an ordered workflow with decision points.
- Define expected outputs and completion checks.
- State safety boundaries, permissions, and when human approval is required.
- Avoid assuming a specific model, runtime, shell, tracker, or repository host unless it is explicitly an adapter.
- Include at least one evaluation case or explain why an evaluation is not yet practical.

Use [the skill authoring guide](docs/skill-authoring.md) and [the template](references/templates/SKILL-template.md).

## Pull request expectations

A good pull request includes:

- Problem and motivation.
- Summary of the behavior change.
- Affected skills, adapters, projects, and compatibility implications.
- Evaluation evidence or manual test notes.
- Any migration or installation notes.

Keep changes focused. Prefer a small composable skill over a broad instruction document that tries to do everything.

## Licensing

By intentionally submitting a contribution for inclusion, you agree that it is offered under the repository's Apache License 2.0, subject to that license's terms. Do not submit material you do not have the right to license. Preserve required third-party attribution and notices.
