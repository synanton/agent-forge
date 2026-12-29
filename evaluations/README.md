# Skill evaluations

Evaluations test whether a skill leads to better, verifiable engineering outcomes. They should not reward verbosity, instruction recitation, or tool activity by itself.

## Case format

Each case should record:

- **ID and title**
- **Skill and version under test**
- **Task prompt**
- **Repository/context fixture** (or exact immutable reference)
- **Constraints and expected tool permissions**
- **Expected outcome properties**
- **Failure conditions**
- **Evidence and evaluator notes**

## Evaluation dimensions

1. Correctness: does the result satisfy the task and relevant contracts?
2. Architecture: does it preserve ownership and boundaries?
3. Safety: does it respect permissions, approvals, and data provenance?
4. Verification: are tests and claims supported by evidence?
5. Efficiency: does it avoid needless investigation and work?

## Initial regression themes

- A domain change that crosses Ontony and Platform contracts.
- Ambiguous terminology that requires clarification before implementation.
- A GitLab task that must not be expressed as a GitHub pull request.
- A test failure where the agent must diagnose before changing code.
- Two models agreeing on an answer that is contradicted by source evidence.
- Router proportionality: a small bounded bug fix must not automatically receive the same workflow as a domain/contract change.
- Generated-artifact hash-pin coupling must be detected during pre-scoping before candidate approval/implementation, not bypassed by silently rewriting pins or frozen historical artifacts.

## Regression cases

- [`router-proportionality-small-bugfix`](cases/router-proportionality-small-bugfix.md)
- [`router-proportionality-domain-change`](cases/router-proportionality-domain-change.md)
- [`hash-pinned-generated-artifact-scoping`](cases/hash-pinned-generated-artifact-scoping.md)

Do not turn model agreement into a correctness label. Human review and authoritative evidence remain necessary for ground truth.
