#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["rdflib>=7"]
# ///
"""Check a SKOS concept scheme for the defects that break search and classification.

    uv run skos_check.py taxonomy.ttl [more.ttl ...] [--json] [--no-definitions]

Reads local RDF files (Turtle, RDF/XML, JSON-LD, N-Triples; the format is
taken from the extension). Errors exit 1; warnings alone exit 0.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from rdflib import OWL, RDF, Graph, Literal, URIRef
from rdflib.namespace import SKOS

LABELS = {"prefLabel": SKOS.prefLabel, "altLabel": SKOS.altLabel, "hiddenLabel": SKOS.hiddenLabel}


def key(literal: Literal) -> tuple[str, str]:
    return (" ".join(str(literal).casefold().split()), (literal.language or "").lower())


def check(graph: Graph, *, definitions: bool = True) -> list[dict]:
    issues: list[dict] = []

    def add(severity: str, rule: str, subject, message: str) -> None:
        issues.append(
            {
                "severity": severity,
                "rule": rule,
                "concept": graph.namespace_manager.normalizeUri(subject),
                "message": message,
            }
        )

    concepts = set(graph.subjects(RDF.type, SKOS.Concept))
    schemes = set(graph.subjects(RDF.type, SKOS.ConceptScheme))
    deprecated = {c for c in concepts if (c, OWL.deprecated, Literal(True)) in graph}
    parents: dict[URIRef, set[URIRef]] = defaultdict(set)
    for child, parent in graph.subject_objects(SKOS.broader):
        parents[child].add(parent)
    for parent, child in graph.subject_objects(SKOS.narrower):
        parents[child].add(parent)
    tops = set(graph.subjects(SKOS.topConceptOf, None)) | {
        o for _, o in graph.subject_objects(SKOS.hasTopConcept)
    }

    preferred: dict[tuple, list] = defaultdict(list)  # (scheme, label, language) -> concepts
    claimed: dict[tuple, set] = defaultdict(set)  # (label, language) -> concepts
    for concept in sorted(concepts):
        labels = {name: list(graph.objects(concept, prop)) for name, prop in LABELS.items()}
        if not labels["prefLabel"]:
            add("error", "missing-prefLabel", concept, "no skos:prefLabel")
        by_language = defaultdict(list)
        for label in labels["prefLabel"]:
            by_language[(label.language or "").lower()].append(str(label))
        for language, values in by_language.items():
            if len(values) > 1:
                add(
                    "error",
                    "S14-prefLabel-per-language",
                    concept,
                    f"{len(values)} preferred labels in language "
                    f"{language or '(none)'!r}: {sorted(values)}",
                )
        seen: dict[tuple, str] = {}
        for name, values in labels.items():
            for label in values:
                if key(label) in seen and seen[key(label)] != name:
                    add(
                        "error",
                        "S13-label-disjointness",
                        concept,
                        f"{str(label)!r} is both {seen[key(label)]} and {name}",
                    )
                seen[key(label)] = name
                if name != "hiddenLabel" and concept not in deprecated:
                    claimed[key(label)].add(concept)
        in_schemes = set(graph.objects(concept, SKOS.inScheme)) | set(
            graph.objects(concept, SKOS.topConceptOf)
        )
        if not in_schemes:
            add("warning", "no-scheme", concept, "not in any skos:ConceptScheme")
        for scheme in in_schemes:
            if schemes and scheme not in schemes:
                add("error", "undefined-scheme", concept, f"scheme {scheme} is not declared")
            if concept not in deprecated:
                for label in labels["prefLabel"]:
                    preferred[(scheme, *key(label))].append(concept)
        if (
            definitions
            and concept not in deprecated
            and not any(graph.objects(concept, SKOS.definition))
        ):
            add("warning", "missing-definition", concept, "no skos:definition")
        for parent in sorted(parents[concept]):
            if parent not in concepts:
                add("error", "broken-broader", concept, f"broader {parent} is not a skos:Concept")
            elif parent in deprecated and concept not in deprecated:
                add("warning", "deprecated-parent", concept, f"broader {parent} is deprecated")
        if not parents[concept] and concept not in tops and concept not in deprecated:
            add("warning", "orphan", concept, "no broader concept and not a top concept")
        if concept in deprecated and not any(
            graph.objects(concept, URIRef("http://purl.org/dc/terms/isReplacedBy"))
        ):
            add("warning", "deprecated-without-replacement", concept, "no dct:isReplacedBy")

    for (_, label, language), holders in sorted(preferred.items(), key=str):
        if len(holders) > 1:
            add(
                "error",
                "duplicate-prefLabel",
                sorted(holders)[0],
                f"preferred label {label!r}@{language or '-'} is shared with "
                + ", ".join(graph.namespace_manager.normalizeUri(c) for c in sorted(holders)[1:]),
            )
    for (label, language), holders in sorted(claimed.items()):
        if len(holders) > 1:
            add(
                "warning",
                "label-claimed-twice",
                sorted(holders)[0],
                f"label {label!r}@{language or '-'} also names "
                + ", ".join(graph.namespace_manager.normalizeUri(c) for c in sorted(holders)[1:]),
            )

    ancestors: dict[URIRef, set[URIRef]] = {}

    def climb(node: URIRef, trail: tuple) -> set[URIRef]:
        if node in ancestors:
            return ancestors[node]
        if node in trail:
            add("error", "broader-cycle", node, "is its own ancestor through skos:broader")
            return set()
        found: set[URIRef] = set()
        for parent in parents[node]:
            found.add(parent)
            found |= climb(parent, (*trail, node))
        ancestors[node] = found
        return found

    for concept in sorted(concepts):
        climb(concept, ())
    for a, b in sorted(graph.subject_objects(SKOS.related)):
        if b in ancestors.get(a, ()) or a in ancestors.get(b, ()):
            add(
                "error",
                "S27-related-vs-broader",
                a,
                f"is related to its own ancestor or descendant {b}",
            )
    for a, b in sorted(graph.subject_objects(SKOS.exactMatch)):
        for prop, name in ((SKOS.broadMatch, "broadMatch"), (SKOS.relatedMatch, "relatedMatch")):
            if (a, prop, b) in graph or (b, prop, a) in graph:
                add("error", "S46-exactMatch-disjointness", a, f"exactMatch and {name} to {b}")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--no-definitions", action="store_true", help="do not require definitions")
    args = parser.parse_args()
    graph = Graph()
    for path in args.files:
        graph.parse(path)
    concepts = len(set(graph.subjects(RDF.type, SKOS.Concept)))
    if not concepts:
        print("no skos:Concept found", file=sys.stderr)
        return 1
    issues = check(graph, definitions=not args.no_definitions)
    errors = sum(i["severity"] == "error" for i in issues)
    if args.json:
        print(json.dumps({"concepts": concepts, "errors": errors, "issues": issues}, indent=2))
    else:
        for issue in issues:
            print(
                f"{issue['severity']:7} {issue['rule']:30} {issue['concept']}: {issue['message']}"
            )
        print(f"{concepts} concepts, {errors} errors, {len(issues) - errors} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
