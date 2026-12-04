# Graph retrieval methods and what they measured

Checked against the cited sources on 2026-12-03. Benchmarks are the authors' own unless marked independent. Re-check a number before quoting it in a decision record: several of these papers have later versions.

## When a graph helps: the independent evidence

**RAG vs. GraphRAG, a systematic evaluation** ([arXiv 2502.11371](https://arxiv.org/abs/2502.11371), v4 2026-11-07).

| Measure | Plain RAG | Community GraphRAG (local) | HippoRAG 2 |
| --- | --- | --- | --- |
| Natural Questions F1 (single-hop) | 64.78 | 63.01 | 61.03 |
| HotpotQA F1 | 60.04 | 61.66 | 63.01 |
| MultiHop-RAG accuracy | 67.02 | 69.01 | 70.27 |
| MultiHop-RAG, temporal questions | 30.70 | 50.60 | not reported |
| MultiHop-RAG, null (unanswerable) queries | 96.01 | 80.07 | not reported |

- Global (community-summary) search scored 19.27 on null queries: it answers when it should abstain.
- Running both retrievers and concatenating their context gained 6.4%; routing each question to one gained 1.1%.
- Only about 65.8% of HotpotQA answer entities existed in the built graph. An entity that was never extracted cannot be traversed to.
- A token-matched plain RAG nearly closed the gap (71.01 against 71.17), except on temporal questions.
- LLM judges preferred the first-presented answer 97% and 88% of the time on QMSum.

**GraphRAG-Bench, "When to use graphs in RAG"** ([arXiv 2506.05690](https://arxiv.org/abs/2506.05690), ICLR 2026).

| Task | RAG with rerank | Microsoft GraphRAG | HippoRAG 2 |
| --- | --- | --- | --- |
| Fact retrieval | 60.92 | 49.29 | 60.14 |
| Complex reasoning | 42.93 | 50.93 | 53.38 |
| Summarisation | 51.30 | 64.40 | 64.10 |

- Reranking alone raised plain RAG's evidence recall from 61.4 to 83.2.
- Prompt size per query: plain about 0.9k tokens, HippoRAG 2 about 1k, Microsoft GraphRAG local about 39k, LightRAG about 100k.

**Unbiased evaluation** ([arXiv 2506.06331](https://arxiv.org/abs/2506.06331), v2 2026-08-13): once question and judge biases are removed, graph gains are "much more moderate than reported previously".

Read together: a graph is a win on multi-hop, temporal, comparison and summarisation questions; a loss or a wash on single-fact and unanswerable ones; and a large share of reported gains is extra context, not structure.

## Passage-centric designs

**HippoRAG 2** ([arXiv 2502.14802](https://arxiv.org/abs/2502.14802), ICML 2025). Personalized PageRank over a graph of phrases and passages. Seeds come from matching the query to extracted triples, with an LLM filter over the top five; passage nodes are seeded at weight 0.05 and the walk uses damping 0.5.

- Recall@5: MuSiQue 74.7 against 69.7 dense; 2Wiki 90.4 against 76.5; Natural Questions 78.0 against 75.4.
- Ablation, average Recall@5: seeding from query-to-triple matches 87.1; seeding from recognised entities 74.6; without passage nodes 81.0; without the LLM triple filter 86.4.
- Indexing 11,656 passages took 9.2M input and 3.0M output tokens. Microsoft GraphRAG took 115.5M and 36.1M on the same passages.

**HippoRAG** ([arXiv 2405.14831](https://arxiv.org/abs/2405.14831)). The ablation that justifies a walk over neighbour expansion, average Recall@5: full personalized PageRank 72.9; query nodes plus their neighbours with no walk 59.2; without node specificity (rarity weighting) 70.9.

**KG²RAG** ([arXiv 2502.06864](https://arxiv.org/abs/2502.06864), NAACL 2025). Seed passages, one-hop expansion over triples, then organise and rerank. Without the organise-and-rerank step, retrieval F1 fell from 0.436 to 0.259 and the number of passages doubled. Expansion without pruning is the failure mode.

**LinearRAG** ([arXiv 2510.10114](https://arxiv.org/abs/2510.10114)). No relation extraction and no LLM at indexing: named-entity recognition, an entity-sentence-passage graph, then a walk. The authors report it beating HippoRAG 2 on HotpotQA, 2Wiki and MuSiQue. A reason to try a cheap graph before an extracted one.

## Community-summary designs

**Microsoft GraphRAG** ([docs](https://microsoft.github.io/graphrag/), v3.3.0, 2026-10-08).

- `standard` indexing extracts with an LLM; `fast` uses noun phrases and co-occurrence, with the LLM only for community reports. The docs put graph extraction at about 75% of indexing cost.
- Query modes: `local`, `global`, `drift`, `basic`. [Dynamic community selection](https://www.microsoft.com/en-us/research/blog/graphrag-improving-global-search-via-dynamic-community-selection/) cut global-search tokens by 77% with no significant quality change.
- Claim extraction is off by default because its prompt needs tuning per domain.
- LazyGraphRAG, which defers summarisation to query time, is not in the open-source library.

**LightRAG** ([repository](https://github.com/HKUDS/LightRAG), v1.5.8, 2026-11-23). Dual-level retrieval; the default `mix` mode merges local, global and plain vector results. Independent results are weak: about 100k prompt tokens per query and low context relevance in GraphRAG-Bench.

Incrementally updated communities drift from what a full rebuild would produce (reported in the Zep paper below), so a summary index needs periodic rebuilds.

## Temporal designs

**Graphiti / Zep** ([arXiv 2501.13956](https://arxiv.org/abs/2501.13956)). Each relationship carries two time axes: when it was true (valid from, invalid from) and when the system learned and later retired it (created, expired). A contradicted relationship is invalidated, never deleted. Search fuses cosine, BM25 and breadth-first traversal, then reranks. LongMemEval: 71.2% against 60.2% for full context.

## Graph quality limits retrieval

- **Duplicate entities.** In [Deg-RAG](https://arxiv.org/abs/2510.14271), 40% of extracted entities could be merged with no loss of answer quality, and entity resolution mattered more than re-checking triples. Type-aware blocking worked best.
- **Missing entities.** See the 65.8% coverage figure above. Track answer-entity coverage as a graph metric.
- **Extraction order.** [KGGen](https://arxiv.org/abs/2502.09956) extracts entities first, then relations over that entity list, and reports better consistency than one pass.
- **Cheap extraction.** Dependency parsing kept 94% of LLM-extraction performance on two enterprise datasets ([arXiv 2507.03226](https://arxiv.org/abs/2507.03226)).

## Unmaintained: borrow the idea, not the dependency

| Package | Last release | Note |
| --- | --- | --- |
| `langchain-graph-retriever` | 0.8.0, 2025-04-04 | Metadata-edge traversal over a vector store. The pattern is sound; write the traversal as your own function. |
| `fast-graphrag` | 2025-04 | PageRank retrieval |
| `nano-graphrag` | 2024-10 | Minimal GraphRAG |
| Kuzu | Archived 2025-10-10 | The LadybugDB fork continues |
