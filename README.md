# repo-template

[![CI](https://github.com/bennwitt/repo-template/actions/workflows/ci.yml/badge.svg)](https://github.com/bennwitt/repo-template/actions/workflows/ci.yml)
[![macOS](https://github.com/bennwitt/repo-template/actions/workflows/macos.yml/badge.svg)](https://github.com/bennwitt/repo-template/actions/workflows/macos.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)

**One maintained place for the checks your code must pass and the workflows your AI assistants follow.** A small CLI creates a tested Python project, brings an existing repository up to standard, and gives Claude Code, Codex, GitHub Copilot or pi the skills a project needs, in a repository of any language.

```bash
repo-template new document-search     # a Python/uv project whose first test already passes
repo-template check .                 # what would change here; writes nothing
repo-template update . --pack react   # apply it, and add the skills this project uses
```

## What you get

| | |
| --- | --- |
| **A baseline that works on day one** | pytest, Ruff, strict mypy, CI, Dependabot, a secret scan before every commit, and an `AGENTS.md` that tells people and assistants how to work in the project. |
| **Commits and pull requests that explain themselves** | A commit with no message opens on a draft written from the staged change. After a push, the pull request's description is filled in from its diff. You edit both; neither can block you. |
| **Skills where they apply** | Five skills are on every machine. Everything else is a **pack** that a repository selects, so a session starts with the workflows for its own stack and nothing else. |
| **A catalog you can trust** | About 50 packs and more than 200 skills. A vendored skill is pinned to an upstream commit and scanned before it is accepted, and every skill is listed with its source and license in the [skill catalog](SKILL_CATALOG.md). |
| **Updates that ask first** | `check` is read-only. `update` never overwrites a file you changed without showing you the difference, and backs up what it replaces on your machine. |
| **No tool connected by default** | No MCP server is installed until a machine or a pack asks for one, and the ones on offer are read-only unless you grant more. |

## Why it exists

Picture a team building a document-search service. The tests run on one laptop, the review checklist lives in a chat thread, and the coding assistant doesn't know why the team chose its design. Copying the last project gives a starting point. Six months later, when someone improves a check, every copy has to be found and fixed by hand.

With repo-template the team keeps one versioned set of defaults. A new repository starts from them, an existing one previews what changed since it adopted them, and the same checkout supplies **skills**: written workflows an assistant follows for work such as reviewing a design, debugging a failure or checking a technical claim against its sources.

## Quick start

**1. Set up the machine** (macOS or Linux). You need Git, Node 22 or 24 and, for the default profile, Claude Code.

```bash
curl -fsSLO https://raw.githubusercontent.com/bennwitt/repo-template/main/setup-machine.sh
bash setup-machine.sh
```

The script installs the CLI, previews every change before making it, and asks before each optional tool. Run it again with `--check` at any time to see what is set up. It saves one of two **machine profiles**: Claude Code and Codex with GitHub, or GitHub Copilot with Azure DevOps. The [machine guide](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#1-set-up-or-update-the-machine) has the prerequisites and the [Copilot setup](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#copilot-only-machines-with-azure-devops).

**2. Choose how a repository takes part.**

| The repository is… | Use | What it changes |
| --- | --- | --- |
| A new Python/uv project | `repo-template new NAME` | Creates the full baseline: tests, lint, types, CI, hooks and docs. |
| An existing Python/uv project your team owns | `repo-template update .` | Adds what is missing and asks about each file that differs. |
| Your team's, in another language | `repo-template update . --packs-only --pack NAME` | Only a manifest, skill links and the pack's MCP servers. |
| Someone else's | `repo-template update . --personal --pack NAME` | Nothing tracked or visible: the skills exist in your checkout alone. |

Put `check` in place of `update` in any row to see the plan first. [Create, adopt and update a repository](docs/project-baseline.md) covers each one.

**3. Give the assistant what the work needs.**

```bash
repo-template globals --list --repo .        # every pack and skill, marked if selected here
repo-template update . --pack fastapi        # a whole pack
repo-template update . --skill postgres-pro  # or one skill
```

Then start a new session in the repository. The [everyday checklist](QUICK_LIST.md) is the short version of all three steps.

## An example: review a design in a team project

You're the architect reviewing the document-search proposal, in a repository that hasn't adopted repo-template. A **professional role** previews the skills that fit a job, and two roles can be combined. Both commands are read-only:

```bash
repo-template globals --list roles --role ai-solutions-architect --role researcher --repo .
repo-template check . --personal --pack enterprise-architecture
```

Apply it, and verify:

![Terminal demo. A personal installation adds architecture-designer and source-driven-development to a Claude Code and Codex checkout. The final check reports that standards are current.](docs/images/personal-architecture-demo.png)

Git status was clean before and after: the two skills are in your checkout, and teammates have nothing new to commit. Now open your assistant, attach the proposal, and ask something concrete:

> Review our document-search proposal against the attached requirements and SDK version. Which claims can you verify? Compare the proposed design with one alternative, and name one test that would change your recommendation.

[Professional roles](docs/professional-roles.md) has four worked exercises like this one.

## What's in the catalog

Five skills are global: `repo-template`, `code-review`, `diagnosing-bugs`, `tdd` and `github-workflow`. A repository selects the rest by pack.

| Area | Packs |
| --- | --- |
| Agents and evaluation | `langchain`, `pi`, `mcp`, `agent-patterns`, `agent-evals`, `prompt-optimization`, `skill-authoring` |
| Web and chat interfaces | `react`, `assistant-ui`, `openui`, `openwebui`, `ux`, `typescript`, `playwright`, `stagehand` |
| Services and data | `fastapi`, `python`, `api`, `databases`, `mongodb`, `neo4j`, `retrieval`, `knowledge-graph`, `taxonomy`, `golang`, `spring-boot` |
| Models and machine learning | `local-inference`, `ml-engineering`, `vision`, `foundry` |
| Cloud and operations | `azure`, `azure-devops`, `docker`, `github`, `security`, `sre`, `performance`, `atlassian` |
| Ways of working | `planning`, `implementation`, `delivery`, `dev-workflows`, `codebase-design`, `enterprise-architecture`, `pragmatic-design`, `algorithms`, `cli`, `writing`, `productivity` |

Some packs bring a read-only MCP server with their skills, such as current documentation for LangChain, FastMCP or assistant-ui. [Choose skills for a project](docs/skill-packs.md) describes every pack, and the [full catalog](SKILL_CATALOG.md) lists each skill with its source and license.

| Assistant | How it gets the skills |
| --- | --- |
| Claude Code | Links in `~/.claude/skills` and the repository's `.claude/skills`; pack servers in `.mcp.json`. |
| Codex | Links in `~/.agents/skills` and the repository's `.agents/skills`; pack servers in an ignored `.codex/config.toml`. |
| GitHub Copilot | Personal skills and read-only Azure DevOps and Microsoft Learn servers, under the Copilot machine profile. |
| pi | Reads the same `.agents/skills` folders itself. [Use the catalog from pi](docs/skill-packs.md#use-the-catalog-from-pi) covers its MCP setup. |

## Find a guide

### Work with a repository

| I want to… | Open this guide |
| --- | --- |
| <a name="github-copilot-in-vs-code"></a>Start a Python/uv project or adopt a repository | [Create, adopt and update a repository](docs/project-baseline.md) covers the full baseline, packs-only and personal adoption, and [who owns each generated file](docs/project-baseline.md#who-owns-each-generated-file). |
| <a name="catalog-every-skill-where-it-applies-and-where-it-comes-from"></a><a name="try-the-taxonomy-checker"></a>Find a skill or pack | [Choose skills for a project](docs/skill-packs.md) explains selection, and the [full catalog](SKILL_CATALOG.md) lists packs and licenses. Try the [taxonomy checker](docs/skill-packs.md#try-the-taxonomy-checker) with sample data. |
| Use the workbench for a professional task | [Professional roles](docs/professional-roles.md) has worked exercises and explains how to combine roles. |
| <a name="engineering-workflow"></a>Take a feature from idea to review | [Engineering workflows](docs/engineering-workflows.md) maps tasks to skills for specification, implementation, testing and review. |
| <a name="mcp-development-baseline"></a>Connect a tool to an agent | [MCP servers](docs/mcp-servers.md) explains which servers exist, how a machine activates an optional one, where settings live and how to verify them. |
| Look up a command | The [cheat sheet](CHEAT_SHEET.md) has copyable commands for updates, pack selection and troubleshooting. |
| Fix an error from `globals` | [Troubleshooting](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#vendored-skill-files-reported-as-untracked) covers unexpected untracked files and catalog mismatches. |

### Maintain the standards

| I want to… | Open this guide |
| --- | --- |
| Understand a machine or project update | [Machine settings](docs/machine-settings.md) explains profiles, skill links, backups and merged settings. |
| Keep the catalog current | [Catalog maintenance](docs/maintenance.md) covers checking upstream for new releases, upgrading skills and MCP server pins, and the automation that opens tested pull requests. |
| <a name="add-update-or-remove-a-skill"></a>Change the CLI, templates or catalog | [Develop repo-template](docs/contributing.md) covers the test suite, source layout, and how to [add, update or remove a skill](docs/contributing.md#add-update-or-remove-a-skill) with its license record. |
| Understand a decision or a release | Read the [glossary](GLOSSARY.md), [architecture decisions](docs/adr/README.md), [skill evaluations](docs/skill-evaluation.md) or [changelog](CHANGELOG.md). |

## License

The code and documentation use the [MIT license](LICENSE). Vendored skills keep their upstream licenses, and a skill whose upstream states none is recorded as such; [third-party notices](THIRD_PARTY_NOTICES.md) lists every source.
