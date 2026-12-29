# OpenCode adapter

## Status

Verified against **OpenCode 1.19.6** on Linux on **2026-12-29** in an isolated temporary
repository with isolated `HOME`/XDG directories.

## Discovery

OpenCode discovers project skills from:

- `.opencode/skills/<skill-id>/SKILL.md` (preferred project path)
- `.claude/skills/<skill-id>/SKILL.md` (project compatibility path)
- `.agents/skills/<skill-id>/SKILL.md` (project compatibility path)

It also reads global skill paths and explicit `skills.paths` / `skills.urls` config entries.
See the current OpenCode documentation for precedence: https://opencode.ai/docs/skills

The skill ID comes from the path/directory name, not the frontmatter `name` (which is a
display label). A `description` is required for the skill to be advertised to the model.
Agent Forge convention is a lowercase kebab-case directory ID matching the frontmatter
`name`.

## Installation

Use the portable installer:

```bash
python3 scripts/install-opencode-skills.py --target /path/to/repository
python3 scripts/install-opencode-skills.py --target /path/to/repository --layout agents
python3 scripts/install-opencode-skills.py --target /path/to/repository --dry-run
```

It copies every `skills/<skill-id>/` directory, including supporting files, to:

- `--layout opencode` (default): `<target>/.opencode/skills/<skill-id>/`
- `--layout agents`: `<target>/.agents/skills/<skill-id>/`

Existing destinations are not overwritten unless `--force` is supplied. The installer
requires valid frontmatter `name` matching the directory ID and a non-empty `description`.

## Clean-environment verification

Run the verifier against the locally installed OpenCode executable:

```bash
python3 scripts/verify-opencode-adapter.py
python3 scripts/verify-opencode-adapter.py --opencode-bin /path/to/opencode --layout opencode
```

The verifier creates a fresh temporary repository and isolated `HOME`/XDG environment,
installs all Agent Forge skills into the selected layout(s), runs `opencode --version` and
`opencode debug skill`, and checks that every expected skill is discovered with:

- matching ID, description, and `SKILL.md` content;
- a location under the isolated temporary repository;
- no missing or unexpected project skill entries.

It emits a JSON report and exits nonzero on failure. This verifies native discovery,
installation, and content loading by the runtime. It does **not** exercise a model-initiated
`skill` tool call in a configured provider session, which requires model credentials and is
a separate integration check.

## Runtime notes and limitations

- OpenCode loads config/skills at startup; restart OpenCode after installing or changing skills.
- Markdown skill gates remain workflow policy, not runtime enforcement. OpenCode `skill`
  permissions can control advertisement/loading, but this adapter installs no permission policy.
- Duplicate skill IDs are resolved by OpenCode precedence; avoid installing duplicate IDs
  unless an override is intended.
- Re-run the verifier after changing the OpenCode version; compatibility is only tested for the
  version recorded above.

## Validation checklist

- [x] Confirm the current OpenCode skill discovery paths (`opencode debug skill` + docs).
- [x] Install skills in an isolated clean test repository.
- [x] Confirm skills are discoverable and descriptions/content are surfaced.
- [ ] Invoke a skill through a configured model session and verify project-local instructions
      are respected (requires provider credentials; separate from the headless discovery smoke).
- [x] Record the tested OpenCode version and any limitations.
