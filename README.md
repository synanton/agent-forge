# Synanton Agent Forge

**Portable engineering skills, workflows, integrations, and evaluations for AI agents working across Synanton projects.**

Agent Forge is the shared engineering capability layer for Synanton. It gives humans and AI agents a consistent way to understand a codebase, reason about architecture, plan changes, implement them safely, review evidence, and improve the workflows over time.

The project is designed to work across agent runtimes—including OpenCode, DeepSeek Harness, ChatGPT, and GitHub Copilot—and repository platforms including GitHub and GitLab. The core is runtime- and hosting-platform-independent; adapters provide environment-specific discovery and tool access.

> **Principle:** one portable source of engineering practice, many runtimes and repositories.

## What Agent Forge contains

- **Skills:** focused, composable `SKILL.md` workflow contracts with explicit triggers, preconditions, gates, outputs, and failure behavior.
- **Synanton engineering context:** shared architecture principles, ownership boundaries, terminology guidance, and engineering standards.
- **Adapters:** installation and tool-integration guidance for supported agent runtimes and repository platforms.
- **Evaluations:** repeatable cases that test whether a skill improves the quality of engineering outcomes.
- **Distribution:** versioned releases and repository-level installation so projects can adopt skills deliberately.

## Initial scope

The first milestone establishes a small, useful core:

| Skill | Purpose |
|---|---|
| `engineering-setup` | Inspect a repository and identify its conventions before changing it |
| `engineering-grilling` | Surface ambiguity, assumptions, risks, and unanswered questions; establish alignment when required |
| `domain-modeling` | Clarify domain concepts, terminology, invariants, and decisions |
| `synanton-architecture` | Apply Synanton ownership boundaries to cross-project changes |
| `to-spec` | Turn an agreed problem into a testable implementation specification |
| `to-tickets` | Break the specification into dependency-aware, reviewable work |
| `tdd` | Implement changes through explicit red-green-verification gates |
| `code-review` | Review specification compliance and engineering quality with traceable diff evidence |
| `workflow-router` | Discover the smallest useful skill sequence from skill metadata |

These are an initial baseline, not a mandate to use every skill on every task. Add specialized skills when repeated work demonstrates a need.

## Architecture

Agent Forge separates four concerns:

1. **Portable skills** describe workflows and decision rules.
2. **Project context** describes the actual product domain, code, contracts, ADRs, and local conventions. It remains in the owning project repository.
3. **Runtime adapters** explain how a harness discovers skills and invokes its available tools.
4. **Platform integrations** provide authenticated operations such as reading code, creating issues, or opening pull requests / merge requests.

A skill does not grant access to a tool, credential, repository, or local filesystem. Those capabilities must be explicitly provided by the runtime and authorized by the user or organization.

Workflow requirements in Markdown are policy contracts, not technical enforcement. Evaluations measure whether agents follow them; runtime adapters may add environment-specific enforcement where supported. See [Skill Authoring](docs/skill-authoring.md).

### Supported environments

| Environment | Intended integration |
|---|---|
| OpenCode | Native skill discovery; repository-local installation |
| DeepSeek Harness | Validate skill loading and runtime behavior; investigate native plugins separately |
| ChatGPT | Use supported Skills experiences and connected integrations where available |
| GitHub Copilot | Repository agent skills and GitHub-native workflows |
| GitHub | Source hosting, pull requests, Actions, releases |
| GitLab | Issues, merge requests, pipelines, and `glab` workflows |

Compatibility is validated incrementally. A row in this table is a target, not a claim that every feature is already implemented. ChatGPT Skills availability depends on the user's plan, workspace, and product surface.

## Synanton project boundaries

Agent Forge teaches agents to respect component ownership; it does not redefine it.

- **Ontony** owns ontology, domain meaning, and feedback qualification. During its current research phase, Ontony ADR-001 (`docs/decisions/ADR-001-REPOSITORY-BOUNDARY.md` in Ontony) also assigns it corpus/task experiment manifests, teacher-generated and reviewed datasets, model training and artifact metadata, inference/evaluation harnesses, evidence-bearing extraction output contracts, and optional export adapters.
- **GraphLab** owns knowledge-graph, retrieval, ontology-projection, and graph-lifecycle capabilities, including canonical document/chunk storage and dataset/run orchestration at the shared evidence boundary where its current contracts specify.
- **Platform** owns integration, orchestration, and security boundaries.
- **GPU Runtime** owns model serving and runtime infrastructure; do not conflate serving with dataset building, training, or governance.
- **Model Lab** owns dataset building, evaluation, training, and model delivery where established by its own project documentation. Do not assume Model Lab owns those responsibilities for Ontony; Ontony ADR-001 assigns them to Ontony for the current research phase.

When a task crosses these boundaries, the agent should identify affected owners, contracts, and repositories before proposing implementation. The relevant project repository remains the source of truth for its implementation and decisions.

Model agreement is not ground truth. Agreement or disagreement between models is a signal to investigate; claims still require evidence, provenance, and applicable domain or contract validation.

## Repository layout

```text
agent-forge/
├── skills/                 # Portable SKILL.md workflow contracts
├── docs/                   # Architecture, authoring, alignment, adapters, roadmap
├── references/             # Shared standards and templates
├── evaluations/            # Skill test cases and regression guidance
├── adapters/               # Runtime and platform integration guidance
├── scripts/                # Validation and distribution tooling
├── .github/workflows/      # CI for this repository
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

Project-specific glossaries, ADRs, contracts, and code documentation should not be copied here. Skills should point to the owning repository's authoritative sources. Ephemeral alignment records live in the local `.agent-forge/state/alignment/` directory and are gitignored.

## Using a skill

A skill is a folder containing a `SKILL.md` file. Runtime-specific installation may differ; keep the skill body portable and place environment-specific instructions in `adapters/`.

For local experimentation, copy or link the required skill folder into a runtime-supported skills directory. OpenCode supports repository-level skill discovery through `.opencode/skills/` (preferred) and `.agents/skills/` compatibility paths.

For OpenCode, use the repository installer and clean-environment verifier:

```bash
python3 scripts/install-opencode-skills.py --target /path/to/repository
python3 scripts/verify-opencode-adapter.py
```

Alignment records can be checked with `python3 scripts/validate-alignment-record.py <record.yaml>` (see [Alignment record contract](docs/alignment-record.md)). Changes to generated or digest-bearing artifacts can be pre-scoped with the read-only `python3 scripts/find-artifact-pins.py --repo-root . <paths>` check before alignment/specification. Follow the current documentation for each runtime; see [OpenCode adapter](adapters/opencode/README.md) for verified behavior and limitations.

See:
- [Skill authoring guide](docs/skill-authoring.md)
- [Alignment record contract](docs/alignment-record.md)
- [Architecture](docs/architecture.md)
- [Runtime and platform adapters](adapters/README.md)
- [Evaluation approach](evaluations/README.md)

## Development status

**Status: foundation / initial MVP.** Skill content and compatibility must be validated against real Synanton engineering tasks before being treated as production-ready.

Planned milestones:
1. Establish portable skill conventions and repository validation.
2. Pilot the core workflow on Ontony.
3. Add GitLab and GitHub workflow adapters.
4. Validate OpenCode, DeepSeek Harness, ChatGPT, and GitHub Copilot integrations.
5. Add regression evaluations and versioned distribution.

See the [roadmap](docs/roadmap.md).

## Contributing

Start with [CONTRIBUTING.md](CONTRIBUTING.md). Changes to a skill should explain the problem it solves, its trigger conditions, expected behavior, safety constraints, and how the change is evaluated.

## License

Apache License 2.0. See [LICENSE](LICENSE).
