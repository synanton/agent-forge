# Versioning and releases

## Initial policy

Agent Forge uses tagged releases for distributable skill sets. Until automated compatibility testing exists, treat releases as curated bundles rather than promising semantic compatibility across all runtimes.

## Proposed version semantics

- **MAJOR:** breaking changes to skill behavior, required inputs, output contracts, or installation/distribution conventions.
- **MINOR:** new skills, substantial backward-compatible workflow improvements, or new adapters.
- **PATCH:** clarifications, typo fixes, and non-behavioral corrections.

A release should identify:
- release tag and source commit;
- included skills and their versions;
- adapter compatibility that was actually tested;
- evaluation results and known limitations;
- migration notes for breaking changes.

Do not publish a release as production-ready solely because the metadata validator passes. It verifies structure, not the quality or correctness of agent outcomes.
