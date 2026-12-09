---
name: azure-repos-review
description: Review Azure Repos pull requests against their target branch, linked work items, policy results and outstanding discussion threads.
---

# Azure Repos Review

Resolve the organization, project, repository and pull request ID from the PR URL or local Azure Repos remote. Supply the organization on MCP calls. Read the PR's source and target, latest iteration, linked work items and discussion threads. Inspect the requested iteration's diff, or the merge-base diff when the corresponding revisions are available locally.

Check functional changes against the acceptance criteria and inspect relevant tests. Correlate build and policy evidence with the reviewed source revision. A successful build on an earlier iteration leaves the latest revision unverified. Identify already-addressed threads before proposing a finding.

Return findings by severity with file, line and revision, plus the PR or work-item link. Report missing policy evidence explicitly. A review request authorizes analysis. Voting, posting threads and completing a PR are separate actions.

[Azure Repos pull requests](https://learn.microsoft.com/en-us/azure/devops/repos/git/pull-requests)
