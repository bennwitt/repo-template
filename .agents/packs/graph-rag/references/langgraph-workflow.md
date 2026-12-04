# Retrieval as a LangGraph workflow

Checked against LangGraph 1.2 (the API below exists from 0.6; per-node timeouts and error handlers from 1.2). Verify against the installed version: `python -c "import inspect, langgraph.graph as g; print(inspect.signature(g.StateGraph.add_node))"`.

## Workflow, not agent

Retrieval that must be reproducible is a fixed sequence of deterministic nodes: seeds, expansion, rank, and synthesis if this service generates. No model chooses the next step. LangChain's own guidance puts this "2-step RAG" at high control and bounded latency, and agentic RAG at low control. Add a model-graded loop (grade the evidence, rewrite the question, retry) only behind a conditional edge with a round counter.

```python
from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import RetryPolicy

class QueryInput(TypedDict, total=False):
    query: str
    origins: list[str] | None

class QueryOutput(QueryInput, total=False):
    sources: list[dict]
    status: str
    release: str

class QueryState(QueryOutput, total=False):
    seeds: list[dict]          # working state, kept out of the result

TRANSIENT = RetryPolicy(max_attempts=2, initial_interval=0.5, jitter=False)

def build(store):
    def retrieve(state): ...
    def expand(state): ...
    graph = StateGraph(QueryState, input_schema=QueryInput, output_schema=QueryOutput)
    graph.add_node("seeds", retrieve, retry_policy=TRANSIENT)
    graph.add_node("expansion", expand, retry_policy=TRANSIENT)
    graph.add_edge(START, "seeds")
    graph.add_edge("seeds", "expansion")
    graph.add_edge("expansion", END)
    return graph.compile()
```

## What each piece buys

- **`input_schema` / `output_schema`.** The caller sees the question and the evidence; working keys stay inside. Keep the question and its scope in the output, so a stored result says what was asked.
- **TypedDict state holding raw data.** Store passages and scores, never formatted prompt text. The docs prefer TypedDict; Pydantic state validates only the first node's input and costs time.
- **`retry_policy`.** The default predicate retries connection errors and HTTP 5xx and never a `ValueError`, `TypeError` or `RuntimeError`, so a rejected query or a missing release still fails once. A retried node re-runs from its top: keep nodes idempotent.
- **`context_schema`** for run-scoped dependencies a node should read but not write (a tenant, a strategy name): `StateGraph(State, context_schema=Ctx)`, a node signature of `(state, runtime: Runtime[Ctx])`, and `context=` at invoke. It replaces `config["configurable"]` for everything except `thread_id`.
- **`timeout=` on a node works only for async nodes.** A sync node with a timeout is rejected at compile time, because sync Python cannot be cancelled in-process. For sync nodes, put the timeout on the client the node calls.
- **`error_handler=`** runs after retries are exhausted and may return a `Command` routing to a recorded degraded path. Use it only where a degraded result is acceptable and labelled; a retrieval failure that silently returns less evidence is worse than an error.

## Loops

A graph with a cycle needs its own bound. The default recursion limit is about 10,000 steps, which will not stop a runaway loop cheaply. Count rounds in state and pass a small explicit limit:

```python
graph.invoke(inputs, config={"recursion_limit": 3 * max_rounds + 2})
```

## Persistence

A read-only retrieval graph needs no checkpointer. Add one when a run must survive a restart or wait for a person:

- Checkpoints are written at super-step boundaries; choose `durability="sync"` when a step has side effects that must be recorded before the next one starts.
- Set `LANGGRAPH_STRICT_MSGPACK=true` and leave pickle fallback off.
- The MongoDB checkpointer does not support Azure Cosmos DB's Mongo API; `langchain-azure-cosmosdb` provides a Cosmos NoSQL saver.

## Parallel expansion

Fan out with `Send` when expansion channels are independent, give every key written in parallel a reducer, and sort explicitly before ranking: updates from one super-step arrive in no guaranteed order. A node added with `defer=True` runs after the branches finish.

## Testing

- Compile a fresh graph per test and call one node directly: `compiled.nodes["expansion"].invoke(state)`.
- Assert the fixed path: the same input visits the same nodes in the same order.
- Test the failure contract: a transient error is retried once, a rejection is not, and a failed run returns no partial evidence.
