---
name: pi-sdk
description: "Build an agent harness on pi: the coding-agent SDK (createAgentSession), RpcClient or the JSONL RPC protocol from another language, and the lower layers pi-agent-core (Agent loop, tools, hooks) and pi-ai (models, streaming, faux provider for tests). Use when embedding pi in an app, driving it from a service, or writing a custom agent loop."
---

# Build a harness on pi

Pi is a stack of npm packages under `@earendil-works/`, released together at one version
(MIT, repository `earendil-works/pi`, Node.js 22.19 or newer). This skill was checked on
2027-01-01 against `v1.12.0` (`145f6b3`). Sibling skills: `pi-cli` (running and scripting the
CLI), `pi-extensions` (behavior inside pi), `pi-mcp`.

| Package | What it is |
| --- | --- |
| `pi-ai` | One model API across providers: a `Models` collection, streaming, tools, auth |
| `pi-agent-core` | `Agent`: the loop, tool execution, steering, events |
| `pi-coding-agent` | The product: sessions, compaction, resources, built-in tools, `createAgentSession`, `RpcClient`, the `pi` CLI |
| `pi-mcp`, `pi-codemode` | A standalone MCP client; sandboxed JavaScript that calls tools |
| `pi-durable`, `pi-tui` | A durable conversation and task runtime; the terminal UI library |

## 1. Look it up for the version you run

- Pin every pi package to the same version, then read that version:
  `node_modules/@earendil-works/pi-coding-agent/docs/` (`sdk.md`, `rpc.md`, `rpc-commands.md`,
  `json.md`, `session-format.md`) and the typechecked `examples/sdk/01-minimal.ts` to
  `14-codemode-mcp.ts` and `examples/rpc-client.ts`. `pi-agent-core` and `pi-ai` each ship a
  `README.md`. For exact signatures read the exported `.d.ts` files.
- Without an install: `https://pi.dev/docs/latest/sdk.md` (newest release only), or one tag:
  `gh api 'repos/earendil-works/pi/contents/packages/agent/README.md?ref=v1.12.0' -H 'Accept: application/vnd.github.raw'`.
- The API moves between minor releases: `finishTurn` replaced `shouldStopAfterTurn`, and
  `pi-ai`'s global functions became `Models` collections. When an example from the web fails to
  typecheck, the installed declarations are right.

## 2. Choose the layer

| You are building | Use |
| --- | --- |
| A Node.js or Bun app or service that wants pi's sessions, compaction, skills and tools | `createAgentSession` from `@earendil-works/pi-coding-agent` (section 3) |
| The same from Python, Go or an IDE, or behind a process boundary | `pi --mode rpc`; from TypeScript the exported `RpcClient` (section 4) |
| A one-shot job that needs progress events | `pi --mode json` (`pi-cli`) |
| Your own loop: your tools, your transcript storage, no coding tools | `Agent` from `@earendil-works/pi-agent-core` with `pi-ai` (section 5) |
| Model calls only, across providers | `@earendil-works/pi-ai` |
| New behavior inside the `pi` CLI | An extension (`pi-extensions`) |

Take the highest layer that fits. Each step down hands you something to rebuild: compaction,
retries, session storage, resource discovery, project trust.

## 3. SDK sessions

```typescript
import { createAgentSession, SessionManager } from "@earendil-works/pi-coding-agent";

const { session } = await createAgentSession({
  cwd: workspace, // project discovery, tool paths, session grouping
  sessionManager: SessionManager.inMemory(), // leave out to persist JSONL sessions
});
const unsubscribe = session.subscribe((event) => {
  if (event.type === "message_update" && event.assistantMessageEvent.type === "text_delta") {
    process.stdout.write(event.assistantMessageEvent.delta);
  }
});
try {
  await session.prompt("List the public functions in src/");
  console.log(session.getLastAssistantText());
} finally {
  unsubscribe();
  session.dispose();
}
```

- **Defaults come from the machine.** With no overrides a session reads the user's
  `~/.pi/agent` settings, credentials and packages and the project's resources. A service
  supplies each boundary itself: `modelRuntime` (`ModelRuntime.create({ authPath, modelsPath })`),
  `settingsManager` (`SettingsManager.inMemory({...})`), `sessionManager`, `resourceLoader`,
  `agentDir`, `tools` and `customTools`. `examples/sdk/12-full-control.ts` replaces all of them.
- **`prompt()` resolves when the run finishes**, retries included. A prompt sent while a run is
  streaming rejects unless it says how to queue: `session.steer()` enters after the current
  turn's tool calls, `session.followUp()` after the run.
- **Events:** build live text from `message_update` deltas and take the final message from
  `message_end`. `agent_end` closes one low-level run, and a retry, a compaction or a queued
  message can follow; `agent_settled` means pi will not continue by itself.
- **`SessionManager` owns the model context.** Restore history by creating the session on a
  manager that holds those entries. Assigning `session.agent.state.messages` changes neither
  what is stored nor what is sent next.
- **Lifetime:** `session.dispose()` aborts work and detaches listeners; call it in `finally`.
  `AgentSessionRuntime` (`newSession`, `switchSession`, `fork`, `importFromJsonl`) replaces the
  `AgentSession`, so subscribe again after each replacement.
- **MCP, `codemode` and `tool_search` are not loaded in SDK sessions.** Add
  `createMcpExtension()`, `createCodemodeExtension()` and `createToolSearchExtension()` to the
  `extensionFactories` of a `DefaultResourceLoader`, then `await session.bindExtensions({})` so
  `session_start` fires and the servers connect. Turn the tools on through the `defaultTools`
  setting (`["+codemode"]`); the `tools` option restricts the session to the names it lists,
  which hides MCP tools. `examples/sdk/14-codemode-mcp.ts` is the whole pattern.

## 4. RPC from another process

- Start `pi --mode rpc --no-session` with the usual options (`--model`, `--tools`, `--approve`,
  `--agent-dir`).
- **Framing is strict JSONL:** one object per line, split on LF only. Node's `readline` also
  splits on U+2028 and U+2029, which are legal inside JSON strings; read bytes and split them
  yourself. Python's binary `readline()` is correct.
- **Correlate by `id`.** Give every command a unique `id`; responses can arrive out of order.
- **A `prompt` response with `success: true` means accepted, not finished.**
  `data.disposition` is `started`, `queued` or `handled`. `handled` (an extension command
  consumed the prompt) starts no run, so nothing more arrives for it. Otherwise read events
  until `agent_settled`, with the listener installed before the prompt is sent. During a run a
  prompt needs `"streamingBehavior": "steer"` or `"followUp"`.
- **Failures after acceptance are events**, never a second response. Keep reading stdout: pi
  honors backpressure and stalls when the client stops. Treat stderr as logs.
- **Shut down by closing stdin**, then wait: pi finishes pending work before it exits.
- Extension dialogs arrive as `extension_ui_request` records the client answers with
  `extension_ui_response` (`docs/rpc-extension-ui.md`).

## 5. Your own loop on pi-agent-core

```typescript
import { Agent, type AgentTool } from "@earendil-works/pi-agent-core";
import { createModels } from "@earendil-works/pi-ai";
import { anthropicProvider } from "@earendil-works/pi-ai/providers/anthropic";

const models = createModels();
models.setProvider(anthropicProvider());
const agent = new Agent({
  initialState: { systemPrompt, model: models.getModel("anthropic", modelId)!, tools },
  streamFn: models.streamSimple.bind(models),
  beforeToolCall: async ({ toolCall, args }) =>
    allowed(toolCall.name, args) ? undefined : { block: true, reason: "not approved" },
});
await agent.prompt("Hello");
```

- **`streamFn` is required.** `builtinModels()` from `@earendil-works/pi-ai/providers/all`
  registers every provider; one provider factory keeps the bundle small.
- **Tools are `AgentTool`s.** `parameters` is JSON Schema, and the builders in
  `@earendil-works/pi-schema` also type `params`. Throw when a tool fails; the loop reports the
  error to the model. Returning the error text as content reports success.
- **Tool calls in one assistant message run in parallel.** Set `executionMode: "sequential"` on
  a tool, or `toolExecution: "sequential"` on the agent, when calls must not interleave.
- **Hooks:** `beforeToolCall` can block (an approval gate), `afterToolCall` can rewrite a
  result, `transformContext` prunes or injects, `prepareRequest` loads canonical history, and
  custom message roles need `convertToLlm`.
- **`finishTurn`** returns `{ action: "continue" }` or `{ action: "end" }` and runs again after
  every request, so an unconditional `continue` never ends. Return early for the stop reasons
  `error` and `aborted`.
- **The transcript owns the system prompt.** `agent.state.systemPrompt` is read-only; change the
  prompt by appending a `system` message with `content` or `sections`.
- **Identity:** provider attribution headers name pi unless you pass
  `identity: { attribution: { name, url } }`, or `null` for none.
- `agentLoop()` without the `Agent` class does not wait for your event handlers. Use `Agent`
  when handling a message must finish before its tools start.
- MCP and codemode at this layer are `@earendil-works/pi-mcp` and `@earendil-works/pi-codemode`.
  The repository's `packages/agent/examples/mcp-codemode` wraps both as tools; the npm package
  ships only `dist` and the README.

## 6. Test without a provider

`fauxProvider()` from `@earendil-works/pi-ai` scripts model responses (`fauxAssistantMessage`,
`fauxText`, `fauxToolCall`), so a unit test drives the real loop, tools and hooks with no
network and no key.

A harness change is done when a faux-provider test covers the tool path it touched, one run
against the real model settles (`agent_settled`, or `prompt()` resolving), and the process
exits after `dispose()` or closing stdin.

## 7. What the harness must supply

- **Isolation.** No layer of pi sandboxes anything or asks for approval: tools run with the
  rights of the host process. Put the gate in `beforeToolCall` or a `tool_call` extension, and
  the boundary in a container or VM (`docs/containerization.md`).
- **Its own credentials and identity.** Pi's Google sign-in client is approved for pi alone;
  an app built on these packages registers its own OAuth clients (`pi-ai` README, "OAuth
  Providers").
- **Its own configuration directory** when it ships as a product: a fork sets `piConfig`
  (`name`, `configDir`) in `package.json`, and extensions build paths from `CONFIG_DIR_NAME`.
