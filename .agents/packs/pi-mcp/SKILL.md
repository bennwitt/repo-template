---
name: pi-mcp
description: "MCP servers in pi: `pi mcp add`, `list` and `login`, ~/.pi/agent/mcp.json and .pi/mcp.json, tool exposure (codemode by default; deferred, direct, hidden), OAuth, carrying Claude Code or Codex entries over, MCP in SDK sessions and extensions, and the @earendil-works/pi-mcp client. Use when connecting, restricting or debugging MCP servers in pi."
---

# MCP servers in pi

Pi has had a built-in MCP client since 0.99 (stdio and streamable HTTP, OAuth, resources).
Pages that say pi has no MCP support, or that it needs `pi-mcp-adapter`, are older. This skill
was checked on 2027-01-01 against `v1.12.0` (`145f6b3`). Sibling skills: `pi-cli`, `pi-sdk`,
`pi-extensions`.

## 1. Look it up for the version you run

- In the installed package (`$(npm root -g)/@earendil-works/pi-coding-agent/docs/`, or the
  project's `node_modules`): `mcp.md`, the "MCP commands" section of `cli.md`, and
  `codemode.md`. `pi mcp --help` is authoritative for the installed version.
- Without an install: `https://pi.dev/docs/latest/mcp.md` (newest release only), or one tag
  through `gh api 'repos/earendil-works/pi/contents/packages/coding-agent/docs/mcp.md?ref=v1.12.0' -H 'Accept: application/vnd.github.raw'`.

## 2. Add a server

```bash
pi mcp add docs --url https://example.com/mcp --bearer-token-env-var DOCS_TOKEN
pi mcp add -l tools --env API_KEY='${TOOLS_KEY}' -- uvx tools-mcp==1.4.2
pi mcp list
```

- **Files:** `~/.pi/agent/mcp.json` by default; `-l` writes the project's `.pi/mcp.json`, which
  pi reads only in a trusted project. A scripted run (print, JSON, RPC) needs `--approve` or a
  saved trust decision to see project servers.
- **`add` does not connect.** `pi mcp list` connects to every enabled server, prints its tools
  and errors, and exits 1 for an invalid entry or a server that did not connect. A server is
  added when `pi mcp list` exits 0 and shows its tools.
- **Transports:** stdio (`command` is one executable and `args` its arguments, never a shell
  string) and streamable HTTP (`url`). SSE is rejected; such a server usually also answers at
  `/mcp`.
- **Pin what it launches** (`npx -y pkg@1.2.3`, `uvx pkg==1.2.3`): the server starts with the
  rights of the pi process on every session.
- **Secrets:** `env` and `headers` values take `${NAME}` from the environment, or a value that
  is wholly a `!command`. Keep servers with credentials in the user-level file. An `auth`
  entry, which sends a pi provider's credential, is accepted only there.
- **Typos are silent.** Pi keeps unknown fields, so add
  `"$schema": "https://pi.dev/schemas/mcp.schema.json"` and let the editor flag them.

## 3. Carry entries over from another client

Pi reads neither Claude Code's `.mcp.json` nor Codex's `config.toml`. Convert, then run
`pi mcp list`.

| From | Conversion into `mcpServers` in `mcp.json` |
| --- | --- |
| Claude Code, Claude Desktop, Cursor | Copy the `mcpServers` entry unchanged |
| Codex | `[mcp_servers.<name>]` TOML fields (`command`, `args`, `env`, `url`) to JSON |
| VS Code | Move the entry out of `servers`; replace `${input:...}` with `${NAME}` |
| OpenCode | `"type": "local"` becomes stdio (split its `command` array, `environment` to `env`, `{env:NAME}` to `${NAME}`); `"type": "remote"` becomes a `url` entry |

A tool the other client denied becomes a `toolExposure` entry with the value `hidden` here.

## 4. Exposure: how the model reaches the tools

| `exposure` | What the model gets | Use for |
| --- | --- | --- |
| `codemode` (default) | Nothing declared. The model writes a `codemode` script that calls `tools.mcp__<server>__<tool>(args)` | Most servers; scripts combine and filter calls |
| `deferred` | Nothing declared until `tool_search` loads a match | Large servers whose tools should then be called directly |
| `direct` | Each tool declared like a built-in | Small sets used often |
| `hidden` | Registered, unreachable | Tools that must stay off |

- **"The model does not see my MCP tools" is the default working.** Pi turns `codemode` on when
  such a server connects, and the model reaches the tools from scripts. To have tools declared,
  set `"exposure": "direct"`, or per tool
  `"toolExposure": { "search_code": "direct", "get_*": "codemode", "delete_*": "hidden" }`
  (exact names win over `*` patterns).
- **Names:** tools are `mcp__<server>__<tool>`. Server names that differ only in `-` and `_`
  are one server.
- **`description`** on a server, one sentence: it lists the server in the system prompt and
  ranks its tools in search.
- **CLI selection:** `--tools` leaves MCP tools reachable unless an entry starts with `mcp__`
  (`pi --tools read,codemode,'mcp__radius__*'`); `--no-mcp` turns MCP off for one run.
- **Large results:** text over 20 KB reaches the model with its middle cut and the full text
  in a temporary file. A `codemode` script receives the whole result and can reduce it first.

## 5. OAuth

- An HTTP server with neither an `Authorization` header nor `auth` signs in with
  `pi mcp login <server>` (or `/mcp`). Tokens live in `~/.pi/agent/mcp-auth.json`. Over SSH,
  paste the redirected URL into the sign-in screen.
- The authorization page reports an invalid client: `"oauth": { "clientRegistration": "dcr" }`.
- The server accepts only known clients: `"oauth": { "clientName": "..." }`, then sign out and
  in again.
- A pre-registered client: `clientId`, optional `clientSecret` (`${NAME}`), and `callbackPort`
  matching the registered redirect URI.

## 6. Permissions

- Pi asks nothing before an MCP tool call. Every call, including those made from `codemode`
  scripts, passes the extensions' `tool_call` handlers: gate there on the annotations the
  server declares (`pi-extensions`, section 5).
- Hide what must never run with `toolExposure`; isolate the process for anything untrusted.
- Unsupported: elicitation and sampling requests fail the tool call, and MCP Apps resources
  (`ui://`) are left out.

## 7. SDK sessions and extensions

- **SDK:** sessions load no MCP. Add `createMcpExtension()`, plus `createCodemodeExtension()`
  for `codemode` servers and `createToolSearchExtension()` for `deferred` ones, then
  `await session.bindExtensions({})` (`pi-sdk`, section 3).
- **Extension:** `pi.registerMcpServer(name, config)` adds a server for the session, with the
  shape of an `mcpServers` entry. It is not saved, and a file-configured server of the same
  name wins.
- **Replacement:** an installed extension that registers `/mcp`, such as `pi-mcp-adapter`,
  replaces the built-in support; pi then ignores `mcp.json` in sessions.
- `pi mcp` shell commands load no extensions and see file-configured servers only.

## 8. The client library

`@earendil-works/pi-mcp` is the same client as a standalone package, with no dependency on the
official SDK or other pi packages: `McpClient`, `StdioTransport`, `StreamableHttpTransport`,
`PipeTransport` (a server started elsewhere), and an in-memory transport under `/testing`.
`toLlmContent(result)` turns a tool result into text and image content for a model. Use it to
give a `pi-agent-core` harness MCP tools (`pi-sdk`, section 5).

## 9. Debug a connection

- `pi mcp list` first. `/mcp` shows the full error and the tail of a stdio server's stderr;
  server log notifications go to `~/.pi/agent/mcp.log`.
- After editing `mcp.json` outside the session, `/reload`.
- `timeout` is per request, in seconds (default 60). The first prompt waits up to 10 seconds,
  and only for servers with `direct` tools.
- **Protocol:** pi opens with `initialize` and falls back to the stateless `2026-07-28`
  revision when the server rejects it. Set `"protocol": "2026-07-28"` to speak only that.
