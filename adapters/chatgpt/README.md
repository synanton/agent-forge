# ChatGPT adapter

## Intended approach

Use the supported ChatGPT Skills experience when it is available to the account and workspace. Keep skill content portable and document any packaging or invocation differences here.

Tool access is separate from skill instructions. GitHub, GitLab, local files, and other systems require supported connected apps, plugins, or other authorized integrations.

## Limitations

- Skills availability varies by plan, workspace settings, and product surface.
- A skill does not itself grant repository access, shell access, credentials, or permission to perform external actions.
- Validate explicit and automatic skill selection separately.

References:
- https://help.openai.com/en/articles/20001066-skills-in-chatgpt
- https://developers.openai.com/plugins/concepts/skills
