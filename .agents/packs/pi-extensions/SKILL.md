---
name: pi-extensions
description: "Write pi extensions and packages: TypeScript modules that register tools, commands, providers and event handlers (tool_call permission gates, context transforms), plus pi skills, prompt templates and the packages that share them through npm or git. Use when adding a tool, gate, command or hook to pi, or packaging pi resources."
---

# Pi extensions and packages

An extension is a TypeScript module loaded into the pi process
(`@earendil-works/pi-coding-agent`). It runs with the process's full permissions and can read
prompts, tool calls, files, credentials and session history. This skill was checked on
2027-01-01 against `v1.12.0` (`145f6b3`). Sibling skills: `pi-cli`, `pi-sdk` (embedding pi),
`pi-mcp`.

## 1. Look it up for the version you run

- In the installed package (`$(npm root -g)/@earendil-works/pi-coding-agent/`, or the project's
  `node_modules`): `docs/extensions.md`, `docs/skills.md`, `docs/prompt-templates.md`,
  `docs/packages.md`, `docs/tui.md`. `extensions.md` is about 3,400 lines: grep for the heading
  you need (`### tool_call`, `## Custom Tools`, `### Tool Exposure`) and read that section.
- `examples/extensions/` has a working file for most APIs, indexed by the table that ends
  `extensions.md`: `hello.ts`, `permission-gate.ts`, `protected-paths.ts`, `todo.ts`,
  `truncated-tool.ts`, `structured-output.ts`.
- Without an install: `https://pi.dev/docs/latest/extensions.md` (newest release only), or one
  tag through `gh api 'repos/earendil-works/pi/contents/packages/coding-agent/docs/extensions.md?ref=v1.12.0' -H 'Accept: application/vnd.github.raw'`.

## 2. Choose the smallest mechanism

| Need | Mechanism | Project, then user location |
| --- | --- | --- |
| Reusable prompt text behind a slash command | Prompt template (Markdown) | `.pi/prompts/`, `~/.pi/agent/prompts/` |
| Instructions and scripts the model loads when a task matches | Skill: a folder with `SKILL.md` (Agent Skills specification); force one with `/skill:name` | `.pi/skills/` or `.agents/skills/`, `~/.pi/agent/skills/` or `~/.agents/skills/` |
| A tool the model calls, a gate, a command, a provider, custom UI | Extension | `.pi/extensions/`, `~/.pi/agent/extensions/` |
| Several of these, shared between machines or people | Pi package | npm or git, through `pi install` |

Project locations load only in a trusted project (`pi-cli`, section 6).

## 3. Write an extension

```typescript
import { type ExtensionAPI, isToolCallEventType } from "@earendil-works/pi-coding-agent";
import { Type } from "typebox";

export default function (pi: ExtensionAPI) {
  pi.registerTool({
    name: "greet",
    label: "Greet",
    description: "Greet someone by name",
    parameters: Type.Object({ name: Type.String({ description: "Name to greet" }) }),
    async execute(_toolCallId, params, _signal, _onUpdate, _ctx) {
      return { content: [{ type: "text", text: `Hello, ${params.name}` }], details: {} };
    },
  });

  pi.on("tool_call", async (event, ctx) => {
    if (isToolCallEventType("bash", event) && event.input.command.includes("rm -rf")) {
      const ok = ctx.hasUI && (await ctx.ui.confirm("Dangerous", "Allow rm -rf?"));
      if (!ok) return { block: true, reason: "rm -rf was not approved" };
    }
  });
}
```

- **Shape:** a default-exported factory `(pi: ExtensionAPI) => void | Promise<void>`. TypeScript
  loads directly, with no build step. Pi awaits an async factory before startup continues.
- **Imports:** `@earendil-works/pi-coding-agent`, `pi-agent-core`, `pi-ai`, `pi-tui` and
  `typebox` resolve to pi's own copies. Other npm packages need a `package.json` and
  `npm install` beside the extension.
- **No background work in the factory.** It can run in an invocation that never starts a
  session. Start processes, sockets, watchers and timers in `session_start` or on first use,
  and close them in an idempotent `session_shutdown` handler.
- **Try it** with `pi -e ./my-extension.ts`. In an auto-discovered folder, `/reload` picks up
  edits.
- Discovery goes one level deep: `*.ts`, `*/index.ts`, or a folder whose `package.json` lists
  entry points under `pi.extensions`.

## 4. Tools

- **Schema:** arguments are validated as JSON Schema after loose values are coerced. TypeBox
  features outside JSON Schema do not apply: `Type.Refine()` is never run, so check such
  constraints in `execute()`.
- **What the model reads:** `description` always. `promptSnippet` adds the tool to the system
  prompt's tool list (left out, the tool is missing from that list). `promptGuidelines` bullets
  are appended flat to the rules, so each one names its tool: `Use my_tool when ...`.
- **Results:** return `{ content, details }` and throw to report failure. Pass `signal` to
  anything that can be aborted. Keep state in `details` so it follows the session branch
  (`todo.ts`).
- **Truncate output.** Use the exported `truncateHead` or `truncateTail` with
  `DEFAULT_MAX_BYTES` (50 KB) and `DEFAULT_MAX_LINES` (2000), as `truncated-tool.ts` does.
- **Concurrency:** tool calls in one assistant message run in parallel. A tool that changes
  files wraps its whole read-modify-write in `withFileMutationQueue(absolutePath, ...)`, which
  queues it with the built-in `edit` and `write`. A tool that must run alone sets
  `executionMode: "sequential"`.
- **Exposure:** `direct` (default) is declared to the model; `codemode` and `deferred` are
  reached from `codemode` scripts or `tool_search`; `model-only` and `hidden` complete the set.
  A tool cannot be unregistered: register it again as `hidden`.
- A tool named like a built-in replaces it (`read`, `bash`, ...).

## 5. Events and gates

- **Per tool call:** `tool_execution_start`, `tool_call` (mutate `event.input`, or return
  `{ block: true, reason }`), execution, `tool_result` (patch the result), `tool_execution_end`.
  A call that is unknown, invalid or blocked skips the middle: observe every call at
  `tool_execution_end`.
- **Gates fail closed.** A `tool_call` handler that throws blocks the call. Without a UI
  `ctx.ui.confirm()` returns `false`, so a confirm-based gate blocks every gated call in print
  and JSON modes: decide by policy there.
- **One pipeline for every route.** MCP tools and calls made from `codemode` scripts pass the
  same `tool_call` and `tool_result` handlers; nested calls carry `parentToolCallId`.
- **Hints:** `pi.getAllTools()` reports each tool's `annotations` (`readOnlyHint`,
  `destructiveHint`, `openWorldHint`). A missing hint means the tool may be destructive.
- Mutated `event.input` is not validated again.
- Handlers run in extension load order. Handlers for `context`, `input`, `tool_result` and
  `before_provider_request` chain: return the fields you received and did not mean to change.
- `agent_end` closes one low-level run; `agent_settled` is the idle signal.

## 6. Modes

- Guard dialogs and notifications with `ctx.hasUI` (true in the TUI and in RPC mode, where the
  client shows them) and terminal-only features such as `ctx.ui.custom()` with
  `ctx.mode === "tui"`.
- Build project paths from the exported `CONFIG_DIR_NAME`, since a rebranded pi uses another
  folder than `.pi`.

## 7. Package and share

- **Layout:** `extensions/`, `skills/`, `prompts/` and `themes/` beside `package.json`, or
  explicit paths under its `pi` key. The `pi-package` keyword lists an npm package in the
  gallery at `https://pi.dev/packages`.
- **Dependencies:** the five host-provided packages (`pi-ai`, `pi-agent-core`,
  `pi-coding-agent`, `pi-tui`, `typebox`) go in `peerDependencies` with `"*"`. In
  `dependencies` they install a second copy, which breaks shared classes and registries.
  Everything else the extension imports at run time goes in `dependencies`;
  `devDependencies` are not installed.
- **Install:** `pi install npm:@scope/name@1.2.3` or `pi install git:github.com/owner/repo@v1`
  (a version, tag or commit pins it); `-l` records it in the project's `.pi/settings.json`;
  `pi -e npm:@scope/name` tries one for a single run. `pi config` turns individual resources
  on and off.
- **Review before installing.** A package executes at load with the user's permissions, and
  its skills can tell the model to run programs. Read a third-party package's source, pin it,
  and read a repository's `.pi/settings.json` `packages` before trusting the project.

An extension is done when `pi -e ./my-extension.ts -p "..."` shows the model calling the tool,
the gate blocks in print mode, and `/reload` in an interactive session reports no extension
error.
