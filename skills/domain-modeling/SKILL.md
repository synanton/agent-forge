---
name: domain-modeling
description: Use when changing domain concepts, terminology, business rules, entity relationships, events, or invariants; align the change with authoritative domain documentation and code.
---

# Domain modeling

## Purpose
Make domain changes explicit, coherent, and consistent across language, rules, data, and implementation.

## Workflow
1. Locate the authoritative glossary, domain model, ADRs, schemas, contracts, and relevant code. Prefer the owning repository's current sources.
2. Identify the domain concepts and distinguish entities, value objects, events, commands, policies, and derived measures where applicable.
3. Check that terms have stable, unambiguous meanings. Identify synonyms, overloaded terms, and conflicting definitions.
4. State invariants and business rules independently of implementation details.
5. Trace relationships, lifecycle transitions, ownership, provenance, and relevant permissions.
6. Check existing data and API compatibility, migrations, downstream consumers, and observability implications.
7. Propose glossary or ADR changes when the domain meaning or architectural decision genuinely changes.
8. Verify that tests and contracts express the intended domain behavior.

## Output
A concise domain change summary: terms, definitions, invariants, relationships, affected contracts, compatibility concerns, and documentation updates.

## Safety
- Do not invent business definitions to fill gaps; flag them for the domain owner.
- Do not treat database structure as the domain model by itself.
- Keep glossary definitions free of transient implementation details.
- Preserve provenance and distinguish observed data from inferred meaning.
