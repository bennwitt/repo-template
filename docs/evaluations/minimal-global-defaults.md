# Minimal global defaults

Evaluated 2026-12-11 on a Claude Code and Codex machine (`claude-codex-github` profile). The
question: what does every session load before any work starts, and how little can that be?

## What a default costs

Both clients start a session with a list of every skill the model may invoke: its name and
description. A skill with `disable-model-invocation: true` is left out, so it costs nothing
until someone types its name. Claude Code also lists the skills of every plugin that is on,
the names of each connected MCP server's tools, and each server's instructions. A skill's
body loads only when the skill runs.

The figures below count characters of name plus description, read with the catalog's own
frontmatter reader, and estimate tokens at four characters each. Claude Code may shorten long
descriptions when its list is full, so the plugin figures are upper bounds.

## Before and after

| Loaded in every session | Before | After | Saved |
| --- | --- | --- | --- |
| Global skills linked | 51 | 5 | 46 |
| Global skills listed | 30 (7,920 characters, about 1,980 tokens) | 5 (1,111 characters, about 280 tokens) | about 1,700 tokens (86%) |
| Plugins on by default | 10 | 3 | 7 |
| Plugin skills, commands and agents listed | 28 (8,549 characters, about 2,140 tokens) | 2 (210 characters, about 50 tokens) | about 2,090 tokens (98%) |
| Plugin MCP tool names and server instructions | 59 names and 2 instruction blocks, about 1,900 tokens | none | about 1,900 tokens |
| **Total under repo-template's control** | **about 6,000 tokens** | **about 330 tokens** | **about 5,700 tokens (94%)** |

The skill and plugin-listing rows are measured from the files. The MCP row is an estimate from
one session's prompt: 32 `chrome-devtools` tool names, 22 `greptile`, 3 `microsoft-learn` and 2
`atlassian`, plus the instructions `greptile` and `microsoft-learn` send. Codex shows the same
skill list against its 40,000-character budget: 7,920 characters before, 1,111 after.

## Global skills: five

`repo-template`, `code-review`, `diagnosing-bugs`, `tdd` and `github-workflow` stay global.
`repo-template` is how an agent finds and selects everything else; review, debugging and
test-first work apply in every repository and match the four personal skills a Copilot machine
gets; `github-workflow` pairs with the global read-only GitHub server.

The other 46 moved from `.agents/skills/` to `.agents/packs/` with their files unchanged. Of
them, 25 were listed in every session and 21 ran only when typed. The typed-only ones cost no
context, but they filled the skill picker in every repository, so they moved too.

| Pack | Members that were global |
| --- | --- |
| `planning` (new) | `ask-matt`, `domain-modeling`, `grill-me`, `grill-with-docs`, `grilling`, `research`, `setup-matt-pocock-skills`, `to-questionnaire`, `to-spec`, `to-tickets`, `triage`, `wait-what`, `wayfinder` |
| `implementation` (new) | `implement`, `implement-spec`, `property-based-testing`, `prototype` |
| `codebase-design` (new) | `codebase-design`, `domain-modeling`, `improve-codebase-architecture`, `legacy-modernizer`, `spec-miner` |
| `python` (new) | `ruff`, `uv` |
| `docker` (new) | `compose-gpu-serving`, `docker-build-strategies`, `docker-compose-patterns`, `docker-destructive-guardrails` |
| `github` (new) | `git-guardrails-claude-code`, `github-actions-hardening`, `github-issues`, `pr` |
| `productivity` (new) | `claude-handoff`, `handoff`, `loop-me`, `retro`, `teach`, `wizard` |
| `writing` (new) | `code-documenter`, `writing-beats`, `writing-for-agents`, `writing-fragments`, `writing-shape` |
| `skill-authoring` (new) | `find-skills`, `skill-scanner`, `writing-for-agents` |
| `fastapi` | `fastapi` |
| `security` | `supply-chain-risk-auditor` |

`domain-modeling` is in two packs because the planning skills and the architecture skills
both call it; `writing-for-agents` is in two for the same reason. `setup-matt-pocock-skills`
sits in `planning`, whose `to-spec`, `to-tickets`, `triage` and `wayfinder` read what it
configures.

## Plugins: three on

| Plugin | Before | After | Listed entries | Why |
| --- | --- | --- | --- | --- |
| `pyright-lsp` | on | on | 0 | A language server; lists nothing. |
| `typescript-lsp` | on | on | 0 | A language server; lists nothing. |
| `remember` | on | on | 2 | Session memory that a machine may already be capturing; turning it off would stop that silently. |
| `atlassian` | on | off | 6 | Needs a sign-in, and applies only where Jira or Confluence is used. |
| `chrome-devtools-mcp` | on | off | 7, plus 32 tool names | Browser work comes from the `playwright` or `stagehand` pack. |
| `greptile` | on | off | 2, plus 22 tool names and the longest server instructions | Needs a sign-in. |
| `microsoft-docs` | on | off | 3, plus 3 tool names and server instructions | Applies to Azure and Microsoft work. |
| `hookify` | on | off | 6 | Used only while writing hook rules. |
| `skill-creator` | on | off | 1 | Used only while writing a skill. |
| `claude-code-setup` | on | off | 1 | Used once, when setting Claude Code up for a project. |

A plugin that is off stays installed. `/plugin` turns it on for one machine, and `globals`
keeps a switch changed there.

## What did not change

- **Global MCP servers.** `github` and `huggingface` are still installed on every machine, and
  `microsoft-learn` for Codex. In Claude Code they cost a few tool names each; their cost in
  Codex was not measured. The GitHub server stays because `github-workflow` depends on it.
- **`remember`.** Its session-start hook adds its saved history to each session. That grows
  with use and is the default to watch next.
- **Outside the portable settings.** Client-bundled skills, skills and plugins synced from a
  claude.ai account, and claude.ai connectors load in every session too. repo-template doesn't
  manage them.
- **The standards repository itself.** Its `.claude/skills/` mirrors the global skills only,
  and it can't select packs for itself, so a session here lists five skills. Read a pack skill
  it needs from `.agents/packs/<name>/SKILL.md`.

## What a repository does now

A repository that relied on a former global skill selects it:

```bash
repo-template check . --pack python --skill research
repo-template update . --pack python --skill research --no-input
repo-template check .
```

Selections a repository already recorded are unchanged. A workflow guide a repository already
has is project-owned, so it still calls the moved skills global; the guide generated for a new
repository names each skill's pack.
