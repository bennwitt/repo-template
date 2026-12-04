# Evaluating graph retrieval

Score what was retrieved against evidence a person marked, before scoring any generated answer. Answer quality depends on the generator; retrieval quality is what the graph changes.

## Gold questions

One JSON list. Each question names the evidence that answers it as one or more groups; a hit satisfies a group when it comes from a matching source and contains every term.

```json
[
  {"id": "font-01", "shape": "single", "query": "What is the primary brand font?",
   "evidence": [{"terms": ["primary font", "Montserrat"], "source_suffixes": ["brand-guidelines.md"]}]},
  {"id": "deck-03", "shape": "multi-hop", "query": "Which font does the deck template inherit?",
   "evidence": [{"terms": ["deck template", "brand guide"]},
                {"terms": ["Montserrat"], "source_suffixes": ["brand-guidelines.md"]}]},
  {"id": "none-02", "shape": "unanswerable", "query": "Who won the 1987 pitch?", "answerable": false}
]
```

- Write a group per passage the answer needs. A two-group question is a two-hop question.
- Prefer stable passage identifiers over terms when the corpus has them. Terms survive re-chunking; identifiers do not.
- Include every shape from the decision table, in roughly the proportion real users ask them. A set of only multi-hop questions flatters the graph.
- Twenty questions separate a working design from a broken one. Telling two working designs apart takes more: see the sign test below.

## Arms

Run every arm on every question at one budget.

| Arm | Returns | Answers |
| --- | --- | --- |
| `semantic` | top-k seeds | the floor |
| `semantic_wide` | top-(k + n) from search | what the same budget buys with no graph |
| `graph_<strategy>` | k seeds plus n expansions | what the graph adds |

The comparison that decides anything is `graph_*` against `semantic_wide`. In one systematic comparison a token-matched plain RAG closed almost the whole reported gap.

## Metrics

| Metric | Meaning |
| --- | --- |
| `hit` | questions with at least one evidence group retrieved |
| `mrr` | mean reciprocal rank of the first supporting passage |
| `support_recall` | mean share of a question's evidence groups retrieved. The multi-hop metric. |
| `full_support` | questions with every group retrieved |
| `expansion_precision` | share of expansion passages that are gold evidence. The rest is cost. |
| `mean_passages_when_unanswerable` | what the design returns when nothing applies |

Report each by question shape. An average over shapes hides the trade a graph makes: gains on multi-hop, losses on single-fact.

## Is the difference real

For two arms, count the questions where one retrieved more of the evidence than the other and ignore ties. With `w` wins and `l` losses, the exact two-sided sign test is `p = min(1, 2 · Σ_{i ≤ min(w,l)} C(w+l, i) / 2^(w+l))`.

Six wins and no losses gives p = 0.03. Three wins and one loss gives p = 0.63: not a finding. `scripts/retrieval_ablation.py` prints both lists and the p-value so a reader can inspect the questions, which is worth more than the number.

## Running it

Produce one JSON file of results per arm set, then score offline:

```json
{"semantic_wide": {"font-01": [{"text": "…", "sources": ["docs/brand-guidelines.md"], "expansion": false}]},
 "graph_ranked":  {"font-01": [{"text": "…", "sources": ["docs/brand-guidelines.md"], "expansion": true}]}}
```

```bash
python scripts/retrieval_ablation.py questions.json runs.json --baseline semantic_wide
```

Keeping retrieval and scoring apart means a changed gold set re-scores old runs for free.

## Traps

- **LLM judges prefer length and position.** Judged win rates favoured the first-presented answer up to 97% of the time in one study. If a judge is used, randomise order, match context length across arms, and report the retrieval metrics beside it.
- **Graph construction can leak the answer.** A graph built with outcome labels as hub nodes will "discover" clusters by outcome.
- **A smoke test is not a benchmark.** Three queries that look right establish that the service runs.
- **Re-measure after re-chunking, a new embedding model, or a new extraction prompt.** Each changes every arm.

## Graph health, measured alongside

| Check | Reads as |
| --- | --- |
| Share of isolated nodes | extraction found entities but no relations, or resolution under-merged |
| Largest-component share | whether multi-hop paths can exist at all |
| Degree distribution and the top hubs | which nodes will dominate traversal |
| Answer-entity coverage | share of gold-answer entities present as nodes; the ceiling on multi-hop recall |
| Evidence spans located in their passage | provenance that can be cited |
