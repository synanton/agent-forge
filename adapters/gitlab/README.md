# GitLab platform adapter

Use GitLab-native terminology and workflows for GitLab-hosted projects:

- issue, not GitHub issue;
- merge request (MR), not pull request (PR);
- pipeline and job status;
- labels, milestones, dependencies, and blockers.

Where available, use the authenticated `glab` CLI or an authorized GitLab integration. Confirm the user's GitLab tier before relying on native blocking relationships or other tier-specific features. A textual `Blocked by:` convention can be used as a fallback when native dependency links are unavailable.

Document tested GitLab versions, permissions, and commands before making this adapter normative.
