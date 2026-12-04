---
name: graph-rag
description: "Design and evaluate graph retrieval for RAG: whether a graph beats hybrid vector search, seed-then-expand with a personalized walk, fusion, pruning and hub dampening, community summaries for corpus-wide questions, and the equal-budget ablation that proves a gain. Use before adding GraphRAG, or when graph retrieval returns noise."
---

# Graph RAG

Graph retrieval is an **expansion** on top of passage retrieval, and it has to earn its context. Independent benchmarks agree on the shape of the result: graphs help multi-hop, temporal, comparison and corpus-wide questions, and are neutral or harmful on single-fact lookups and unanswerable questions. The numbers, with sources, are in [references/methods.md](references/methods.md).

Three terms carry the rest of this skill. A **seed** is a passage found by search (vector, lexical or both). An **expansion** is a passage reached from a seed through recorded structure. The **budget** is the number of passages (or tokens) the consumer will read.

## 1. Decide whether the questions need a graph

Collect 20 to 50 real questions and sort each into one row.

| Question shape | Example | What serves it |
| --- | --- | --- |
| Single fact | "What is the primary brand font?" | Hybrid search plus a reranker. A graph adds cost and noise. |
| Multi-hop | "Which template inherits the font the brand guide sets?" | Seed-then-expand over passages and the entities they share |
| Temporal or comparison | "What changed between the two proposals?" | Expansion over dated, typed relationships |
| Corpus-wide | "What themes recur across these 500 documents?" | Community summaries, or map-reduce at query time |
| Aggregate | "Total spend by region" | A table and a query. Not retrieval. |
| Unanswerable | "Who won the 1987 pitch?" | Nothing: measure how much each design returns anyway |

Done when every question has a row and the multi-hop, temporal and corpus-wide rows hold enough questions to justify the build. If they hold a handful, improve hybrid search and reranking instead (the `hybrid-search` and `reranking` skills) and stop here.

## 2. Pick the lightest design that serves those rows

| Design | Index cost | Serves | Take it when |
| --- | --- | --- | --- |
| Hybrid search, reranked | None beyond embeddings | Single fact | Always. It is the baseline every other row is measured against. |
| Structural expansion | None: uses document order, links, shared metadata | Local context around a seed | Documents reference each other or split one answer across neighbouring passages |
| Passage-entity graph with a personalized walk (HippoRAG 2 style) | One extraction pass | Multi-hop, comparison | The corpus repeats entities across documents. The strongest measured retrieval design. |
| Entity graph with community summaries (Microsoft GraphRAG) | An extraction pass plus a summary per community | Corpus-wide | Sensemaking questions dominate and the corpus is stable. Indexing costs roughly ten times a passage-entity graph. |
| Temporal graph (Graphiti style) | Extraction plus a contradiction check per fact | Temporal, agent memory | Facts change and "as of when" matters |

Keep the vector channel in every design: merge graph results with it, and return the seeds alone when nothing links. Routing a question to one retriever measured worse than running both.

## 3. Build seed-then-expand

The parts, in the order a query meets them. Each is specified in [references/retrieval-design.md](references/retrieval-design.md); `scripts/graph_walk.py` is the walk, runnable and importable.

1. **Seeds.** Vector search, fused with lexical search by reciprocal rank when identifiers and names matter. Filter by scope *before* nearest-neighbour selection.
2. **Walk.** A personalized PageRank from the seeds, weighted by their scores, over passages and whatever joins them: order, references, shared entities. Bound it by steps, so nothing further than a few hops scores at all.
3. **Dampen hubs.** Normalise each node's outgoing weight and weight a shared entity or label by its rarity. A node joined to everything explains nothing.
4. **Prune by the query.** Score every candidate against the query (a cross-encoder, or cosine against the stored vector) and drop the ones the walk reached but the question did not ask about. Without this step, expansion doubles the context and halves precision.
5. **Fuse and cap.** Fuse the walk rank and the relevance rank, cap passages per document, and stop at the budget.
6. **Explain.** Return the path that brought each expansion in, and say whether it is a recorded relationship or a derived association. A shared label is an association, never a fact.

Scope applies to every hop: a walk must not cross a document the caller may not read, even to reach one it may.

## 4. Prove the gain at equal budget

More passages find more evidence by construction, so "seeds plus expansion beat seeds" proves nothing. Compare three arms on the same questions, each spending the same budget:

- **semantic**: the seeds alone;
- **semantic_wide**: seeds plus the same number of extra passages taken straight from search;
- **graph**: seeds plus expansions.

`scripts/retrieval_ablation.py` scores them: support recall per question shape, expansion precision, what each arm returns for unanswerable questions, and a sign test over the questions the arms disagree on. Gold-set format, metrics and the judging traps are in [references/evaluation.md](references/evaluation.md).

Done when the graph arm beats `semantic_wide` on the shapes from step 1 it was built for, does not lose on single-fact questions, and the report states the sample size. A gain inside the noise is recorded as "no measured gain", and the graph stays off.

## When something is wrong

| Symptom | Cause | Fix |
| --- | --- | --- |
| Expansion returns plausible but irrelevant passages | No query-aware pruning | Step 3.4 |
| Every question pulls in the same passages | A hub: a team, a tag, a boilerplate section | Step 3.3; exclude the node from traversal |
| Multi-hop questions miss the second hop | The entity is two nodes, or missing from the graph | Measure answer-entity coverage; fix entity resolution before retrieval (`kg-builder`, `knowledge-graph-extraction`) |
| Single-fact questions got worse | Graph results replaced seeds | Keep the vector channel; merge, never replace |
| Confident answers to unanswerable questions | Summaries or expansions supply context regardless | Count passages returned for unanswerable questions; add a relevance floor |
| Corpus-wide answers are stale | Summaries were built once | Rebuild on a schedule, or summarise at query time |
| The graph arm wins only on an LLM judge | Judge bias toward longer context or first position | Score retrieved evidence against gold passages; randomise answer order |

## References

- [references/methods.md](references/methods.md): the systems, what each measured, what is unmaintained. Read when choosing a design or citing a number.
- [references/retrieval-design.md](references/retrieval-design.md): seeds, the walk and its parameters, pruning, fusion, paths, scope. Read when building step 3.
- [references/evaluation.md](references/evaluation.md): gold questions, the arms, the metrics, significance. Read when building step 4.
- [references/storage.md](references/storage.md): keeping a graph in MongoDB or DocumentDB, Postgres, or a graph database, with their limits. Read before adding a database.
- [references/langgraph-workflow.md](references/langgraph-workflow.md): orchestrating retrieval as a LangGraph workflow. Read when the pipeline runs in LangGraph.

For a specific tool, use its skill: `graphrag` (Microsoft GraphRAG), `lightrag`, `neo4j-graphrag-skill`.
