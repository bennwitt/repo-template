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

- **MCP servers, at first.** This change left `github`, `huggingface` and (for Codex)
  `microsoft-learn` installed on every machine. A follow-up made all three optional: a
  Claude Code or Codex machine now gets no MCP server until it runs
  `repo-template globals --allow-mcp NAME`.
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

## Validation

- **Checks on the change:** 1,293 tests pass (`uv run pytest`), and `ruff check`,
  `ruff format --check` and `mypy src` are clean. Two new tests in `tests/test_catalog.py`
  name the five global skills and the three default plugins.
- **Fresh machine install (2026-12-12):** a new clone at `~/aiDevStandards` on this change,
  `uv tool install --editable`, then `repo-template globals --check` on a machine that had the
  old defaults. The preview showed 7 plugin switches and 46 skill links to remove, and nothing
  else. After `repo-template globals`, the check printed "Standards are current.",
  `~/.claude/skills` held the five links, and the machine's own folders there were untouched.
- **Measured session start:** `claude -p` with Haiku in an empty folder, counting the input
  tokens of a one-word exchange. With the old defaults reproduced (the 46 former global skills
  linked as project skills, the seven plugins switched on with `--settings`): 33,638 tokens.
  With the new defaults: 27,254 and 27,333 tokens in two runs. That is about 6,300 tokens
  saved, 19% of the starting prompt, in line with the file counts above. A new session listed
  47 skills in place of about 100; 7 of them come from repo-template's defaults.
- **Selecting a pack:** `repo-template new demo --pack python --skill research` on the fresh
  install linked `uv`, `ruff` and `research` from `~/.agents/packs/`, and its workflow guide
  names the packs.

## The next thing to trim

With the defaults at about 330 tokens, a repository's own selections are the larger cost. A
repository that selects 25 packs lists about 120 skills, about 9,400 tokens in every session
there and close to Codex's whole 40,000-character budget. Review a repository's selections
with `repo-template globals --list --repo .` and drop packs its work no longer uses with
`update --remove-pack NAME`.
