# GitHub Copilot adapter

## Intended approach

Validate repository-level agent skill discovery using the current GitHub Copilot documentation. Keep the canonical skill source under `skills/`; use a tested packaging or synchronization step to publish into the directory expected by the target Copilot surface.

## Validation checklist

- [ ] Confirm supported skill paths for the Copilot product/surface being used.
- [ ] Install one skill in a test repository.
- [ ] Verify explicit and automatic discovery.
- [ ] Verify any required repository permissions and tool availability.
- [ ] Record product surface and version/date tested.

Do not assume that Copilot CLI, IDE, and GitHub.com agent experiences have identical capabilities.
