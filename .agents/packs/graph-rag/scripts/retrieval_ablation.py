#!/usr/bin/env python3
"""Score retrieval arms against gold evidence, at equal budget.

    python retrieval_ablation.py questions.json runs.json --baseline semantic_wide

`questions.json`: [{"id", "query", "shape"?, "answerable"?, "evidence": [{"terms":
[...], "source_suffixes": [...]}, ...]}]. Top-level "terms"/"source_suffixes"
are read as one evidence group.

`runs.json`: {"<arm>": {"<question id>": [{"text": "...", "sources": ["..."],
"expansion": false}, ...]}} with hits in the order the consumer reads them.

Prints per-arm metrics (overall and per question shape) and, for each arm
against the baseline, the questions won and lost with an exact sign test.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from math import comb
from pathlib import Path


def squash(text: str) -> str:
    return " ".join(text.casefold().split())


def groups(question: dict) -> list[dict]:
    if not question.get("answerable", True):
        return []
    found = list(question.get("evidence", []))
    if not found and ("terms" in question or "source_suffixes" in question):
        found = [question]
    if not found or any(not g.get("terms") and not g.get("source_suffixes") for g in found):
        raise SystemExit(f"question {question.get('id')!r} names no evidence")
    return found


def matches(group: dict, hit: dict) -> bool:
    suffixes = group.get("source_suffixes")
    if suffixes and not any(
        source.endswith(suffix) for source in hit.get("sources", []) for suffix in suffixes
    ):
        return False
    text = squash(hit.get("text", ""))
    return all(squash(term) in text for term in group.get("terms", []))


def score(question: dict, hits: list[dict]) -> dict:
    required = groups(question)
    expansions = [i for i, hit in enumerate(hits) if hit.get("expansion")]
    row = {"passages": len(hits), "expansions": len(expansions)}
    if not required:
        return row
    ranks = [
        next((i for i, hit in enumerate(hits, 1) if matches(group, hit)), None)
        for group in required
    ]
    found = [rank for rank in ranks if rank is not None]
    supporting = {i for i, hit in enumerate(hits) if any(matches(g, hit) for g in required)}
    return {
        **row,
        "rank": min(found) if found else None,
        "support_recall": len(found) / len(required),
        "full_support": len(found) == len(required),
        "supporting_expansions": sum(i in supporting for i in expansions),
    }


def mean(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 4) if values else None


def summarise(rows: list[dict]) -> dict:
    scored = [r for r in rows if "support_recall" in r]
    unanswerable = [r for r in rows if "support_recall" not in r]
    expansions = sum(r["expansions"] for r in scored)
    return {
        "answerable": len(scored),
        "hit": sum(r["rank"] is not None for r in scored),
        "mrr": mean([1 / r["rank"] if r["rank"] else 0.0 for r in scored]),
        "support_recall": mean([r["support_recall"] for r in scored]),
        "full_support": sum(r["full_support"] for r in scored),
        "mean_passages": mean([r["passages"] for r in rows]),
        "expansion_precision": (
            round(sum(r["supporting_expansions"] for r in scored) / expansions, 4)
            if expansions
            else None
        ),
        "unanswerable": len(unanswerable),
        "mean_passages_when_unanswerable": mean([r["passages"] for r in unanswerable]),
    }


def sign_test(wins: int, losses: int) -> float:
    n, k = wins + losses, min(wins, losses)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n) if n else 1.0


def evaluate(questions: list[dict], runs: dict, baseline: str | None = None) -> dict:
    ids = [q["id"] for q in questions]
    if len(set(ids)) != len(ids):
        raise SystemExit("question ids must be unique")
    rows = {
        arm: {q["id"]: score(q, results.get(q["id"], [])) for q in questions}
        for arm, results in runs.items()
    }
    shapes = defaultdict(list)
    for q in questions:
        shapes[q.get("shape", "unlabelled")].append(q["id"])
    report: dict = {"arms": {}, "comparisons": []}
    for arm, results in rows.items():
        report["arms"][arm] = {
            "all": summarise(list(results.values())),
            "by_shape": {
                shape: summarise([results[i] for i in members])
                for shape, members in sorted(shapes.items())
            },
        }
    if baseline:
        if baseline not in rows:
            raise SystemExit(f"no arm named {baseline!r}")
        for arm, results in rows.items():
            if arm == baseline:
                continue
            wins, losses = [], []
            for id_, base in rows[baseline].items():
                if "support_recall" not in base:
                    continue
                if results[id_]["support_recall"] > base["support_recall"]:
                    wins.append(id_)
                elif results[id_]["support_recall"] < base["support_recall"]:
                    losses.append(id_)
            report["comparisons"].append(
                {
                    "candidate": arm,
                    "baseline": baseline,
                    "wins": wins,
                    "losses": losses,
                    "sign_test_p": round(sign_test(len(wins), len(losses)), 4),
                }
            )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("questions", type=Path)
    parser.add_argument("runs", type=Path)
    parser.add_argument("--baseline", help="arm every other arm is compared with")
    args = parser.parse_args()
    report = evaluate(
        json.loads(args.questions.read_text()), json.loads(args.runs.read_text()), args.baseline
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
