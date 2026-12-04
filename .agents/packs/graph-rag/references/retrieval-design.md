# Seed-then-expand: the design

The parameters below are starting points taken from the cited papers. Calibrate each one with the ablation in [evaluation.md](evaluation.md) on your own questions; none is a constant.

## The graph to walk

Passages are the nodes that get returned. Everything else exists to join them.

| Edge | Joins | Source | Weight to start from |
| --- | --- | --- | --- |
| `NEXT` | consecutive passages of one document | chunking | 1.0 |
| `CONTAINS` | document and its passages | chunking | 0.5 |
| `REFERENCES` | document and a document it links to | resolved links | 1.0 |
| `MENTIONS` | passage and an entity extracted from it | extraction, anchored to the passage holding the evidence span | rarity of the entity |
| `HAS_LABEL` | passage and a classification or tag | classifier or rules | rarity of the label |

Link an entity to the **passage that holds its evidence**, never to every passage of its document. Document-level links were 99% of the edges in one measured graph and made every traversal return the whole document.

Record on each edge where it came from. A `REFERENCES` edge is a recorded fact; a `HAS_LABEL` edge is a derived association and must be reported as one.

## Seeds

- Run vector search with the scope filter applied before nearest-neighbour selection. Filtering afterwards starves narrow scopes.
- Add a lexical channel when queries contain identifiers, product names or codes, and fuse the two by reciprocal rank: `score = Σ 1 / (60 + rank)` over channels, taking 20 to 100 results per channel.
- Seeding from extracted facts beats seeding from recognised entities (87.1 against 74.6 Recall@5 in HippoRAG 2): embed each relationship as a sentence, match the query against those, and seed the passages they came from. Fall back to the dense seeds when no fact matches.

## The walk

Personalized PageRank from the seeds, truncated to a fixed number of steps.

```
reset[seed] ∝ seed score
mass ← reset
repeat steps times:
    mass ← (1 − damping) · reset + damping · (mass moved along normalised out-edges)
```

- **Damping 0.5** (HippoRAG 2). Higher values wander further from the seeds.
- **Steps 2 to 3.** Truncating bounds the traversal: no node further than `steps` hops receives any mass, so the worst case is known before the query runs.
- **Normalised out-edges.** Dividing each node's outgoing weight by its total is what makes a hub harmless: a document with two hundred passages passes each a two-hundredth.
- **Rarity weights.** Weight a `MENTIONS` or `HAS_LABEL` edge by `log(N / df) / log(N)`, where `df` is the number of passages sharing the entity or label. Drop a label that covers more than a small fixed number of passages, or only one document: it associates nothing.
- **Dead ends** return their mass to the seeds, so the total stays 1 and scores are comparable across queries.

`scripts/graph_walk.py` implements this with the path tracking below, in the standard library.

Why a walk and not "seeds plus their neighbours": a passage adjacent to two seeds, or reachable by two kinds of edge, accumulates mass from each, so agreement between seeds becomes a ranking signal. In HippoRAG's ablation the walk scored 72.9 Recall@5 against 59.2 for neighbour expansion.

## Pruning by the query

The walk ranks by structure. The question is not in it. Score each of the top candidates against the query before returning any:

1. Take the top `4 × budget` candidates by walk mass.
2. Score each against the query: a cross-encoder reranker if one is deployed, otherwise cosine between the query vector and the candidate's stored vector.
3. Drop candidates below a relevance floor. A floor relative to the weakest seed (start at half its score) adapts to how well the query matched at all.
4. Fuse the walk rank and the relevance rank by reciprocal rank and take the top of that.

Then cap passages per document (two is a reasonable start) so one long document cannot fill the budget.

## Paths

Track, for every node the walk reaches, the likeliest path from a seed: at each step keep the predecessor that maximises the product of transition probabilities. Return it with the passage:

```json
{"type": "graph", "path": ["<seed>", "IN_DOCUMENT", "<doc>", "REFERENCES", "<doc2>", "CONTAINS", "<passage>"], "basis": "resolved local reference"}
{"type": "association", "path": ["<seed>", "HAS_LABEL", "voice", "LABEL_OF", "<passage>"], "basis": "shared derived classification; not a factual or causal claim"}
```

A path that crosses any derived edge is an association. Consumers use the distinction: a recorded reference can be cited as a relationship, a shared label cannot.

## Scope

Build the walkable graph from in-scope documents only. Filtering results after an unrestricted walk leaks: an out-of-scope document can still carry mass between two in-scope passages, which reveals that it exists and what it links.

## Corpus-wide questions

A walk from seeds cannot answer "what are the themes". Two options:

- **Precomputed summaries.** Cluster the entity graph (Leiden), summarise each community, answer by map-reduce over the summaries. Select communities by relevance to the query first: Microsoft measured a 77% token saving. Rebuild on a schedule; incremental updates drift.
- **Query-time map-reduce.** Retrieve widely (hundreds of passages), summarise in batches, then combine. No index to keep fresh; slower per question.

Both answer unanswerable questions too readily. Count what they return when nothing in the corpus applies.

## What is deterministic and what is a model call

| Step | Deterministic | Model |
| --- | --- | --- |
| Seeds | index lookup, fusion | the embedding |
| Walk, hub dampening, caps | all of it | none |
| Pruning | fusion, floor | the reranker, if used |
| Fact filtering | none | optional small call over the top five matched facts (+0.7 Recall@5 in HippoRAG 2) |

Keep retrieval a fixed sequence. An agent that chooses its own traversal is harder to evaluate and to reproduce, and nothing above needs one.
