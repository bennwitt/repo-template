---
name: azure-boards
description: Read and triage Azure Boards work items, saved queries, acceptance criteria and links to delivery evidence in an Azure DevOps project.
---

# Azure Boards

Identify the organization, project and team from the request or the Azure Repos remote. Pass the organization in each Azure DevOps MCP call when the endpoint has no organization suffix.

For a work item, retrieve its type, state, area, iteration, acceptance criteria and relations by ID. Load comments or revisions when the question depends on a decision or change over time. For a backlog question, start with the team's saved query or iteration, then fetch the returned IDs in batches. Report the scope and any truncation. An empty result from one team does not establish that the organization has no matching items.

Link each finding to its work item. Distinguish recorded acceptance criteria from suggested edits. When asked to prepare an update, draft the exact field changes and identify the target work item. The catalog connection supports reads.

[Azure Boards documentation](https://learn.microsoft.com/en-us/azure/devops/boards/)
