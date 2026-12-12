# Connect and develop MCP servers

Model Context Protocol (MCP) servers let an agent use tools from a service such as GitHub or Microsoft Learn. This page covers where repo-template configures each server, how project selection works, and which fixtures to run when developing one. See the [server catalog](../SKILL_CATALOG.md#mcp-servers) for the client and tools of each server.

## MCP servers: none by default, optional per machine, and per pack

A Claude Code or Codex machine gets no MCP server by default: a connected server adds its
tools to every session in every repository. Three read-only servers wait for a machine to
activate them, and each activation stays on that machine:

```bash
repo-template globals --allow-mcp github            # GitHub's hosted read-only endpoint
repo-template globals --allow-mcp huggingface       # models, datasets and Spaces on the Hub
repo-template globals --allow-mcp microsoft-learn   # Microsoft and Azure docs, for Codex
repo-template globals --revoke-mcp huggingface      # take one out again
```

Restart the client afterwards. A machine that had these servers from an earlier release loses
them at its next `repo-template globals`, unless it changed the entry by hand. In Claude Code,
Microsoft Learn comes from the `microsoft-docs` plugin (`/plugin`). A Copilot machine keeps
its two read-only servers, Azure DevOps and Microsoft Learn: they are what that profile is.

The optional GitHub server uses
`https://api.githubcopilot.com/mcp/readonly`. Both clients read `GITHUB_PERSONAL_ACCESS_TOKEN`
from their process environment; the catalog stores only the variable name. `globals` disables
the managed Claude GitHub plugin to avoid duplicates while preserving machine-owned overrides.
The endpoint filters out write tools; choose a least-privilege read-only token for the intended
personal or work account too. Authentication is separate from `gh auth`; a repository `.env`
is not loaded automatically. A clean standards check verifies configuration, not a live login.

`github-workflow` is a global skill, alongside `code-review`. `github-issues`, `pr` and
`github-actions-hardening` come with the `github` pack. They use MCP reads where the server is
activated, and task-authorized `gh` otherwise.
See [machine authentication](../HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#github-mcp-authentication).

`.agents/mcp-servers.json` defines each MCP server once: what it runs (a pinned `npx`/`uvx`
package, a server this repository holds, or a URL), for which clients, which of its tools are denied, and why it's here. A
**global** server is installed by `globals`: on every machine of its clients, or, with
`"optIn": true`, only on a Claude Code or Codex machine that activated it. A **pack** server
comes with a pack (`"mcp": [...]` in `.agents/skill-packs.json`, optionally with extra `--flag`
values).

The catalog refuses what it can't vouch for:

- a command other than `npx` or `uvx`, and args that don't run the pinned package first
  (`npx -y package@version`, `uvx --from package==version <tool>`): no `--package`, `--with`
  or `--index` that would run something else. The one other command is `repo-template-mcp`,
  with a single argument: a folder in `servers/` holding a `pyproject.toml` and `uv.lock`;
- a pin less than one day old without a `pinException` giving the reason: `globals --check`
  reports it, `globals` and `update` don't install that server, and `--upstream` says when an
  exception can go;
- a flag that widens access (`--dangerously-*`, `--insecure-*`, a `--transport` other than
  stdio, a value after `--read-only`), and pack args other than the flags the server lists in
  `packArgs` (so a pack can add `--namespace`, never undo `--read-only`);
- a tenant, subscription or client ID (a GUID, `AZURE_SUBSCRIPTION_ID`, `--subscription`):
  each machine has its own, through `az login` or its environment;
- anything that looks like a secret: env names like `*_TOKEN`, `*_PAT` or `*AUTH*`, secret-like
  flags or values in args (pack args included), and credentials or a query in a URL. Servers
  are read-only and contain no secret values. The sole authentication exception is GitHub’s
  `bearerTokenEnv` reference to `GITHUB_PERSONAL_ACCESS_TOKEN` at its fixed global read-only URL.

## Where configuration is stored

| Where | Claude Code | Codex |
| --- | --- | --- |
| global | user scope (`~/.claude.json`), through `claude mcp add-json --scope user` | `~/.codex/config.toml` |
| pack | the repository's `.mcp.json` (committed; Claude Code asks before it starts one) | the repository's `.codex/config.toml` (ignored by Git; Codex reads it only in a project you trust) |
| pack, personal repository | local scope for that checkout (`~/.claude.json`), through `claude mcp add-json --scope local` | the repository's `.codex/config.toml`, as above |

- Each client gets its own rendering. Claude Code gets `${NAME:-default}` for each default, so
  a machine can override it by exporting `NAME`; Codex expands nothing, so it gets the value.
- A pinned `npx` server runs with `npm_config_before` set to its pin's date and an npm cache of
  its own, so the one-day cooldown covers its dependencies on a first install too.
- A denied tool is denied in both clients: as `mcp__*__<tool>` in the portable settings (the
  catalog check fails if one is missing) and as `disabled_tools` in Codex. A tool an optional
  server `allow`s is denied server by server instead (`mcp__<server>__<tool>`), since a glob
  would deny it there too, and the optional server's call is a portable `permissions.ask` rule.
- repo-template owns each entry by name and by a digest of what it wrote, recorded in
  `~/.repo-template/globals-state.json` for global servers (and, under
  `claude_mcp:local:<checkout>`, a personal repository's) and under `mcp_servers` in a
  repository's `.repo-template.json` for pack servers. An entry changed by hand is kept and
  reported once, one removed stays removed, and one no longer in the catalog (or that no pack
  uses) is removed only if it is unchanged. In a repository the kept and removed entries are
  recorded under `mcp_kept`; delete a name there to have repo-template manage it again (for a
  personal repository, delete `.git/repo-template.json` and adopt it again with `--personal`:
  a new adoption starts its record afresh). A config file that is gone
  (a new machine, a reset) starts fresh. `--check` reads the configs and runs nothing.
- In Codex's file, only a `[mcp_servers.<name>]` table is taken over; the same server written
  as an inline table or dotted keys is left as it is. A symlinked `~/.codex/config.toml` is
  written through. With `CLAUDE_CONFIG_DIR` set elsewhere, Claude Code's servers are skipped:
  it wouldn't read the deny rules in `~/.claude/settings.json`.
- An entry repo-template doesn't own that runs a server this client gets from it globally (the
  same URL or package) gets a note with the command that removes it.
- `.mcp.json` and `.codex/config.toml` can be taken over by listing them in `project_owned`. A
  `.codex` that is a link out of the repository is left alone, and while a listed pack isn't
  defined (renamed, or not pulled yet) neither file changes.

## Playwright and optional permissions

The `playwright` server replaces the `playwright` plugin, which the portable settings now turn
off: the plugin runs `@playwright/mcp@latest` with a persistent profile. The server and the
`playwright-cli` skill belong to the `playwright` pack, not the globals, so a repository chooses
Playwright: `repo-template update . --pack playwright`. The server runs with every optional
capability (`--caps=vision,pdf,devtools,network,storage,testing,config`); its
`browser_run_code_unsafe` tool, which runs code in the server's own process, stays denied.
`globals` removes the global copies an earlier release installed (Claude Code's user-scope
`playwright` entry, Codex's `[mcp_servers.playwright]` table and the `playwright-cli` skill
link), leaving any you changed by hand.

A pack can offer an optional, write-capable server (`"optIn": true, "access": "write"`) that
reaches a repository only on a machine granted it. The playwright pack's `playwright-unsafe` is
the same pinned server with `browser_run_code_unsafe` allowed, which runs code in the server's
own process, so it can do anything this machine's user can:

```bash
repo-template globals --allow-write-mcp playwright-unsafe    # this machine only
repo-template update /path/to/repo                           # each repository with the pack
repo-template globals --revoke-write-mcp playwright-unsafe   # then update each one again
```

`update` writes it to Claude Code's local scope for that checkout and to the ignored
`.codex/config.toml`, never to the committed `.mcp.json` or the manifest, so nobody else's
checkout changes; it records the entry in `~/.repo-template/globals-state.json` and removes it
once the grant or the pack is gone. Claude Code asks before every `browser_run_code_unsafe` call;
in Codex its own approval policy applies. It runs a browser of its own beside the `playwright`
server's, so browse in `playwright-unsafe` when run-code needs to see the page. `globals` never
installs it on its own, and stagehand repositories, which can't have the playwright pack, never
get it.

## Self-hosted servers and Stagehand

A server this repository holds lives in `servers/NAME`, a uv project with its own lockfile, and
runs as `repo-template-mcp NAME`: a command installed beside `repo-template` that runs
`uv run --locked` in that folder of the standards checkout `~/.agents` links to. A committed
`.mcp.json` names only the command and the server, never a path on one machine; the lockfile is
the pin, and its `exclude-newer` keeps the cooldown. `codex.env_vars` lists the variables Codex
passes through from the machine's environment (Claude Code passes its whole environment), so
the values stay on the machine.

The `stagehand` pack runs Stagehand self-hosted. Its `stagehand` server is
`servers/stagehand-mcp`: Stagehand's act, extract and observe, with navigation, snapshots and
screenshots, on a headless local Chrome with a fresh profile, or the Chrome at
`STAGEHAND_CDP_URL`, answered by the OpenAI-compatible model at `STAGEHAND_MODEL_BASE_URL`
(`STAGEHAND_MODEL`, and `STAGEHAND_MODEL_API_KEY` if it needs one), each set on the machine.
It has no Browserbase code path, and a Chrome it launches can't resolve browserbase.com.
Without a model, navigation, snapshots and screenshots still work, and the model tools say
what to set. `stagehand-docs` searches Stagehand's docs, with its feedback tool denied. Run
its tests with `uv run --project servers/stagehand-mcp pytest servers/stagehand-mcp`.

## Figma

The `figma` pack connects Figma's own remote server, `https://mcp.figma.com/mcp`, which each
person signs in to once per client: `/mcp` in Claude Code, `codex mcp login figma` in Codex.
Nothing is stored, and a personal access token can't sign it in; `FIGMA_TOKEN` is for
publishing Code Connect mappings. Its `figma` server reads: design context and code for a
linked frame, variables, screenshots, outlines, library search and Code Connect maps. Claude
Code denies its 15 write tools on that server, and Codex gets an allowlist of the 19 read tools
Figma documents. Those write tools (`use_figma`, which edits the canvas through the Plugin API,
and the tools that create files, turn web UI into layers, upload assets, generate images or
save Code Connect mappings) are offered by the optional `figma-write`, which works like
`playwright-unsafe`: `globals --allow-write-mcp figma-write`, then `update` in each repository
with the pack, and Claude Code asks before every write. Weave's run tools are denied everywhere.
If Figma's own plugin is installed by hand, Claude Code asks before each of its write tools
too. The pack's skills are `figma-workspace` (Moore's Sandbox, Dev and Prod folders, the library
release, and the one-time setup) and `figma-implement-design` (design to code with the read
tools, and Code Connect). A Dev or Full seat gets 200 calls a day on Professional; View and
Collab seats get 20 a month.

## MongoDB

The `mongodb` pack runs MongoDB's official server, `mongodb-mcp-server`, pinned and started
in its read-only mode, so only its read, connect and metadata tools exist in the session: list
databases, collections, indexes and schemas, `find`, `aggregate`, `count`, `explain`, and the
search-index listings the `mongodb-search-and-ai` skill asks for; create, update and delete
tools are never registered, and telemetry is off. The deployment comes from
`MDB_MCP_CONNECTION_STRING` on the machine (Codex passes it through `codex.env_vars`), or
from the `connect` tool in a session; the committed `.mcp.json` holds no connection string.
Use a database user with read-only roles too: the flag is the server's guardrail, the role is
the boundary.

## MCP development baseline

The `mcp` pack covers Python and TypeScript servers and clients. Use `mcp-developer` to select
an SDK and protocol path; `mcp-servers` for Python compatibility/integration; `fastmcp-server`
for upstream FastMCP authoring; `python-mcp-server-generator` for an official-SDK Python server;
and `mcp-typescript-sdk-upgrade-to-v2` only for a requested TypeScript migration.

The [development baseline](../.agents/mcp-development.json) records protocol 2026-07-28 and exact
reviewed package pins. [Locked executable fixtures](../examples/mcp/README.md) verify modern and
legacy clients, real transports, schemas, auth/ownership boundaries and cancellation. The
[evaluation](evaluations/mcp.md) records sources, security review and validation limits.
`globals --upstream` also checks these development pins under the one-day policy; it reports
new releases for review, without upgrading applications. Revise pins and fixture locks together.

Existing `mcp` pack users receive the added skills on update. Individual selections retain their
scope. Updating machine skills does not change application SDK dependencies or enable new
protocol entry points. Existing AGENTS/workflow seeds still need manual reconciliation.
Format only project-owned files: recursive formatters must not follow installed skill symlinks.

[Back to the documentation overview](../README.md)
