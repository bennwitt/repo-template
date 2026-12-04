"""The knowledge-graph, taxonomy and neo4j packs land complete, and their scripts run."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from repo_template.model import Result
from repo_template.standards import load_skill_packs, sync_project_packs

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / ".agents" / "packs"
LOCAL = {
    "graph-rag": (
        "references/methods.md",
        "references/retrieval-design.md",
        "references/evaluation.md",
        "references/storage.md",
        "references/langgraph-workflow.md",
        "scripts/graph_walk.py",
        "scripts/retrieval_ablation.py",
    ),
    "taxonomy-design": (
        "references/skos.md",
        "references/induction.md",
        "references/governance.md",
        "scripts/skos_check.py",
    ),
    "taxonomy-classification": ("references/prompting.md", "scripts/score_labels.py"),
    "knowledge-graph-extraction": ("references/corpus-findings.md",),
}


def run(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(PACKS / script), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_packs_link_every_skill_and_every_file_a_skill_points_at(tmp_path: Path) -> None:
    packs = load_skill_packs(ROOT / ".agents")
    assert packs["knowledge-graph"] == [
        "knowledge-graph-extraction",
        "kg-builder",
        "ontology-building",
        "graph-rag",
        "graphrag",
        "lightrag",
    ]
    assert packs["taxonomy"] == ["taxonomy-design", "taxonomy-classification", "ontology-building"]
    assert len(packs["neo4j"]) == 6 and all(name.startswith("neo4j-") for name in packs["neo4j"])

    project = tmp_path / "project"
    project.mkdir()
    selected = ["knowledge-graph", "taxonomy", "neo4j"]
    result = Result(project)
    sync_project_packs(
        project,
        selected,
        result,
        check=False,
        agents_dir=ROOT / ".agents",
        ignored=lambda paths: set(paths),
    )
    assert not result.errors
    for client in (".agents", ".claude"):
        skills = project / client / "skills"
        for name in {skill for pack in selected for skill in packs[pack]}:
            assert (skills / name / "SKILL.md").is_file(), name
        for name, files in LOCAL.items():
            for file in files:
                assert (skills / name / file).is_file(), f"{name}/{file}"
    for name, files in LOCAL.items():
        body = (PACKS / name / "SKILL.md").read_text()
        for file in files:
            assert file in body, f"{name}/SKILL.md does not point at {file}"

    checked = Result(project)
    sync_project_packs(
        project,
        selected,
        checked,
        check=True,
        agents_dir=ROOT / ".agents",
        ignored=lambda paths: set(paths),
    )
    assert not checked.needs_attention


def test_neo4j_skills_leave_tool_approval_to_the_session() -> None:
    for name in load_skill_packs(ROOT / ".agents")["neo4j"]:
        frontmatter = (PACKS / name / "SKILL.md").read_text().split("---")[1]
        for line in frontmatter.splitlines():
            if line.startswith("allowed-tools:"):
                assert line.split(":", 1)[1].strip().strip('"') == "Read", name


def test_the_walk_ranks_by_agreement_and_never_leaves_its_hop_bound(tmp_path: Path) -> None:
    edges = [{"source": f"p{i}", "target": f"p{i + 1}", "type": "NEXT"} for i in range(5)] + [
        {"source": "p0", "target": "p2", "type": "REFERENCES"}
    ]
    graph = tmp_path / "graph.json"
    graph.write_text(json.dumps({"edges": edges}))
    done = run("graph-rag/scripts/graph_walk.py", str(graph), "--seed", "p0=1", "--steps", "2")
    assert done.returncode == 0, done.stderr
    ranked = json.loads(done.stdout)
    nodes = [row["node"] for row in ranked]
    assert set(nodes) == {"p1", "p2", "p3"}  # p4 and p5 are more than two hops away
    assert nodes[-1] == "p3"
    assert ranked[0]["path"][0] == "p0" and len(ranked[0]["path"]) == 3


def test_the_ablation_reports_wins_against_the_equal_budget_baseline(tmp_path: Path) -> None:
    questions = [
        {
            "id": "two-hop",
            "shape": "multi-hop",
            "query": "?",
            "evidence": [{"terms": ["deck template"]}, {"terms": ["Montserrat"]}],
        },
        {"id": "absent", "shape": "unanswerable", "query": "?", "answerable": False},
    ]
    deck = {"text": "The deck template follows the guide.", "sources": ["a.md"]}
    runs = {
        "semantic_wide": {
            "two-hop": [deck, {"text": "More.", "sources": ["a.md"]}],
            "absent": [deck],
        },
        "graph": {
            "two-hop": [deck, {"text": "Use Montserrat.", "sources": ["b.md"], "expansion": True}],
            "absent": [],
        },
    }
    (tmp_path / "q.json").write_text(json.dumps(questions))
    (tmp_path / "r.json").write_text(json.dumps(runs))
    done = run(
        "graph-rag/scripts/retrieval_ablation.py",
        str(tmp_path / "q.json"),
        str(tmp_path / "r.json"),
        "--baseline",
        "semantic_wide",
    )
    assert done.returncode == 0, done.stderr
    report = json.loads(done.stdout)
    assert report["comparisons"] == [
        {
            "candidate": "graph",
            "baseline": "semantic_wide",
            "wins": ["two-hop"],
            "losses": [],
            "sign_test_p": 1.0,
        }
    ]
    graph = report["arms"]["graph"]
    assert graph["by_shape"]["multi-hop"]["support_recall"] == 1.0
    assert graph["all"]["expansion_precision"] == 1.0
    assert graph["all"]["mean_passages_when_unanswerable"] == 0.0
    assert report["arms"]["semantic_wide"]["all"]["support_recall"] == 0.5


def test_label_scoring_counts_confusions_and_missing_predictions(tmp_path: Path) -> None:
    gold = [("1", "a"), ("2", "a"), ("3", "b"), ("4", "none")]
    predicted = [("1", "a"), ("2", "b"), ("4", "a")]
    for name, rows in (("gold", gold), ("predicted", predicted)):
        (tmp_path / f"{name}.jsonl").write_text(
            "\n".join(json.dumps({"id": i, "label": label}) for i, label in rows)
        )
    done = run(
        "taxonomy-classification/scripts/score_labels.py",
        str(tmp_path / "gold.jsonl"),
        str(tmp_path / "predicted.jsonl"),
        "--json",
    )
    assert done.returncode == 0, done.stderr
    report = json.loads(done.stdout)
    assert report["items"] == 4 and report["unclassified"] == 1
    assert report["exact_match"] == 0.25
    assert report["per_label"]["a"]["precision"] == 0.5
    assert {"gold": "a", "predicted": "b", "count": 1} in report["confusions"]
    assert report["gold_none"] == 1 and report["predicted_none"] == 0


def test_the_skos_example_in_the_reference_is_valid_turtle_the_checker_accepts() -> None:
    rdflib = pytest.importorskip("rdflib")
    import importlib.util
    import re

    spec = importlib.util.spec_from_file_location(
        "skos_check", PACKS / "taxonomy-design/scripts/skos_check.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    reference = (PACKS / "taxonomy-design/references/skos.md").read_text()
    turtle = re.search(r"```turtle\n(@prefix skos.*?)```", reference, re.S)
    assert turtle
    graph = rdflib.Graph().parse(data=turtle.group(1), format="turtle")
    assert module.check(graph) == []
    broken = turtle.group(1) + (
        'ex:c-0200 a skos:Concept ; skos:inScheme ex: ; skos:prefLabel "RFP responses"@en ;'
        ' skos:definition "x"@en ; skos:broader ex:c-0300 .\n'
        'ex:c-0300 a skos:Concept ; skos:inScheme ex: ; skos:prefLabel "Loop"@en ;'
        ' skos:definition "x"@en ; skos:broader ex:c-0200 .\n'
    )
    rules = {i["rule"] for i in module.check(rdflib.Graph().parse(data=broken, format="turtle"))}
    assert {"duplicate-prefLabel", "broader-cycle"} <= rules
