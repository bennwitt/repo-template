---
name: taxonomy-design
description: "Design, audit and maintain a taxonomy or controlled vocabulary: scope from real content and queries, facets versus one tree, concept and label rules, hierarchy tests, a coverage trial, SKOS with a validation script, LLM-proposed terms under human approval, versioning and deprecation. Use to build or fix a tag set, category tree or thesaurus."
---

# Taxonomy design

A taxonomy is a set of **concepts** people and software agree to file things under. Its quality is decided by whether two people (or a person and a model) put the same item under the same concept, so every step below ends in something that can be checked against real items.

Vocabulary used throughout: a **concept** is one meaning with a stable identifier; a **label** is a string that names it (one preferred, any number of alternates); a **facet** is one independent dimension of description; a **scheme** is one published set of concepts.

If the structure must carry inheritance, constraints or inference, it is a class hierarchy, not a taxonomy: use `ontology-building`. To assign items to a finished taxonomy, use `taxonomy-classification`.

## 1. Fix the purpose and gather the warrant

Write down the one job the taxonomy does: filter search results, route work, drive navigation, or group items for reporting. A scheme built for navigation (shallow, familiar words) and one built for analytics (exclusive, exhaustive) are different schemes.

Then collect the **warrant**, the evidence that a concept deserves to exist:

- content warrant: a sample of the real items (100 or more, drawn across sources and dates);
- user warrant: search logs, the tags people already apply, the words in their questions;
- organisational warrant: categories a system, contract or report already requires.

Done when the purpose is one sentence and each warrant has a named file or export behind it.

## 2. Choose the structure

| Structure | Take it when | Cost |
| --- | --- | --- |
| Flat list | Under about thirty concepts, one dimension | None. Start here. |
| Facets: several small flat lists or trees | Items vary along independent dimensions (topic, document type, audience, stage) | Each facet is designed and governed separately |
| One hierarchy | A single dimension with real broader and narrower meanings | Depth costs agreement; every level is a decision the classifier can get wrong |
| Thesaurus: hierarchy plus related terms and alternate labels | Retrieval over a specialist vocabulary | Maintenance of the relationships |

Split a tree whose levels change dimension partway down ("Marketing > PDF > 2024") into facets: each of those is its own list. A concept that needs two parents is usually two facets.

## 3. Define each concept

A concept without a definition is a label, and labels are read differently by everyone.

| Field | Rule |
| --- | --- |
| Identifier | Opaque and stable (`c-0142`). Never derived from the label, never reused. |
| Preferred label | A noun phrase in the users' own words, one per language, unique within the scheme. Plural for countable things ("Invoices"), singular for processes and properties ("Fundraising"). |
| Alternate labels | Synonyms, abbreviations, former names. Each belongs to exactly one concept. |
| Definition | One sentence: the broader kind, then what separates this concept from its siblings. |
| Scope note | What is included and excluded when the boundary is not obvious, naming the sibling that takes the excluded cases. |
| Examples | Two or three real items, and one near miss with where it goes instead. |

## 4. Test the hierarchy

Apply to every parent and child:

- **All-and-some.** All of the child is a kind of the parent, and only some of the parent is the child. "Some invoices are documents; all invoices are documents" passes. "Paris" under "France" is a part, and "Finance" under "Company" is a department: keep part-of and kind-of in separate trees or separate facets.
- **One principle per level.** Siblings divide their parent by a single characteristic. "Email, Print, Donors, Events" mixes channel and audience.
- **Exclusive siblings.** An item belongs under one sibling for a stated reason. Where two apply, the scope notes say which wins.
- **No catch-alls.** "Other", "General" and "Miscellaneous" hide missing concepts. If one must exist, count what lands in it and review that count.

## 5. Trial it on real items

Before publishing, two classifiers (two people, or a person and a model) independently assign a held-out sample of 50 to 100 items. Measure:

| Measure | Reads as |
| --- | --- |
| Coverage | items that found a home. Low coverage is missing concepts. |
| Agreement (Cohen's kappa per facet) | whether the definitions carry the meaning. Disagreements name the concepts to fix. |
| Concentration | the largest concept's share. One concept holding most items needs splitting. |
| Empty concepts | concepts no item reached: no content warrant, or wrong sample |
| Confused pairs | the two concepts most often swapped: merge them, or sharpen both scope notes |

Revise and re-run on fresh items. Done when the disagreements that remain are about the items, not about what the concepts mean.

## 6. Encode and validate

Publish the scheme as data, versioned with the code that reads it. SKOS is the standard encoding and maps one to one onto the fields above; the mapping, a worked example, and the integrity rules are in [references/skos.md](references/skos.md).

From the skill directory, run the bundled [document types example](references/document-types.ttl). uv installs RDFLib in the script environment on first use. Replace the example path with the path to your own Turtle file when ready.

```bash
uv run scripts/skos_check.py references/document-types.ttl
```

The example prints `3 concepts, 0 errors, 0 warnings`. The script reports missing or duplicate preferred labels, labels claimed by two concepts, broken or cyclic broader links, orphans, and concepts outside any scheme. Errors exit 1, so it can gate a merge.

A JSON or YAML file is a fine working format for a small flat list. Keep the same fields and keep identifiers separate from labels.

## 7. Govern change

A taxonomy that cannot change rots; one that changes silently breaks everything classified under it. Rules, detailed in [references/governance.md](references/governance.md):

- Every change is a recorded proposal with its warrant and the items it affects.
- Deprecate, never delete: a retired concept keeps its identifier and points at its replacement.
- A split or merge ships with a migration map and a re-classification of the affected items.
- Version the scheme, and store the version with every assignment made under it.

## Proposing concepts with a model

A model reading a corpus sample will propose a plausible taxonomy in minutes, fitted to that sample. Use it as a source of candidates with evidence, never as the author. The procedure (batch, propose, merge, test on held-out items, approve) and what the research measured are in [references/induction.md](references/induction.md).

## References

- [references/skos.md](references/skos.md): SKOS mapping, example, integrity conditions, mappings to other schemes, SHACL. Read when encoding or exchanging a scheme.
- [references/induction.md](references/induction.md): LLM-assisted proposal and expansion. Read when bootstrapping from a corpus.
- [references/governance.md](references/governance.md): change types, deprecation, versioning, review signals. Read when a published scheme must change.
