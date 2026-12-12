# repo-template

**repo-template gives a team one place to maintain the checks its code must pass and the workflows its AI assistants use.** Use the CLI to start a tested Python project, bring an existing repository up to standard, or equip your assistant for a specific job in a project of any language.

## Why it exists

Imagine joining a team building a document-search service. The tests run on a colleague’s laptop, the review checklist lives in a chat thread, and your coding assistant has no idea why the team chose this design. Copying the last project gives you a starting point. Six months later, when the team improves a check, someone has to find and update every copy.

With repo-template, the team maintains one versioned set of defaults. A new Python/uv repository gets working tests, continuous integration (CI), and a place to record decisions. In an existing project, you can preview what has changed since adoption and decide how to handle local edits. The same standards checkout also supplies **skills**, written workflows your AI assistant can follow for tasks such as reviewing a design or checking a technical claim.

## Who uses it

| When you’re… | What you can do |
| --- | --- |
| A developer starting the document-search service | Create a repository with pytest, Ruff, type checks and CI. Run the first test before writing application code. |
| An architect or researcher reviewing the proposed design | Combine the architect and researcher roles to find relevant skills. Give your assistant the proposal and the SDK version, then ask for a decision note that distinguishes verified behavior from assumptions. |
| A contributor working in another team’s repository | Add skills to your own checkout with personal adoption. You can review the design using your assistant while the team keeps its existing tools and tracked files. |
| A technical lead preparing a stakeholder update | Give your assistant the last milestone, the latest test results and the decisions people actually made. Use the stakeholder-update exercise to turn those notes into a brief for the project sponsor. |
| A maintainer responsible for several repositories | Change a default once in the standards repository. Preview each project’s update and review any files the project has customized. |

## From a design question to a working checkout

Suppose you’re the architect in that review. Your **machine profile** chooses your clients and default host. A **professional role** previews skills for the task on either machine profile. You choose which skills to add, individually or as a **pack**. Here the architect and researcher roles share a skill for checking technical claims against sources. The enterprise architecture pack supplies it alongside a design-review skill.

![Terminal demo. A personal installation adds architecture-designer and source-driven-development to a Claude Code and Codex checkout. The final check reports that standards are current.](docs/images/personal-architecture-demo.png)

In this run, Git status was clean before and after. The two skills were available in the contributor’s checkout, and teammates had nothing new to commit.

## Start here

**New to repo-template?** On macOS or Linux, choose the [Claude Code and Codex setup for GitHub](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#1-set-up-or-update-the-machine) or the [Copilot setup for Azure DevOps](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#copilot-only-machines-with-azure-devops). Once the CLI is installed, choose the example that fits your work.

### Start a new service

From the directory where you keep projects, create a repository and run its smoke test.

```bash
repo-template new document-search
cd document-search
uv run pytest
```

The generated project starts with one passing test. Open its `AGENTS.md` to see the commands your team and coding assistant can use for the next change.

### Review a design in an existing team project

From the root of a Git checkout that has **not yet adopted repo-template**, preview the two roles and the proposed personal installation. Both commands are read-only.

```bash
repo-template globals --list roles --role ai-solutions-architect --role researcher --repo .
repo-template check . --personal --pack enterprise-architecture
```

Look for `skill:source-driven-development` in the first result. The arrow lists both roles that supply it. If you want the proposed changes, apply the pack and verify the result.

```bash
repo-template update . --personal --pack enterprise-architecture
repo-template check .
```

A successful final check prints `Standards are current.` For a project that already uses repo-template, follow the [everyday checklist](QUICK_LIST.md) to add skills under its recorded setup.

Then open your assistant in the project, supply your proposal, and ask a concrete question.

> Review our document-search proposal against the attached requirements and SDK version. Which claims can you verify? Compare the proposed design with one alternative, and name one test that would change your recommendation.

## Work with a repository

| I want to… | Open this guide |
| --- | --- |
| <a name="github-copilot-in-vs-code"></a>Start a Python/uv project or adopt a repository | [Create, adopt and update a repository](docs/project-baseline.md) covers the full baseline, shared skills and personal adoption. |
| Diagnose globals errors | [Vendored skill troubleshooting](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#vendored-skill-files-reported-as-untracked) covers unexpected untracked files and catalog mismatches. |
| Look up a command | The [cheat sheet](CHEAT_SHEET.md) has copyable commands for updates, pack selection and troubleshooting. |
| Use the workbench for a professional task | [Professional roles](docs/professional-roles.md) has worked exercises and explains how to combine roles. |
| <a name="catalog-every-skill-where-it-applies-and-where-it-comes-from"></a><a name="try-the-taxonomy-checker"></a>Find a skill or pack | [Choose skills for a project](docs/skill-packs.md) explains selection: five skills are global, and a project selects the rest. The [full catalog](SKILL_CATALOG.md) lists packs and skill licenses. Try the [taxonomy checker](docs/skill-packs.md#try-the-taxonomy-checker) with sample data. |
| <a name="engineering-workflow"></a>Take a feature from idea to review | [Engineering workflows](docs/engineering-workflows.md) maps tasks to skills for specification, implementation, testing and review. |
| <a name="mcp-development-baseline"></a>Connect a tool to an agent | [MCP servers](docs/mcp-servers.md) explains available connections, where settings live and how to verify them. |

## Maintain the standards

| I want to… | Open this guide |
| --- | --- |
| Understand a machine or project update | [Machine settings](docs/machine-settings.md) explains skill links, backups and settings. [File ownership](docs/project-baseline.md#who-owns-each-generated-file) explains how updates handle project edits. |
| <a name="add-update-or-remove-a-skill"></a>Change the CLI, templates or catalog | [Develop repo-template](docs/contributing.md) covers the test suite, source layout and skill upgrades. [Catalog maintenance](docs/maintenance.md) covers version checks, optional integrations and automation. |
| Understand a decision or a release | Read the [glossary](GLOSSARY.md), [architecture decisions](docs/adr/README.md), [skill evaluations](docs/skill-evaluation.md) or [changelog](CHANGELOG.md). |

The code and documentation use the [MIT license](LICENSE). Vendored skills retain their [upstream licenses and notices](THIRD_PARTY_NOTICES.md).
