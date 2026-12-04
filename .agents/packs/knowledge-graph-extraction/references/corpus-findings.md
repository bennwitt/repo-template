# What a 105-document run found

The pipeline in this skill was run over 105 proposal documents: 2,350 entities and 417,836 edges. Each finding below was measured there, and none appeared on a five-document test corpus. Check for each before trusting a graph built at that size.

## Link an entity to the passage, not the document

**Found.** The bridge from entities into the passage store linked each entity to every chunk of its source document: 2,350 entities at about 176 chunks each made 413,997 edges, 99% of the graph, each saying only "somewhere in this document". A traversal from an entity returned the whole document.

**Fix.** The entity already carries a verbatim evidence span. Locate that span in the chunk text and link only there, carrying the span on the edge. On 200 sampled entities, 172 resolved to a specific passage and 28 did not, so keep a fallback and mark it:

1. the chunk containing the span, whitespace-normalised;
2. else the chunk holding the longest run of the span's words from either end, when that run covers at least half the span (an evidence paragraph can straddle two chunks);
3. else, for evidence that is the document title, the document's first chunk;
4. else one edge per chunk, labelled `structural` and weighted `1 / chunks`, so a traversal can discount it.

## Descriptions leak across documents when nodes merge

**Found.** Two clients asked a similar question. Resolution merged the two requirement entities, and the surviving description named the wrong client on the other's node.

**Fix.** Merging a concept that really is shared can be right. Carrying one document's description onto another's is not. Keep descriptions per source document on a merged node (a list keyed by document), or resolve document-scoped types within a document only. Decide per entity type: an organisation is global, a requirement belongs to its document.

## Entity names that are sentences

**Found.** A `REQUIREMENT` node named "Growth in direct marketing gross revenue, donor acquisition, retention…", and an edge pointing at "# DIRECT MAIL FUNDRAISING AGENCY PARTNER" with the heading mark still attached.

**Fix.** Validate names in code after extraction: strip markup, cap the length, and route anything over the cap to a property (`statement`) with a short name generated for the node. A type whose instances are sentences by nature is a signal that it should be a claim with text, not an entity to join on.

**Related.** Resolution gave some broad entities a single generic alias (`acquisition`), so every query containing that word matched the node. Match on a one-word alias only when the word also appears in the entity's primary name.

## Evidence that is a whole table

**Found.** Three of four edges on one document cited the same 13-row table as evidence. Correct and unquotable.

**Fix.** Anchor evidence at the narrowest unit the source offers (a row, a sentence, a list item), cap the length of a span, and prefer the shortest anchor that still states the fact. Report the share of evidence spans over the cap in the health report.

## Transient validation failures

**Found.** Over 8,967 classification calls, 287 failed schema validation on the first pass; a re-run fixed all but 53. The same inputs passed on retry, so this was provider variance.

**Fix.** Retry a validation failure up to twice, then record the item as failed with its reason and continue. One missing row blocked a vector index build downstream, which made a medium-severity fault a release blocker.

## Nothing is known without a gold set

**Found.** Entity F1 0.941 and relation F1 0.762 had been measured on a 16-node synthetic set and said nothing about the real corpus. Model and prompt comparisons could not be ranked.

**Fix.** Label three to five real documents before tuning anything. The cheap start is the spine only: the two or three relation types the questions depend on, about twenty rows per document. The recall ceiling in `evaluation.md` keeps a partial gold set honest.
