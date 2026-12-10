"""The Copilot machine and Azure repository profiles meet at the public CLI."""

import json
from pathlib import Path

import pytest

from repo_template.cli import main


def test_saved_mac_profile_creates_an_azure_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    home = tmp_path / "home"
    marker = home / ".repo-template/machine-profile"
    marker.parent.mkdir(parents=True)
    marker.write_text("copilot-azure-devops\n")
    monkeypatch.setenv("HOME", str(home))
    assert main(["new", "service", "--parent", str(tmp_path), "--no-git", "--no-lock"]) == 0
    root = tmp_path / "service"
    assert (root / "azure-pipelines.yml").is_file()
    assert (root / ".azuredevops/pull_request_template.md").is_file()
    assert (root / "tests/test_smoke.py").is_file()
    assert not (root / ".github/workflows").exists()
    assert not (root / ".githooks/pre-push").exists()
    assert not (root / "CLAUDE.md").exists()
    marker.unlink()
    assert main(["check", str(root), "--no-lock"]) == 0
    assert json.loads((root / ".repo-template.json").read_text())["profile"] == "azure-devops"


def test_adopt_populated_workspace_child_and_preserve_local_work(tmp_path, monkeypatch, capsys):
    import subprocess

    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

    root = tmp_path / "work/context-layer"
    root.mkdir(parents=True)
    parent_guide = root.parent / "AGENTS.md"
    parent_guide.write_text("Shared workspace guidance\n")
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("AI_DEV_STANDARDS", str(Path(__file__).resolve().parents[1]))
    git("init", "-qb", "main")
    data = root / "gartner/report.pdf"
    data.parent.mkdir()
    data.write_bytes(b"%PDF\x00\xff")
    pipeline = root / "azure-pipelines.yml"
    pipeline.write_text("extends: {template: org.yml}\n")
    template = root / ".azuredevops/pull_request_template.md"
    template.parent.mkdir()
    template.write_text("Team PR description\n")
    args = [str(root), "--hosting", "azure-devops", "--pack", "retrieval", "--no-lock"]
    assert main(["check", *args]) == 1
    preview = capsys.readouterr().out
    assert "+ .github/skills/hybrid-search" in preview
    assert not (root / ".repo-template.json").exists()
    assert main(["update", *args, "--no-input"]) == 2
    assert pipeline.read_text() == "extends: {template: org.yml}\n"
    assert template.read_text() == "Team PR description\n"
    assert git("config", "--get", "core.hooksPath") == ".azuredevops/hooks"
    assert data.read_bytes() == b"%PDF\x00\xff"
    assert parent_guide.read_text() == "Shared workspace guidance\n"
    assert not git("ls-files")  # even the new baseline has not been staged
    skill = root / ".github/skills/hybrid-search"
    assert (skill / "SKILL.md").is_file()
    assert git("check-ignore", ".github/skills/hybrid-search")
    assert not (root / ".claude").exists()
    assert not (root / ".codex").exists()
    assert main(["update", str(root), "--remove-pack", "retrieval", "--no-input", "--no-lock"]) == 2
    assert not skill.is_symlink()


def test_migrate_recorded_github_host_explicitly(tmp_path, monkeypatch):
    import subprocess

    home = tmp_path / "home"
    marker = home / ".repo-template/machine-profile"
    marker.parent.mkdir(parents=True)
    marker.write_text("copilot-azure-devops\n")
    monkeypatch.setenv("HOME", str(home))
    root = tmp_path / "service"
    assert (
        main(["new", "service", "--parent", str(tmp_path), "--hosting", "github", "--no-lock"]) == 0
    )
    assert main(["check", str(root), "--no-lock"]) == 0
    assert not (root / "azure-pipelines.yml").exists()
    legacy = root / ".githooks/pre-push"
    original = legacy.read_bytes()
    args = [str(root), "--hosting", "azure-devops", "--no-lock", "--copilot-mcp", "azure-devops"]
    assert main(["check", *args]) == 1
    assert not (root / "azure-pipelines.yml").exists()
    assert main(["update", *args, "--no-input"]) == 0
    assert legacy.read_bytes() == original
    assert (
        subprocess.check_output(["git", "-C", root, "config", "core.hooksPath"], text=True).strip()
        == ".azuredevops/hooks"
    )
    assert main(["check", str(root), "--no-lock"]) == 0
    assert "azure-devops" in json.loads((root / ".mcp.json").read_text())["mcpServers"]
    assert (
        main(
            ["update", str(root), "--remove-copilot-mcp", "azure-devops", "--no-lock", "--no-input"]
        )
        == 0
    )
    assert not (root / ".mcp.json").exists()


def test_pipeline_validates_the_selected_python_and_publishes_pytest(tmp_path):
    root = tmp_path / "service"
    assert (
        main(
            [
                "new",
                "service",
                "--parent",
                str(tmp_path),
                "--hosting",
                "azure-devops",
                "--python",
                "3.11",
                "--no-lock",
                "--no-git",
            ]
        )
        == 0
    )
    pipeline = (root / "azure-pipelines.yml").read_text()
    assert "versionSpec: '3.11'" in pipeline
    for command in (
        "uv sync --locked --dev",
        "ruff check .",
        "ruff format --check .",
        "mypy src",
        "pytest --junitxml=test-results/pytest.xml",
        "uv lock --upgrade --dry-run",
    ):
        assert command in pipeline
    assert (
        "PublishTestResults@2" in pipeline
        and "testResultsFiles: test-results/pytest.xml" in pipeline
    )
    assert "condition: succeededOrFailed()" in pipeline
    assert "\npr:" not in pipeline


def test_linked_pipeline_directory_refused_before_adoption(tmp_path):
    root = tmp_path / "service"
    root.mkdir()
    (root / ".azuredevops").symlink_to(tmp_path)
    assert main(["update", str(root), "--hosting", "azure-devops", "--no-lock", "--no-input"]) == 1
    assert not (root / ".repo-template.json").exists()
    assert not (tmp_path / "pull_request_template.md").exists()


@pytest.mark.parametrize("profile", ["personal", "packs-only"])
def test_partial_azure_adoptions_only_expose_the_requested_manifest(tmp_path, monkeypatch, profile):
    import subprocess

    root = tmp_path / "team-repository"
    root.mkdir()

    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

    git("init", "-qb", "main")
    home = tmp_path / "home"
    marker = home / ".repo-template/machine-profile"
    marker.parent.mkdir(parents=True)
    marker.write_text("copilot-azure-devops\n")
    monkeypatch.setenv("HOME", str(home))
    args = [str(root), f"--{profile}", "--skill", "hybrid-search"]
    assert main(["check", *args]) == 1
    assert not git("status", "--porcelain")
    assert main(["update", *args, "--no-input"]) == 0
    marker.unlink()
    assert main(["check", str(root)]) == 0
    manifest = ".git/repo-template.json" if profile == "personal" else ".repo-template.json"
    assert json.loads((root / manifest).read_text())["hosting"] == "azure-devops"
    link = root / ".github/skills/hybrid-search"
    assert (link / "SKILL.md").is_file()
    assert git("status", "--porcelain") == (
        "" if profile == "personal" else "?? .repo-template.json"
    )
    for path in (".claude", ".codex", ".mcp.json", ".gitignore", "azure-pipelines.yml", "uv.lock"):
        assert not (root / path).exists()
    assert main(["update", str(root), "--remove-skill", "hybrid-search", "--no-input"]) == 0
    assert not link.is_symlink()
    assert "Copilot skills" not in (root / ".git/info/exclude").read_text()


def test_migration_preserves_custom_active_git_hooks(tmp_path):
    import subprocess

    root = tmp_path / "service"
    assert (
        main(["new", "service", "--parent", str(tmp_path), "--hosting", "github", "--no-lock"]) == 0
    )
    hook = root / ".githooks/commit-msg"
    hook.write_text("#!/bin/sh\nexit 0\n")
    assert main(["update", str(root), "--hosting", "azure-devops", "--no-input", "--no-lock"]) == 2
    assert (
        subprocess.check_output(["git", "-C", root, "config", "core.hooksPath"], text=True).strip()
        == ".githooks"
    )
    assert hook.is_file()


def test_copilot_catalog_shows_installable_globals_and_supported_pack_tools(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setenv("HOME", str(tmp_path))
    root = Path(__file__).resolve().parents[1]
    args = [
        "globals",
        "--list",
        "--json",
        "--standards-root",
        str(root),
        "--machine-profile",
        "copilot-azure-devops",
    ]
    assert main(args) == 0
    rows = json.loads(capsys.readouterr().out)["entries"]
    globals_shown = {row["name"] for row in rows if row["global_skill"]}
    assert globals_shown == {"repo-template", "code-review", "diagnosing-bugs", "tdd"}
    assert any(row["name"] == "retrieval" for row in rows)
    assert not any(row["mcp"] for row in rows)
