---
name: pi-cli
description: "Pi coding agent CLI (`pi`, npm @earendil-works/pi-coding-agent): install and pin, provider login, local OpenAI-compatible models in models.json, print, JSON and RPC modes in scripts and CI, tool selection, project trust and sandboxing. Use when installing, configuring, running or scripting pi."
---

# Pi from the command line

Pi (`pi`, npm `@earendil-works/pi-coding-agent`, MIT, repository `earendil-works/pi`, formerly
`badlogic/pi-mono` and `@mariozechner/*`) is a minimal agent harness: four default tools,
no permission prompts, no sub-agents or plan mode. Everything else is an extension, a skill or a
package. It releases several times a month (1.9.0 to 1.12.0 between 2026-12-09 and 2026-12-25),
so this skill was checked on 2027-01-01 against `v1.12.0` (`145f6b3`); section 1 says how to
re-check. Sibling skills: `pi-sdk` (embedding pi, custom loops), `pi-extensions`, `pi-mcp`.

## 1. Look it up for the version you run

- `pi --version`. `pi --help` and `pi <command> --help` are authoritative for that version and
  include the flags loaded extensions register.
- The documentation ships in the package: `docs/*.md` and `examples/` under
  `$(npm root -g)/@earendil-works/pi-coding-agent/`, or the project's `node_modules`. Start at
  `docs/index.md`; `docs/cli.md` lists every option.
- Without an install: `https://pi.dev/docs/latest/<page>.md` (newest release only), or one tag:
  `gh api 'repos/earendil-works/pi/contents/packages/coding-agent/docs/cli.md?ref=v1.12.0' -H 'Accept: application/vnd.github.raw'`.
- Newest release: `npm view @earendil-works/pi-coding-agent version`. A page or skill that
  imports `@mariozechner/pi-coding-agent`, or says pi has no MCP support (built in since 0.99),
  is out of date.

## 2. Install

- Node.js 22.19 or newer, then
  `npm install -g --ignore-scripts @earendil-works/pi-coding-agent@1.12.0`.
- npm does not pin pi's transitive dependencies. The installer at `https://pi.dev/install.sh`
  does, from a lock generated from the repository's lockfile: download it to a file, read it,
  then run it.
- Update with `pi update` (pi), `pi update --extensions` (packages) and `pi update --models`
  (model catalog). In CI pin the version and pass `--offline` (or `PI_OFFLINE=1`), which stops
  the version check and the catalog refresh.

## 3. Connect a model

- **Hosted provider:** `/login` in a session, or `pi auth login <provider>` (`--api-key` stores
  a key, `--no-browser` works over SSH). In CI export the provider's variable, such as
  `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` or `OPENROUTER_API_KEY`;
  `docs/providers.md` has the table.
- **Preflight:** `pi auth check --provider anthropic --json` prints `ready`, `not_ready` or
  `invalid` and exits 0, 1 or 2.
- **Your own endpoint** (vLLM, llama.cpp, Ollama, LM Studio, a proxy): `~/.pi/agent/models.json`.

  ```json
  {
    "$schema": "https://pi.dev/schemas/models.schema.json",
    "providers": {
      "local": {
        "baseUrl": "http://localhost:8000/v1",
        "api": "openai-completions",
        "apiKey": "$LOCAL_LLM_KEY",
        "models": [{ "id": "served-model-name", "contextWindow": 65536, "maxTokens": 8192 }]
      }
    }
  }
  ```

  Then `pi --model local/served-model-name`. `apiKey` is a literal, `$NAME` from the
  environment, or a leading `!command` that runs at request time; an endpoint without
  authentication still needs a dummy value. Left out, `contextWindow` is 128000 and `maxTokens`
  16384: set both to what the server serves, because auto-compaction starts at
  `contextWindow - reserveTokens`. Add `"reasoning": true` for a thinking model.
  `docs/models-configuration.md` lists every field (`compat`, `samplingParams`,
  `thinkingLevelMap`).
- `pi --list-models [search]` shows what this install can reach. `--model` takes an exact id, a
  fuzzy match or `provider/id`, with an optional thinking suffix such as `:high`
  (`off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`).

The connection is done when `pi auth check` exits 0 (hosted) and
`pi -p --no-session --model <id> "Reply with OK"` prints a reply.

## 4. Pick the interface

| Need | Use | How you know the run ended well |
| --- | --- | --- |
| A person at a terminal | `pi` | |
| Final text for a script | `pi -p "..."`; also chosen whenever stdin or stdout is not a terminal | Exit status: nonzero on an error, an abort, or output cut at the token limit |
| Structured progress from one run | `pi --mode json "..."` | The `agent_settled` event. Exit status stays 0 when the model call fails: read the events |
| A long-lived process another program controls | `pi --mode rpc` | `pi-sdk` |
| In-process TypeScript | the SDK | `pi-sdk` |

- Piped stdin is prepended to the first prompt. `@path` attaches a file or an image (rejected in
  RPC mode).
- JSON and RPC modes reserve stdout for JSONL; diagnostics go to stderr. `agent_end` can be
  followed by a retry, a compaction or queued work: wait for `agent_settled`.
- For an unattended run add `--no-session` (nothing persisted) and `--agent-dir <dir>` (or
  `PI_CODING_AGENT_DIR`), which gives the job its own settings, credentials, models and packages
  in place of the user's `~/.pi/agent`.

## 5. Select tools

- On by default: `read`, `bash`, `edit`, `write`. Also built in: `grep`, `find`, `ls`, and the
  extensions `codemode` and `tool_search`, both off until named or needed by an MCP server.
- `--tools read,grep,find,ls` replaces the selection: a read-only run. `--tools +codemode,-write`
  adjusts the defaults. The two forms cannot be mixed. `--exclude-tools` takes `*` patterns and
  applies last.
- `--tools` keeps MCP tools reachable unless one entry starts with `mcp__`. Drop them with
  `--no-mcp` or `--exclude-tools 'mcp__*'` (`pi-mcp`).
- Persist a selection as `"defaultTools"` in `~/.pi/agent/settings.json` or the project's
  `.pi/settings.json`.

## 6. Project resources and trust

- `AGENTS.md` and `CLAUDE.md` load whatever the trust decision. `.pi/settings.json`,
  `.pi/mcp.json`, `.pi/extensions`, `.pi/skills`, `.pi/prompts`, `.pi/themes` and
  `.agents/skills` (this folder and its ancestors, up to the repository root) load only in a
  trusted project. User-level resources live in `~/.pi/agent/` and `~/.agents/skills/`.
- Print, JSON and RPC modes cannot ask. Without a saved decision (`/trust`, kept in
  `~/.pi/agent/trust.json`) or `"defaultProjectTrust": "always"`, they skip those resources:
  a project skill or MCP server that is missing from a scripted run usually means this. Pass
  `--approve` (`-a`) for a repository you trust, `--no-approve` (`-na`) to skip on purpose.
- Trust decides what loads. It restricts nothing a tool call can reach.

## 7. Run it safely

- Pi asks for no approval. The model's commands run with the rights of the account that started
  pi, and so do extensions, packages and MCP servers. For unattended work or a repository you
  do not trust, run the whole process in a container or VM holding only the files and the one
  credential the task needs. `docs/containerization.md` covers plain Docker, the Gondolin
  micro-VM extension and OpenShell.
- A permission gate is an extension that blocks `tool_call` events (`pi-extensions`). It catches
  mistakes; the container is the boundary.
- Sessions are JSONL files holding prompts, tool output and any secret that passed through them.
  Read one before `/share` or `--export`. `pi auth print-api-key` and `print-bearer-token` write
  secrets to stdout.
