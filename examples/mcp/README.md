# Executable MCP development baseline

Protocol: **2026-07-28**, with explicit **2025-11-25** compatibility tests. Reviewed package pins
and publication dates live in [the development manifest](../../.agents/mcp-development.json).
The Python and TypeScript lockfiles also record transitive dependencies; they do not change any
application's dependencies. Inspector 2.21 needs Node ^22.23.4, ^24.22.1 or >=26.12.1. Python CI
uses 3.12. Review newer pins with `repo-template globals --upstream`, update these fixtures and
locks, and rerun their checks before changing the baseline. No automatic application migration.

## Run

Run each block from its stated project directory, not the repository root:

```bash
cd examples/mcp/python
uv sync --locked --dev --python 3.12
uv run pytest
```

```bash
cd examples/mcp/typescript
npm ci --ignore-scripts
npm run build
npm test
./node_modules/.bin/inspector --help
```

Use the locked Inspector for interactive inspection when needed; its startup/help check does
not replace the transport tests. Local HTTP tests need loopback sockets and may require running
outside an agent's network-isolating sandbox. They use no external services or credentials.
Format explicit project-owned files only; never recursively format through `.agents` or `.claude`
skill links. The suite's synthetic identities and tokens are fixtures, not deployment defaults.

## What is executable

- [Python server](python/src/mcp_example/server.py): bounded pagination, ownership, masked errors,
  cancellable work and a FastAPI mount with lifespan and Host/Origin protection.
- [Official SDK server](python/src/mcp_example/sdk_server.py): a minimal src-layout v2 server.
- [Python tests](python/tests/test_servers.py): modern/legacy memory, stdio and real HTTP clients;
  JWT signature/issuer/audience/expiry/scope failures; ownership; cleanup; deterministic agent
  workflow with results checked against independent fixture state.
- [TypeScript server](typescript/server.ts): factory-based modern and legacy serving, schema
  validation, node HTTP adapter, scoped bearer middleware and cancellation propagation.
- [TypeScript tests](typescript/test.ts): real transports and authentication boundaries, typed
  results, cancellation, and a pinned codemod run on a temporary v1 project. The migrated legacy
  entry point is compiled and called; its modern adaptation is then compiled and exercised
  with modern and legacy clients.

## Limits and production checks

The deterministic agent policy exercises pagination and tool composition; it is not an LLM
quality benchmark. Before shipping, evaluate representative tasks in the actual target host,
checking outcomes against independent API/database evidence and inspecting discovery/recovery
traces. Protocol compatibility does not guarantee every host supports every capability.

HTTP auth fixtures verify resource-server behavior, not a full third-party OAuth flow. Test
protected-resource metadata, issuer discovery, PKCE, consent, refresh and revocation with the
chosen provider. Never pass client bearer tokens through to unrelated downstream services.
Use production key management, durable state, request/concurrency limits and rate controls.
Extensions such as tasks, skills and apps stay opt-in and require host-specific validation.

Sources: [MCP specification](https://modelcontextprotocol.io/specification/2026-07-28),
[authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization),
[Python SDK migration](https://py.sdk.modelcontextprotocol.io/migration/),
[TypeScript 2.4.0](https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/v2.4.0).

## Optional LangChain environments

The [native LangChain example](langchain/README.md) locks beta `langchain.mcp.MCPAdapter` and an
injectable LangGraph with approval-controlled synthetic writes. The same graph runs locally,
through FastAPI/Container Apps, and through Foundry Responses or Invocations adapters. Tests use
local tools and deterministic models; deployment configuration is provided without deploying.
`legacy-langchain/` separately locks `langchain-mcp-adapters` and MCP v1 for legacy consumers.

## Local model and browser verification

Start with a fresh Chrome profile and a self-hosted model that supports structured output.
From `servers/stagehand-mcp` run the browser suite with a loopback stub. Then opt in once for
each model server. Change the example ports and use the served model ID from `/v1/models`.

```bash
uv sync --locked --dev --python 3.12
uv run --locked pytest -rs
export STAGEHAND_MODEL_BASE_URL=http://127.0.0.1:8080/v1
export STAGEHAND_MODEL=your-llama-cpp-id
MCP_LIVE_MODEL=1 uv run --locked pytest -k local_model_extracts
export STAGEHAND_MODEL_BASE_URL=http://127.0.0.1:8000/v1
export STAGEHAND_MODEL=your-vllm-id
MCP_LIVE_MODEL=1 uv run --locked pytest -k local_model_extracts
```

The live extraction must return the numeric price 4.5. Provide `STAGEHAND_MODEL_API_KEY`
only through the environment if required. Use an authorized LAN address or a local tunnel
for a second machine. Leave `MCP_LIVE_MODEL` unset in CI. Confirm the local replay test
makes zero inference calls and blocked or unapproved tools never run.

From `examples/mcp/langchain`, use the same base and model with an authorized MCP server.
The local route sends Chat Completions requests with a dedicated `AGENT_MODEL_API_KEY`
or a local placeholder. Leave `AGENT_MODEL_BASE_URL` unset for provider-qualified models.

```bash
export AGENT_MODEL_BASE_URL="$STAGEHAND_MODEL_BASE_URL"
export AGENT_MODEL="$STAGEHAND_MODEL"
export MCP_SERVER_URL=http://127.0.0.1:8089/mcp
export LANGSMITH_TRACING=false OTEL_SDK_DISABLED=true
uv run --locked python -m agent_example --host local --message 'Inspect example records'
```

Use a disposable checkpoint database for smoke tests. Back up persistent SQLite state before
upgrading and test a stop, reopen and resume with the same thread ID before switching traffic.
