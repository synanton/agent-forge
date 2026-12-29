# OpenCode adapter

## Intended approach

Use portable skill folders and OpenCode's documented skill discovery. For repository-local skills, prefer the shared `.agents/skills/<skill-name>/SKILL.md` convention where it is supported by the installed OpenCode version.

## Validation checklist

- [ ] Confirm the current OpenCode skill discovery paths.
- [ ] Install one skill in a test repository.
- [ ] Confirm the skill is discoverable and its description is surfaced.
- [ ] Invoke it explicitly and verify that project-local instructions are respected.
- [ ] Record the tested OpenCode version and any limitations.

Reference: https://opencode.ai/docs/skills
