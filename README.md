# repo-template

Use repo-template to start a Python/uv project with pytest, Ruff, mypy and CI, or to bring an
existing repository up to the same standard. You can also add agent skills to a project in any
language, including a personal selection in a team checkout. The CLI previews changes and flags
edited files for review.

## Start here

**New machine?** Follow the [machine setup guide](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#1-set-up-or-update-the-machine) for Claude Code and Codex with GitHub, or the [Copilot setup guide](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#copilot-only-machines-with-azure-devops) for Azure DevOps. The machine profile chooses your clients and default repository host.

**Already set up?** From a project directory, try a read-only preview of the skills available to an architect and a researcher.

```bash
repo-template globals --list roles --role ai-solutions-architect --role researcher --repo .
```

The output shows which role supplies each skill and which selections the project already has.
The [everyday checklist](QUICK_LIST.md) walks through choosing a pack, previewing the change and verifying the result. Professional roles work on either machine profile.

## Work with a repository

| I want to… | Open this guide |
| --- | --- |
| <a name="github-copilot-in-vs-code"></a>Start a Python/uv project or adopt a repository | [Create, adopt and update a repository](docs/project-baseline.md) covers the full baseline, shared skills and personal adoption. |
| Look up a command | The [cheat sheet](CHEAT_SHEET.md) has copyable commands for updates, pack selection and troubleshooting. |
| Use the workbench for a professional task | [Professional roles](docs/professional-roles.md) has worked exercises and explains how to combine roles. |
| <a name="catalog-every-skill-where-it-applies-and-where-it-comes-from"></a><a name="try-the-taxonomy-checker"></a>Find a skill or pack | [Choose skills for a project](docs/skill-packs.md) explains selection. The [full catalog](SKILL_CATALOG.md) lists packs and skill licenses. Try the [taxonomy checker](docs/skill-packs.md#try-the-taxonomy-checker) with sample data. |
| <a name="engineering-workflow"></a>Take a feature from idea to review | [Engineering workflows](docs/engineering-workflows.md) maps tasks to skills for specification, implementation, testing and review. |
| <a name="mcp-development-baseline"></a>Connect a tool to an agent | [MCP servers](docs/mcp-servers.md) explains available connections, where settings live and how to verify them. |

## Maintain the standards

| I want to… | Open this guide |
| --- | --- |
| Understand a machine or project update | [Machine settings](docs/machine-settings.md) explains skill links, backups and settings. [File ownership](docs/project-baseline.md#who-owns-each-generated-file) explains how updates handle project edits. |
| <a name="add-update-or-remove-a-skill"></a>Change the CLI, templates or catalog | [Develop repo-template](docs/contributing.md) covers the test suite, source layout and skill upgrades. [Catalog maintenance](docs/maintenance.md) covers version checks, optional integrations and automation. |
| Understand a decision or a release | Read the [glossary](GLOSSARY.md), [architecture decisions](docs/adr/README.md), [skill evaluations](docs/skill-evaluation.md) or [changelog](CHANGELOG.md). |

The code and documentation use the [MIT license](LICENSE). Vendored skills retain their [upstream licenses and notices](THIRD_PARTY_NOTICES.md).
