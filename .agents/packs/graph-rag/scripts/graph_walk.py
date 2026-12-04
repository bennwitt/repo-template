#!/usr/bin/env python3
"""Truncated personalized PageRank over a small graph, with the path to every node.

Importable (`personalized_walk`, `build_adjacency`) and runnable:

    python graph_walk.py graph.json --seed a1=0.9 --seed b4=0.7 --steps 3 --top 10

`graph.json` is {"edges": [{"source": "a1", "target": "a2", "type": "NEXT",
"weight": 1.0}, ...]}. Edges are walked in both directions. Standard library
only; a corpus of tens of thousands of passages walks in milliseconds.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

Adjacency = dict[str, list[tuple[str, float, str]]]


def rarity(total: int, sharing: int) -> float:
    """Weight for an edge to a shared entity or label: 1 when unique, 0 when universal."""
    if total < 2 or sharing < 1:
        return 0.0
    return max(0.0, math.log(total / sharing) / math.log(total))


def build_adjacency(edges: list[dict]) -> Adjacency:
    adjacency: Adjacency = defaultdict(list)
    for edge in sorted(edges, key=lambda e: (e["source"], e["target"], e.get("type", ""))):
        weight = float(edge.get("weight", 1.0))
        if weight <= 0:
            continue
        name = edge.get("type", "RELATED")
        adjacency[edge["source"]].append((edge["target"], weight, name))
        adjacency[edge["target"]].append((edge["source"], weight, edge.get("inverse", name)))
    return dict(adjacency)


def personalized_walk(
    adjacency: Adjacency,
    reset: dict[str, float],
    *,
    damping: float = 0.5,
    steps: int = 3,
) -> tuple[dict[str, float], dict[str, tuple[str, ...]]]:
    """Mass per node after `steps` rounds, and the likeliest path from a seed to it.

    Nothing further than `steps` hops from a seed receives mass or a path, so
    the traversal is bounded by construction. Outgoing weights are normalised
    per node, which is what dampens hubs. Mass at a dead end returns to the
    seeds, so the total stays 1.
    """
    total = sum(v for v in reset.values() if v > 0)
    if total <= 0:
        return {}, {}
    reset = {node: value / total for node, value in reset.items() if value > 0}
    out = {
        node: [(target, weight / norm, name) for target, weight, name in edges]
        for node, edges in adjacency.items()
        if (norm := sum(weight for _, weight, _ in edges)) > 0
    }
    mass = dict(reset)
    best: dict[str, tuple[float, tuple[str, ...]]] = {n: (1.0, (n,)) for n in reset}
    frontier = set(reset)
    for _ in range(steps):
        moved: dict[str, float] = defaultdict(float)
        returned = 0.0
        for node, value in mass.items():
            edges = out.get(node)
            if not edges:
                returned += value
                continue
            for target, probability, _ in edges:
                moved[target] += value * probability
        mass = {
            node: damping * moved.get(node, 0.0)
            + (1 - damping + damping * returned) * reset.get(node, 0.0)
            for node in moved.keys() | reset.keys()
        }
        reached = set()
        for node in sorted(frontier):
            likelihood, path = best[node]
            for target, probability, name in out.get(node, ()):
                candidate = likelihood * probability
                if target not in best or candidate > best[target][0]:
                    best[target] = (candidate, (*path, name, target))
                    reached.add(target)
        frontier = reached
    return mass, {node: path for node, (_, path) in best.items()}


def fuse(*rankings: list[str], k: int = 60) -> list[str]:
    """Reciprocal rank fusion of several best-first rankings."""
    scores: dict[str, float] = defaultdict(float)
    for ranking in rankings:
        for rank, item in enumerate(ranking, 1):
            scores[item] += 1 / (k + rank)
    return sorted(scores, key=lambda item: (-scores[item], item))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("graph", type=Path)
    parser.add_argument("--seed", action="append", required=True, help="node=score")
    parser.add_argument("--damping", type=float, default=0.5)
    parser.add_argument("--steps", type=int, default=3)
    parser.add_argument("--top", type=int, default=10)
    args = parser.parse_args()
    edges = json.loads(args.graph.read_text())["edges"]
    reset = {}
    for item in args.seed:
        node, _, score = item.partition("=")
        reset[node] = float(score or 1.0)
    mass, paths = personalized_walk(
        build_adjacency(edges), reset, damping=args.damping, steps=args.steps
    )
    ranked = sorted(
        ((value, node) for node, value in mass.items() if node not in reset),
        key=lambda pair: (-pair[0], pair[1]),
    )[: args.top]
    print(
        json.dumps(
            [{"node": n, "mass": round(v, 6), "path": list(paths[n])} for v, n in ranked],
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
