# Encoding a taxonomy in SKOS

SKOS (Simple Knowledge Organization System, a W3C Recommendation since 2009) describes concept schemes: thesauri, classification schemes, subject headings, taxonomies. It states that one concept is broader than another without claiming the narrower one is a subclass, which is exactly the commitment a taxonomy makes.

## Mapping

| Design field | SKOS | Note |
| --- | --- | --- |
| Scheme | `skos:ConceptScheme` | One per published vocabulary or facet |
| Concept | `skos:Concept`, `skos:inScheme` | The IRI is the stable identifier |
| Preferred label | `skos:prefLabel` | At most one per language tag |
| Alternate labels | `skos:altLabel` | Synonyms, abbreviations |
| Search-only variants | `skos:hiddenLabel` | Misspellings; matched, never displayed |
| Code | `skos:notation` | A classification code, if one exists |
| Definition | `skos:definition` | |
| Scope note | `skos:scopeNote` | |
| Examples | `skos:example` | |
| Change history | `skos:changeNote`, `skos:historyNote` | |
| Parent | `skos:broader` (inverse `skos:narrower`) | State one direction; derive the other |
| Root | `skos:topConceptOf` (inverse `skos:hasTopConcept`) | |
| See also | `skos:related` | Symmetric, non-hierarchical |

## Example

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix ex:   <https://example.org/taxonomy/doc-type/> .

ex: a skos:ConceptScheme ;
    skos:prefLabel "Document types"@en ;
    owl:versionInfo "2.1.0" ;
    skos:hasTopConcept ex:c-0100 .

ex:c-0100 a skos:Concept ;
    skos:inScheme ex: ; skos:topConceptOf ex: ;
    skos:prefLabel "Proposals"@en ;
    skos:definition "Documents offering services to a named prospect in response to a request."@en .

ex:c-0110 a skos:Concept ;
    skos:inScheme ex: ; skos:broader ex:c-0100 ;
    skos:prefLabel "RFP responses"@en ;
    skos:altLabel "Bid responses"@en, "Tender responses"@en ;
    skos:hiddenLabel "RFP reponses"@en ;
    skos:definition "Proposals answering a formal request for proposal, section by section."@en ;
    skos:scopeNote "Excludes unsolicited pitches; file those under Capability statements."@en .

ex:c-0090 a skos:Concept ;
    skos:inScheme ex: ;
    skos:prefLabel "Bids"@en ;
    owl:deprecated true ;
    dct:isReplacedBy ex:c-0110 ;
    skos:historyNote "Merged into RFP responses in 2.0.0."@en .
```

## Integrity conditions worth enforcing

SKOS defines few hard rules; these are the ones that catch real defects. `scripts/skos_check.py` checks each.

| Rule | SKOS reference | Why it matters |
| --- | --- | --- |
| At most one `prefLabel` per language per concept | S14 | Two preferred labels means nobody knows which to display |
| `prefLabel`, `altLabel` and `hiddenLabel` of one concept are pairwise disjoint | S13 | A string cannot be both preferred and alternate |
| `related` is disjoint from the transitive closure of `broader` | S27 | A concept is not "related to" its own ancestor |
| `exactMatch` is disjoint from `broadMatch` and `relatedMatch` | S46 | A mapping is one kind, not two |

Conventions beyond the standard, enforced by thesaurus practice (ISO 25964, ANSI/NISO Z39.19):

- a preferred label is unique within a scheme and language;
- a label belongs to one concept only, so a search term resolves to one place;
- `broader` has no cycles, and every concept is a top concept or has a parent;
- every concept has a definition;
- a deprecated concept has no children and names its replacement.

SKOS does not make `broader` transitive. Query ancestors with a property path (`skos:broader+`) and do not assert `skos:broaderTransitive` by hand.

## Mapping to another scheme

| Property | Use when |
| --- | --- |
| `skos:exactMatch` | Interchangeable across both schemes, and safe to chain |
| `skos:closeMatch` | Interchangeable in some applications; do not chain |
| `skos:broadMatch` / `skos:narrowMatch` | The other scheme's concept is wider or narrower |
| `skos:relatedMatch` | Associated, not hierarchical |

Map to an established scheme (Schema.org types, an industry classification, a library subject scheme) before inventing concepts it already defines. Record who asserted each mapping and when; mappings are claims that go stale.

## Shape validation

To enforce house rules beyond SKOS (every concept has a definition in English, notation matches a pattern), write SHACL shapes and validate with pySHACL:

```bash
uv run --with pyshacl pyshacl -s shapes.ttl -f human taxonomy.ttl
```

```turtle
@prefix sh:   <http://www.w3.org/ns/shacl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix ex:   <https://example.org/shapes/> .

ex:ConceptShape a sh:NodeShape ;
    sh:targetClass skos:Concept ;
    sh:property [ sh:path skos:prefLabel ; sh:minCount 1 ; sh:uniqueLang true ] ;
    sh:property [ sh:path skos:definition ; sh:minCount 1 ] ;
    sh:property [ sh:path skos:inScheme ; sh:minCount 1 ] .
```

SHACL validates under a closed world: what is not stated is treated as absent. That is the right assumption for a release gate.

## When SKOS is the wrong encoding

- Items must inherit properties from their category, or membership must be inferred: that is a class hierarchy (RDFS or OWL, or typed code).
- The "taxonomy" is a dozen values in one application: an enum with definitions in the code is enough.
