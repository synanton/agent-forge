---
name: synanton-architecture
description: Use when a change touches multiple Synanton components, shared contracts, or ownership boundaries; identify the authoritative owner and assess cross-project impact before implementation.
workflow:
  triggers:
    - "A change touches multiple Synanton components, shared contracts, or ownership boundaries."
    - "A change depends on which Synanton component or repository owns a behavior, contract, dataset, or runtime responsibility."
  preconditions:
    alignment: "required for cross-component or ownership-affecting changes"
    requires:
      - "The affected repositories and their current architecture documentation, ADRs, contracts, and local instructions"
  outputs:
    - "Ownership and impact map with affected components, contracts, risks, and required reviews"
  failure_modes:
    - block
    - request_alignment
    - escalate
    - record_open_question
---

# Synanton architecture

## Purpose
Help agents make changes consistent with Synanton's component responsibilities and explicit contracts.

## Ownership map
Treat this as a starting map, not a substitute for current project documentation. The owning repository's ADRs and contracts are authoritative and take precedence when they differ.
- Ontony: ontology, domain meaning, and feedback qualification. For its current research phase, Ontony ADR-001 (`docs/decisions/ADR-001-REPOSITORY-BOUNDARY.md` in the Ontony repository) also assigns Ontony ownership of corpus/task experiment manifests, teacher-generated and reviewed datasets, model training and artifact metadata, inference and evaluation harnesses, evidence-bearing extraction output contracts, and optional export adapters.
- GraphLab: knowledge graph, retrieval, ontology projections, graph lifecycle, UI, and evaluation; at the shared evidence boundary GraphLab owns canonical documents/chunks, dataset assembly, and run orchestration where its current contracts specify.
- Platform: integration, orchestration, and security boundaries.
- GPU Runtime: model serving and runtime infrastructure; do not conflate serving with model training, dataset building, or governance.
- Model Lab: dataset building, evaluation, training, and model delivery where established by its own project documentation. Do not assume Model Lab owns these responsibilities for Ontony; Ontony ADR-001 assigns them to Ontony for the current research phase.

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
