---
name: synanton-architecture
description: Use when a change touches multiple Synanton components, shared contracts, or ownership boundaries; identify the authoritative owner and assess cross-project impact before implementation.
---

# Synanton architecture

## Purpose
Help agents make changes consistent with Synanton's component responsibilities and explicit contracts.

## Ownership map
Treat this as a starting map, not a substitute for current project documentation:
- Ontony: ontology, domain meaning, and feedback qualification.
- GraphLab: knowledge graph and retrieval.
- Platform: integration, orchestration, and security boundaries.
- GPU Runtime: model serving.
- Model Lab: dataset building, evaluation, training, and model delivery.

## Workflow
1. Identify the component and repository that own the behavior being changed.
2. Read current architecture docs, ADRs, API/event contracts, and local instructions in each affected repository.
3. Trace upstream and downstream dependencies. Distinguish data ownership, execution ownership, and orchestration.
4. Identify whether the request crosses component boundaries or duplicates an existing responsibility.
5. Define contract changes, compatibility strategy, migration, permissions, failure handling, and observability.
6. Identify owners who need to review or approve the change.
7. Recommend the smallest change that preserves clear ownership. If ownership is disputed or undocumented, surface the decision instead of deciding implicitly.

## Output
An impact map: owning component, affected components, contracts, risks, required reviews, and recommended implementation boundary.

## Invariants
- Do not move ontology ownership into Platform or retrieval ownership into Ontony merely for implementation convenience.
- Do not conflate model serving with model training or dataset governance.
- Model agreement is not ground truth. Treat agreement as a signal, and validate claims against source evidence, provenance, ontology constraints, and contracts.
- Do not copy project-specific documentation into Agent Forge; link to its source of truth.
