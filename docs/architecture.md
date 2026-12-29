# Agent Forge Architecture

## Purpose

Agent Forge is a portable engineering capability layer. It standardizes reusable procedures without owning product source code, product-specific truth, credentials, or agent runtime execution.

## Design principles

1. **Portable core:** skill instructions should not depend on one model or harness.
2. **Explicit adapters:** runtime discovery and platform-specific commands belong in adapters.
3. **Local source of truth:** product glossaries, ADRs, contracts, and code remain in their owning repositories.
4. **Evidence before assertion:** agents must distinguish observed facts, assumptions, and hypotheses.
5. **Least privilege:** skills request only the access required for the task; tools enforce authorization.
6. **Human control:** irreversible, externally visible, security-sensitive, or high-impact actions require appropriate approval.
7. **Evaluated change:** skill changes should be checked against representative cases.

## Logical components

### Portable skills

A skill packages a repeatable workflow in a `SKILL.md` file and optional supporting references or scripts. It explains when to use the workflow, how to execute it, and how to verify the result.

### Project context

Each Synanton product repository owns its implementation facts and domain context. Examples include:
- glossary and domain model;
- architecture decision records;
- API and event contracts;
- security and permission model;
- test commands and repository conventions.

Agent Forge must not become a stale mirror of those materials.

### Runtime adapters

Adapters describe how a runtime discovers, installs, invokes, and supplies tools to skills. Runtime-specific capabilities must be verified rather than assumed.

### Platform adapters

Platform adapters translate workflow intent into host-specific operations: GitHub issues and pull requests, GitLab issues and merge requests, CI status, and repository operations. The skill should remain independent of the platform where practical.

### Evaluations

Evaluation cases define a task, available context, constraints, expected properties, and failure conditions. They test outcomes, not merely whether the agent repeated the instructions.

## Synanton ownership boundaries

The following boundaries are architectural guidance and must be checked against current project documentation before implementation:

| Component | Primary ownership |
|---|---|
| Ontony | Ontology, domain meaning, feedback qualification |
| GraphLab | Knowledge graph and retrieval |
| Platform | Integration, orchestration, security boundaries |
| GPU Runtime | Model serving |
| Model Lab | Dataset building, evaluation, training, model delivery |

A cross-boundary change must identify affected owners, contracts, and repositories. Do not silently move responsibility between components.

## Evidence and model agreement

Model agreement is not ground truth. Agreement may still be wrong, and disagreement is an investigation signal rather than an automatic training label. Assertions should be checked against authoritative source data, provenance, ontology constraints, and applicable contracts.

## Typical change flow

1. Understand the task and inspect repository guidance.
2. Clarify ambiguity and identify assumptions.
3. Establish domain and architecture impact.
4. Write an agreed, testable specification.
5. Create dependency-aware work items when useful.
6. Implement with focused tests.
7. Review specification compliance and engineering quality separately.
8. Record decisions and evidence; update skills only when a reusable lesson is demonstrated.
