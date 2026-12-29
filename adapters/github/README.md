# GitHub platform adapter

GitHub is the canonical home of Agent Forge source, pull requests, Actions validation, and tagged skill releases.

Portable workflows should describe intent (inspect a change, create a work item, open a review) and delegate GitHub-specific operations to this adapter or an authorized GitHub tool.

Document and test:
- repository and branch operations;
- issues and project planning;
- pull requests and review;
- Actions and status checks;
- release and artifact publication.

Prefer least-privilege tokens or managed app permissions. Never store credentials in this repository.
