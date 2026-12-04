# Graph, knowledge-graph and taxonomy skills: sources and candidates

Reviewed 2026-12-03. Three research passes fed this: a catalog search (SkillDB, GitHub code
search over `SKILL.md` files, and the trees of the known skill collections), a literature pass
on graph retrieval, and one on LangGraph. Repository facts (stars, licenses, commits) are as of
that date. The reference implementation the skills were checked against is `kg-ledger`.

## Recommendation

Extend `knowledge-graph`, add `taxonomy` and `neo4j`. Vendor ten skills from four sources and
write three locally, because the largest gaps had no openly licensed skill of adequate quality:
choosing and evaluating a graph retrieval design, authoring a SKOS taxonomy, and classifying
content against one.

## Vendored

| Skill | Source | License | Why |
| --- | --- | --- | --- |
| `kg-builder` | Mathews-Tom/armory | MIT | The best vendor-neutral build skill found: a deterministic-versus-model boundary, competency questions as the schema's test, domain and range enforced in code, blocking then matching then merge with undo, supersession instead of overwrite. Scripts use the standard library and PyYAML. |
| `ontology-building` | mgillett43/ontology-skills | CC-BY-4.0 | An expert method in four modes (build, extend, review, refactor) that says where its sources conflict and which wins. Attribution is carried in the notices. Its `examples.md` is skeletons by its own admission. |
| `graphrag`, `lightrag` | TerminalSkills/skills | Apache-2.0 | Tool skills checked by their author against `graphrag` 3.3.0 and `lightrag-hku` 1.5.7. Both lead with cost and, for LightRAG, the server's open-by-default binding. |
| `neo4j-cypher-skill`, `neo4j-modeling-skill`, `neo4j-gds-skill`, `neo4j-vector-index-skill`, `neo4j-graphrag-skill`, `neo4j-document-import-skill` | neo4j/agent-skills | MIT | Neo4j's official skills: version-gated facts (Cypher 25, the `SEARCH` clause, GDS client 2.x), decision tables, routing between siblings. |

Review depth: every `SKILL.md` was read in full for `kg-builder`, `ontology-building` and
`graphrag`; the others were read at their frontmatter and headings, and every file of all ten
was searched for commands that fetch or execute, credentials, and instruction-like text. All
ten passed `skill-scanner` except `neo4j-document-import-skill`, whose one high finding is
`password="password"` in a LangChain connection example, recorded as an allowance.

Changes made through overrides: eight descriptions shortened to the 350-character limit, and
`allowed-tools` on five Neo4j skills narrowed from `Bash WebFetch` to `Read`. Upstream
pre-approves every shell command and web fetch while one of those skills is active; this
catalog leaves approval to the session.

## Written here

| Skill | Gap it fills | Basis |
| --- | --- | --- |
| `graph-rag` | No skill covered method choice across designs, or evaluation with concrete metrics | The literature pass (below) and the ranked expansion and ablation built in `kg-ledger` |
| `taxonomy-design` | The one expert SKOS skill found is source-available with a paid tier; the rest were thin | SKOS (W3C, 2009), ISO 25964 and ANSI/NISO Z39.19 practice, TnT-LLM and TaxoAdapt for model-proposed terms |
| `taxonomy-classification` | Nothing found for classifying against an existing taxonomy | Anthropic's classification cookbook measurements and `kg-ledger`'s classifier and its failure log |

`knowledge-graph-extraction` gained `references/corpus-findings.md` from `kg-ledger`'s
`docs/FINDINGS.md`.

## What the literature pass established

Sources and figures are in `graph-rag/references/methods.md`. The claims the skill rests on:

| Claim | Source |
| --- | --- |
| Graphs help multi-hop, temporal, comparison and summarisation questions and hurt or do nothing on single-fact and unanswerable ones | arXiv 2502.11371; arXiv 2506.05690 |
| A token-matched plain RAG closes most of the reported gap, so the baseline must spend the same budget | arXiv 2502.11371 |
| A personalized walk beats neighbour expansion (72.9 against 59.2 Recall@5), and rarity weighting adds two points | HippoRAG, arXiv 2405.14831 |
| Expansion without pruning halves retrieval F1 and doubles the passages | KG²RAG, arXiv 2502.06864 |
| Running both retrievers beats routing to one (+6.4% against +1.1%) | arXiv 2502.11371 |
| Community-summary indexing costs about ten times a passage-entity graph and answers unanswerable questions | HippoRAG 2, arXiv 2502.14802; arXiv 2502.11371 |
| LLM-judged gains shrink when judge bias is removed | arXiv 2506.06331 |

Not verified and kept out of the skill: per-question-type columns of the second GraphRAG-Bench
(arXiv 2506.02404), LinearRAG's venue, and LLMs4OL 2025 per-task rankings.

## Rejected

| Candidate | Reason |
| --- | --- |
| K-Dense-AI `networkx` | Ends with a block telling the agent to add the publisher's paper to the user's references and fetch it. Vendoring is byte-identical, so the block would ship. |
| microsoft/postgres-skills `pg-graph` | Good Apache AGE content, now bundled with a 69 KB Neo4j migration runner that spawns processes with the environment passed through. The AGE notes that matter are in `graph-rag/references/storage.md`. Revisit if Postgres becomes the graph store. |
| Knapp-Kevin `metadata-taxonomy-steward` | A sound governance workflow followed by a third of the file in boilerplate, including a prompt to file feedback issues upstream. |
| daniel-dona `ontology-skos-audit`, `ontology-shacl-validate` | Useful scripts, installed with `pip` into a throwaway venv and removed with `rm -rf`; dormant since May 2026. `taxonomy-design/scripts/skos_check.py` covers the checks and runs through `uv`. |
| yonatangross/orchestkit `langgraph` | Current, but marked an archive candidate by its own frontmatter and tied to sibling skills. `graph-rag/references/langgraph-workflow.md` carries what a retrieval workflow needs. |
| jeremylongshore LangGraph checkpointing and dev-loop skills | Pinned to LangGraph 1.0.x and anchored to a pain catalogue elsewhere in their pack |
| vezril `graph-databases` | A strong overview with unresolved wikilinks to sibling skills and one unverified standards claim; one maintainer |
| jesstalisman-ia SKOS skill | Source-available: organisations of 75 or more need a paid license |
| beep-effect `ontology-*`, `sparql-expert` | The best OWL, SHACL and SPARQL content found, copied from a repository with no license |
| Getty, DAAF igraph, and unlicensed repositories | Artistic-2.0, LGPL-3.0, or no license |
| FalkorDB, a5c-ai, ScaleDockHQ and aggregator copies | Stubs, machine-extracted spec quotes, or copies of the above |
| SkillDB results | Previews only, no license exposed |

## Gaps left open

RDF authoring (SPARQL, SHACL shapes, OWL modeling) beyond what `taxonomy-design` covers,
ArangoDB/AQL, GQL as a language, Graphiti and temporal graphs as a tool skill, and card-sort
and tree-test analysis. No adequate licensed skill exists for any of them; write one when a
project needs it.

No MCP server ships with these packs. Neo4j's own server needs a database and credentials,
which is a per-project decision.
