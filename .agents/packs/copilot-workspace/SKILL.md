---
name: copilot-workspace
description: Configure and verify personal or team Copilot skills and MCP connections in VS Code and Copilot CLI for an Azure Repos checkout.
---

# Copilot Workspace

Open the Azure Repos checkout in the environment where Copilot runs. Read the repository instructions and use the organization's Copilot sign-in. Look for project skills in `.github/skills` and personal skills in `~/.copilot/skills`. In a remote environment check the execution host's home directory.

In VS Code open Chat: Open Customizations and select MCP Servers. In Copilot CLI use `/mcp`. Select the Azure DevOps connection and complete Microsoft Entra sign-in. Verify with a read of a known work item, supplying the organization, project and ID. Use Microsoft Learn for product documentation. Confirm the tool call and returned work item before reporting that the connection works.

If discovery fails, check which Copilot harness is active, whether the organization permits MCP, and whether the endpoint is reachable. Verify skill discovery separately by invoking a skill by name in a new session. Personal machine setup applies across checkouts. Add tracked team configuration only when the team requests it.

[Copilot MCP configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration) · [Azure DevOps remote MCP](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server)
