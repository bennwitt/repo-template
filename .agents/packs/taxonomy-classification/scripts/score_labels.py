#!/usr/bin/env python3
"""Score predicted labels against gold: per-label metrics, confusions, agreement.

    python score_labels.py gold.jsonl predicted.jsonl [--json]

Each file holds one JSON object per line: {"id": "...", "label": "..."} for a
single-label facet, or {"id": "...", "labels": ["...", ...]} for multi-label.
Use "none" for "no concept applies". Items missing from the predictions count
as "unclassified". Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


def load(path: Path) -> dict[str, frozenset[str]]:
    rows: dict[str, frozenset[str]] = {}
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        labels = row["labels"] if "labels" in row else [row["label"]]
        if row["id"] in rows:
            raise SystemExit(f"{path}:{number}: duplicate id {row['id']!r}")
        rows[row["id"]] = frozenset(labels)
    return rows


def kappa(pairs: list[tuple[str, str]]) -> float | None:
    """Cohen's kappa for single-label pairs: agreement beyond chance."""
    if not pairs:
        return None
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    expected = sum(left[label] * right[label] for label in left) / (n * n)
    return None if expected == 1 else (observed - expected) / (1 - expected)


def score(gold: dict[str, frozenset[str]], predicted: dict[str, frozenset[str]]) -> dict:
    missing = frozenset({"unclassified"})
    labels = sorted(
        {x for found in gold.values() for x in found}
        | {x for found in predicted.values() for x in found}
    )
    per_label = {}
    for label in labels:
        tp = sum(label in gold[i] and label in predicted.get(i, missing) for i in gold)
        fp = sum(label not in gold[i] and label in predicted.get(i, missing) for i in gold)
        fn = sum(label in gold[i] and label not in predicted.get(i, missing) for i in gold)
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        f1 = 2 * precision * recall / (precision + recall) if precision and recall else None
        per_label[label] = {
            "support": tp + fn,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }
    single = all(len(s) == 1 for s in gold.values()) and all(
        len(predicted.get(i, missing)) == 1 for i in gold
    )
    pairs = (
        [(next(iter(gold[i])), next(iter(predicted.get(i, missing)))) for i in gold]
        if single
        else []
    )
    confusions = Counter((g, p) for g, p in pairs if g != p)
    return {
        "items": len(gold),
        "unclassified": sum(i not in predicted for i in gold),
        "exact_match": sum(gold[i] == predicted.get(i, missing) for i in gold) / len(gold),
        "kappa": kappa(pairs),
        "gold_none": sum("none" in s for s in gold.values()),
        "predicted_none": sum("none" in predicted.get(i, missing) for i in gold),
        "per_label": per_label,
        "confusions": [
            {"gold": g, "predicted": p, "count": c} for (g, p), c in confusions.most_common(10)
        ],
        "extra_predictions": sorted(set(predicted) - set(gold))[:20],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("gold", type=Path)
    parser.add_argument("predicted", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    gold = load(args.gold)
    if not gold:
        print("gold file is empty", file=sys.stderr)
        return 1
    report = score(gold, load(args.predicted))
    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    fmt = lambda v: "  -  " if v is None else f"{v:5.2f}"  # noqa: E731
    print(
        f"{report['items']} items, exact match {report['exact_match']:.3f}, "
        f"kappa {fmt(report['kappa']).strip()}, unclassified {report['unclassified']}"
    )
    print(f"none: gold {report['gold_none']}, predicted {report['predicted_none']}")
    print(f"{'label':32} {'n':>4}  prec  recall   f1")
    for label, row in report["per_label"].items():
        print(
            f"{label[:32]:32} {row['support']:>4} {fmt(row['precision'])} "
            f"{fmt(row['recall'])} {fmt(row['f1'])}"
        )
    for row in report["confusions"]:
        print(f"confused: gold {row['gold']} -> predicted {row['predicted']} x{row['count']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
