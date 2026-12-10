# From a local checkout to a tested Azure Repos pull request

## Prepare the checkout

Run `repo-template check .` from the application repository. A fresh clone can need local
skill links, a virtual environment and Git hook configuration. Review the preview, run
`repo-template update .`, then `uv sync --locked --dev`. Open the checkout in Copilot.
The project instructions are in `AGENTS.md`. The shared Copilot skills are in
`.github/skills/`, including when Azure Repos hosts the repository.

| Developer task | Where to do it |
| --- | --- |
| Check a change locally | Run the commands below. The managed pre-commit hook runs the same quality checks and checks staged additions for secrets. |
| Capture a bug or feature | In Boards → Work items, create a work item. Include reproduction steps and expected behavior for a bug, or acceptance criteria for a feature. Available work item types depend on the project's process. A team can save recurring fields as a work item template. [Work item templates](https://learn.microsoft.com/en-us/azure/devops/boards/backlogs/work-item-template) |
| Explain and review a change | Azure Repos loads `.azuredevops/pull_request_template.md` from the default branch. Ask Copilot to draft answers from the diff and test output, then review and submit them in Repos. [PR templates](https://learn.microsoft.com/en-us/azure/devops/repos/git/pull-request-templates) |
| Review dependency updates | The pipeline's weekly scheduled run reports available uv lock updates. Review the report, update the lockfile on a branch, test it and open a PR. The schedule produces a report only. |

## Give the team reusable bug and feature forms

In **Project settings → Boards → Team configuration → Templates**, select the team and a
work item type available in its process, then **New template**. Save the following prompts
as field defaults and use **Copy link** to share the team's form. Azure Boards stores these
templates per team and work item type. [Manage work item templates](https://learn.microsoft.com/en-us/azure/devops/boards/backlogs/work-item-template)

| Template | Prompts to save |
| --- | --- |
| Bug report | What happened? What did you expect? List reproduction steps, environment, affected version and evidence. How will we verify the fix? |
| Feature request | Who needs the change? What problem do they face? Describe the proposed behavior, alternatives and testable acceptance criteria. |

## Connect the pipeline once per Azure repository

1. Review the files going into the initial commit. Commit the pipeline, the PR template,
   `pyproject.toml`, `uv.lock`, source, tests and other intended standards. Push that commit
   to the Azure repository's default branch through your team's normal process. The generated
   pipeline uses `main`. Adjust its branch filters if your default branch has a different name.
2. In **Pipelines → New pipeline**, choose **Azure Repos Git**, your repository, then
   **Existing Azure Pipelines YAML file**. Choose the branch and `/azure-pipelines.yml`.
   Run it and confirm the quality checks pass. Open the run's **Tests** tab for pytest results.
   If the run stays queued, check whether your organization has parallel job capacity and an
   available agent in the selected pool. [Azure Repos pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/repos/azure-repos-git) · [Publish test results](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2)
3. In **Repos → Branches**, open the target branch's **… → Branch policies**. Under
   **Build validation**, add the pipeline, choose **Automatic** and **Required**, and save.
   This is what queues a validation build when a PR changes. If the controls are unavailable,
   ask a project administrator to configure them. Choose the team's minimum reviewer count,
   comment-resolution requirement and linked-work-item policy here too. [Branch policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies)

## Take a work item through its first PR

1. Open the Boards item and note its ID. Create a feature branch from the default branch,
   make the change, and add a test for the behavior.
2. Run the same checks locally that the pipeline runs.

   ```bash
   uv sync --locked --dev
   uv run ruff check .
   uv run ruff format --check .
   uv run mypy src
   uv run pytest
   ```

3. Review and stage the intended files by name. Ask Copilot to use the code-review skill
   on the staged diff. Commit, push the feature branch, and choose **Repos → Pull requests →
   New pull request**. Select the correct source and target, complete the template, link
   the work item with the **Work items** control, add reviewers and create the PR.
4. Open the required build from the PR. For a failure, inspect the failing step's log or
   the Tests tab. Push the fix to the same branch and confirm the new revision passes.
   Resolve review comments, obtain the required approvals, and select **Complete**.
   Verify the merge and linked work item in Azure DevOps.

To draft the PR description in VS Code or Copilot CLI, ask:

> Read .azuredevops/pull_request_template.md and the diff from the target branch to HEAD.
> Draft a description I can paste into Azure Repos. Link the work item if I supplied one,
> give a reviewer verification steps, and identify the rollback. Check a box only when
> there is evidence for this revision. Show me the draft before publication.

With a configured Azure DevOps MCP connection, sign in with Microsoft Entra ID and ask Copilot
to read a specific work item or summarize a failing build using its organization, project and
ID. Review the returned tool result. Publishing, approvals and policy changes use the Azure UI
and your organization's permissions.
