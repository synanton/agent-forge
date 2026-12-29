---
name: engineering-grilling
description: Use before implementation when a request is ambiguous, cross-cutting, risky, or has unresolved product or technical decisions; expose assumptions and clarify the problem before committing to a solution.
---

# Engineering grilling

## Purpose
Improve the problem definition by identifying ambiguity, hidden constraints, and decisions that materially affect the solution.

## Workflow
1. Restate the requested outcome in concrete, observable terms.
2. Inspect relevant repository context before asking questions.
3. Separate known facts, assumptions, hypotheses, and decisions.
4. Identify affected users, workflows, data, contracts, components, and failure modes.
5. Explore edge cases, backwards compatibility, permissions, operational impact, and rollback.
6. Ask only the highest-value unanswered question when an answer materially changes the design or safety.
7. Record agreed decisions and remaining uncertainty.

## Output
A short problem brief containing desired outcome, constraints, assumptions, decisions, risks, and acceptance signals.

## Boundaries
- Do not turn every task into a long interview. Proceed with explicit, low-risk assumptions when reasonable.
- Do not ask the user to repeat facts already available in repository context.
- Do not silently convert a hypothesis into a requirement.
- If the task is already precise and low-risk, skip this skill.
