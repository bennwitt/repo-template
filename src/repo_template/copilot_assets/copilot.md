# GitHub Copilot in VS Code

Open the repository root in VS Code. Sign in with your organization's GitHub Copilot
account, open a Copilot agent session, and choose a model available to that account.
The shared project instructions live in `AGENTS.md`. The three team skills ship in
this checkout and work without a local standards installation, Claude Code, or Codex.

Use **Chat: Open Customizations** to inspect **Instructions** and **Skills**. Look for
`code-review`, `diagnosing-bugs`, and `tdd`. To verify use, stage a small change and
ask Copilot to “Use the code-review skill to review my staged changes.” Inspect the
response, references, and tool activity. The catalog shows available workflows.
A skill invocation or a trace of the agent reading its instructions is evidence of use.
The repository's skill receipts record Claude Code invocations only.

## Optional MCP servers

Your organization controls which models, tools, and MCP servers are available. In
**Chat: Open Customizations → MCP Servers**, select a server your organization
distributes. Verify access by asking for a read operation and inspecting the tool call.
With MCP disabled, the shared instructions and three team skills still work.

A maintainer can publish the catalog's Microsoft Learn documentation tools, Azure DevOps tools or GitHub
repository reading tools for this repository. Preview first:

```bash
repo-template check . --copilot-mcp microsoft-learn
repo-template update . --copilot-mcp microsoft-learn --no-input
repo-template check .
```

With the standards catalog installed, `repo-template globals --list --repo .` shows the
available and selected Copilot servers. Use `github` for the GitHub read-only endpoint. Its token reference resolves
`GITHUB_PERSONAL_ACCESS_TOKEN` on the host running the session. Keep the read-only
credential there. Select `azure-devops` for read-only Azure Boards, Repos and Pipelines tools.
Sign in with Microsoft Entra ID and provide the organization with each request.
Repeat the option to select multiple servers. To withdraw a selection,
preview and apply `--remove-copilot-mcp NAME`. Claude Code also discovers the shared
root `.mcp.json`. Review all entries before trusting a workspace. Organization-managed
servers can be configured independently of this file.

[VS Code instructions](https://code.visualstudio.com/docs/agent-customization/custom-instructions) ·
[Agent skills](https://code.visualstudio.com/docs/agent-customization/agent-skills) ·
[MCP configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)
