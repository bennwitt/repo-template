---
name: azure-pipelines-triage
description: Diagnose Azure Pipelines build and test failures using run IDs, stage and job timelines, task logs and the YAML revision that ran.
---

# Azure Pipelines Triage

Identify the organization, project, pipeline and run ID. Read the run, its source revision and stage/job results. Locate the first failing task and fetch its relevant log section. Skipped dependent jobs and final cleanup errors can obscure the first failure.

Inspect the YAML and referenced templates at the revision that ran. Compare a passing run on the same branch when available. Check whether agent image, dependencies, service connection, variable group or application code changed. When logs are unavailable, report the specific job and evidence needed. Keep secret and environment values out of excerpts.

Report the observed error, supported cause, smallest proposed change and how to verify it. Include a link to the run. Queuing, retrying, approving environments and changing service connections require their own authorization.

[Azure Pipelines troubleshooting](https://learn.microsoft.com/en-us/azure/devops/pipelines/troubleshooting/)
