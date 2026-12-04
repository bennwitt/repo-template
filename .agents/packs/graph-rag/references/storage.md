# Where to keep the graph

At the size of most private corpora (thousands to low millions of passages), the graph fits in the store already holding the passages. Add a graph database when queries need it, not because the data is a graph. Limits below were read from vendor documentation on 2026-12-03.

## Decide by the query

| Need | Simplest store that does it |
| --- | --- |
| Seed-then-expand with a ranked walk, corpus under ~100k passages | Edges in the document or relational store; adjacency loaded into memory per immutable release |
| Fixed-depth neighbour lookups | MongoDB `$graphLookup`, or a SQL recursive CTE |
| Variable-length path patterns, shortest paths, graph algorithms in the database | A graph database (Neo4j, Memgraph, FalkorDB), or Apache AGE on Postgres |
| Standards-based interchange, reasoning | An RDF store with SPARQL |

## MongoDB and Azure DocumentDB

`$graphLookup` does recursive lookups inside an aggregation.

- It returns matches in no guaranteed order and has no per-hop limit and no scoring. Ranking happens in application code.
- `restrictSearchWithMatch` takes a query filter, not aggregation expressions.
- The stage is bound by aggregation memory (100 MB before it spills to disk on MongoDB), and its results arrive as one array on one document.
- `maxDepth` bounds the walk; always set it.

Azure DocumentDB (the MongoDB-compatible vCore service) supports `$graphLookup`. Its default query timeout is 120 seconds and query memory depends on the tier. Vector indexes (HNSW, DiskANN) need tier M30 or higher. Full-text BM25 search is in preview and `$rankFusion` is unsupported, so fuse channels in application code. Azure Cosmos DB for MongoDB (RU) does not support `$graphLookup`.

Use `$graphLookup` for one- or two-hop candidate generation with a scope filter. For a ranked walk, read the edges once and walk in memory.

## Postgres

- **Recursive CTE** over `edges(source, target, type, weight)` with an index on each endpoint. Carry a depth column and a visited array to stop cycles. Adequate into the low millions of edges.
- **Apache AGE** adds openCypher inside SQL: `SELECT * FROM ag_catalog.cypher('graph', $$ MATCH … $$) AS (v agtype)`. Azure Database for PostgreSQL ships it. Queries cannot take bind parameters inside the `$$` body.
- `pgvector` in the same database gives seeds and expansion one transaction and one scope filter.

## Graph databases

- **Neo4j**: the widest tooling. Vector indexes with in-index filtering from 2026.01. See the `neo4j-*` skills.
- **Memgraph, FalkorDB**: in-memory, openCypher. Both active.
- **Kuzu** was archived on 2025-10-10; LadybugDB continues it as a fork.
- **Azure Cosmos DB for Gremlin** limits traversals to 32 hops and 30 seconds, and its documentation steers new work elsewhere.

## Whatever the store

- Key nodes and edges deterministically from content, so a rebuild overwrites.
- Publish a graph as an immutable release beside the passages it indexes, and switch a pointer to activate it. A graph edited in place cannot be compared with the one that produced last week's answer.
- Keep provenance on the edge: source document, evidence span, the recipe that derived it.
- Index both endpoints of every edge and whatever the scope filter reads.
