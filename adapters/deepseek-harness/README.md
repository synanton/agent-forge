# DeepSeek Harness adapter

## Status

Experimental. Treat DeepSeek Harness as an evolving agent runtime. Do not make the portable skill format depend on its internal plugin APIs.

## Initial experiment

1. Pin a specific DeepSeek Harness release or commit for the test.
2. Determine whether and how it loads filesystem-based `SKILL.md` instructions.
3. Test one simple portable skill without custom plugins.
4. Record tool invocation, context limits, approval behavior, and failure modes.
5. Only then design a native plugin for capabilities that cannot be expressed as portable skills.

Potential future plugins include Synanton context retrieval, GitHub/GitLab operations, and evaluation reporting. These are exploratory ideas, not implemented integrations.

Upstream: https://github.com/deepseek-ai/deepseek-harness
