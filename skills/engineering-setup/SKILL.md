---
name: engineering-setup
description: Use at the start of work in an unfamiliar repository or when repository conventions are unclear; inspect project guidance, architecture, commands, and delivery workflow before making changes.
workflow:
  triggers:
    - "Starting work in an unfamiliar repository."
    - "Build, test, release, or contribution conventions are unclear or may have changed."
  preconditions:
    alignment: "not-required for repository reconnaissance; do not make product decisions"
    requires:
      - "Repository access"
  outputs:
    - "Evidence-based repository brief with conventions, commands, owners, and unknowns"
  failure_modes:
    - escalate
    - record_open_question
---

# Engineering setup

## Purpose
Establish an evidence-based working map of the repository before planning or editing.

## When to use
- Starting work in a repository not yet understood in this session.
- The task depends on build, test, release, or contribution conventions.
- Repository instructions may have changed.

## Workflow
1. Inspect the repository root and identify its language, build system, package manager, and major application boundaries.
2. Read applicable agent instructions and contributor documentation (for example `AGENTS.md`, `CLAUDE.md`, README, CONTRIBUTING, architecture docs).
3. Inspect the relevant source directories, tests, CI workflows, and recent changes for the task area.
4. Identify the default branch, current branch, working-tree state, and repository host when those details affect the task. Do not overwrite or discard existing user changes.
5. Find the documented commands for setup, lint, type-check, tests, build, and release. If undocumented, infer candidates only as hypotheses and verify before use.
6. Summarize the relevant architecture, conventions, commands, constraints, and unknowns.

## Output
Provide a concise repository brief with evidence-backed paths and commands, relevant ownership boundaries, and unresolved questions.

## Safety
- Do not run destructive cleanup, migrations, deployment, release, or credential-changing commands during reconnaissance.
- Never print or copy secrets from environment files or credential stores.
- Do not claim a command works until it has been run successfully or is explicitly documented.
