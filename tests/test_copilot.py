"""The opt-in is portable, previewable, and independent of machine-installed agents."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from repo_template.cli import main
from repo_template.copilot import ASSETS, SERVERS, Copilot
from repo_template.mcp import claude_entry, digest, load_mcp_servers
from repo_template.mcp_project import plan_project_mcp
from repo_template.scaffold import read_manifest

ROOT = Path(__file__).resolve().parents[1]


def snapshot(root: Path) -> dict[str, bytes]:
    return {
        str(p.relative_to(root)): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and ".git" not in p.parts
    }


def new(parent: Path, *flags: str) -> Path:
    assert main(["new", "example", "--parent", str(parent), "--no-git", "--no-lock", *flags]) == 0
    return parent / "example"


def run(command: str, root: Path, *flags: str) -> int:
    return main([command, str(root), "--no-lock", "--no-hooks", *flags])


def test_legacy_and_plain_paths_are_unchanged(tmp_path: Path) -> None:
    root = new(tmp_path)
    assert "copilot" not in read_manifest(root)
    assert not (root / ".github/skills").exists()
    assert not (root / "docs/agents/copilot.md").exists()
    assert "copilot" not in (root / ".vscode/extensions.json").read_text().lower()
    before = snapshot(root)
    assert run("update", root, "--no-input") == run("check", root) == 0
    assert snapshot(root) == before
    assert run("update", root, "--copilot-mcp", "github") == 1
    assert snapshot(root) == before


def test_clean_clone_contains_catalog_files_and_notices(tmp_path: Path) -> None:
    root = new(tmp_path, "--add-copilot")
    for args in (
        ["init", "-q"],
        ["add", "."],
        [
            "-c",
            "user.email=test@example.org",
            "-c",
            "user.name=Test",
            "-c",
            "core.hooksPath=/dev/null",
            "commit",
            "-qm",
            "fixture",
        ],
    ):
        subprocess.run(["git", *args], cwd=root, check=True)
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", str(root), str(clone)], check=True)
    assert run("check", clone) == 0
    assert (clone / "CLAUDE.md").read_text().strip() == "@AGENTS.md"
    assert "docs/agents/copilot.md" in (clone / "README.md").read_text()
    assert not (clone / ".mcp.json").exists()
    assert read_manifest(clone)["copilot"] == {"servers": []}
    skills = clone / ".github/skills"
    assert sorted(p.name for p in skills.iterdir() if p.is_dir()) == [
        "code-review",
        "diagnosing-bugs",
        "tdd",
    ]
    for folder in (path for path in skills.iterdir() if path.is_dir()):
        assert snapshot(folder) == snapshot(ROOT / ".agents/skills" / folder.name)
        assert all(not path.is_symlink() for path in folder.rglob("*"))
    assert (skills / "LICENSE-mattpocock.txt").read_bytes() == (
        ROOT / ".agents/licenses/mattpocock_skills__LICENSE.txt"
    ).read_bytes()
    assert (skills / "LICENSE-repo-template.txt").read_bytes() == (ROOT / "LICENSE").read_bytes()
    assert (clone / "docs/agents/copilot.md").read_bytes() == (ASSETS / "copilot.md").read_bytes()


def test_adoption_preview_preservation_and_repeat(tmp_path: Path) -> None:
    root = new(tmp_path)
    guide = root / "AGENTS.md"
    guide.write_text("Existing project instructions\n")
    extensions = root / ".vscode/extensions.json"
    extensions.write_text('{"recommendations":["team.python"]}')
    before = snapshot(root)
    assert run("check", root, "--add-copilot") == 1
    assert snapshot(root) == before
    assert run("update", root, "--add-copilot", "--no-input") == 0
    assert run("check", root) == 0
    assert guide.read_text() == "Existing project instructions\n"
    assert {"team.python", "GitHub.copilot-chat"} <= set(
        json.loads(extensions.read_text())["recommendations"]
    )
    skill = root / ".github/skills/tdd/SKILL.md"
    skill.write_text("Team TDD workflow\n")
    assert run("update", root, "--no-input") == 2
    assert skill.read_text() == "Team TDD workflow\n"


@pytest.mark.parametrize("profile", ["packs-only", "personal"])
def test_incompatible_recorded_profile_is_preserved(tmp_path: Path, profile: str) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    manifest = ".repo-template.json" if profile == "packs-only" else ".git/repo-template.json"
    path = tmp_path / manifest
    path.write_text(json.dumps({"schema": 1, "profile": profile, "template_version": "0.7.0"}))
    original = path.read_bytes()
    before = snapshot(tmp_path)
    assert run("update", tmp_path, "--add-copilot", "--no-input") == 1
    assert path.read_bytes() == original
    assert snapshot(tmp_path) == before


def test_publish_and_remove_servers(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GITHUB_PERSONAL_ACCESS_TOKEN", "private-fixture-value")
    root = new(tmp_path, "--add-copilot", "--copilot-mcp", "github")
    registry = load_mcp_servers(ROOT / ".agents")
    path = root / ".mcp.json"
    data = json.loads(path.read_text())
    assert data["mcpServers"]["github"]["url"] == registry["github"].url
    assert "private-fixture-value" not in path.read_text()
    assert "${GITHUB_PERSONAL_ACCESS_TOKEN}" in path.read_text()
    assert run("check", root) == 0
    before = snapshot(root)
    assert run("check", root, "--copilot-mcp", "microsoft-learn") == 1
    assert snapshot(root) == before
    assert run("update", root, "--copilot-mcp", "microsoft-learn") == 0
    assert run("update", root, "--copilot-mcp", "azure-devops") == 0
    assert json.loads(path.read_text())["mcpServers"] == SERVERS
    assert run("update", root, "--remove-copilot-mcp", "azure-devops") == 0
    assert SERVERS["microsoft-learn"]["url"] == registry["microsoft-learn"].url
    assert run("update", root, "--remove-copilot-mcp", "github") == 0
    assert run("update", root, "--remove-copilot-mcp", "microsoft-learn") == 0
    assert run("check", root) == 0
    assert not path.exists()
    assert read_manifest(root)["copilot"] == {"servers": []}


def test_foreign_entries_and_project_owned_files(tmp_path: Path) -> None:
    root = new(tmp_path)
    path = root / ".mcp.json"
    path.write_text(
        json.dumps(
            {
                "mcpServers": {
                    "team-docs": {"url": "https://example.org/mcp"},
                    "github": SERVERS["github"],
                }
            }
        )
    )
    before = path.read_bytes()
    assert run("update", root, "--add-copilot", "--copilot-mcp", "github") == 0
    assert "mcp_servers" not in read_manifest(root)
    assert run("update", root, "--remove-copilot-mcp", "github") == 0
    assert path.read_bytes() == before
    manifest = read_manifest(root)
    manifest["project_owned"] = [".mcp.json"]
    (root / ".repo-template.json").write_text(json.dumps(manifest))
    assert run("update", root, "--copilot-mcp", "microsoft-learn") == 1
    assert path.read_bytes() == before


@pytest.mark.parametrize(
    "entries",
    [
        "invalid",
        '{"mcpServers":[]}',
        json.dumps({"mcpServers": {"github": {**SERVERS["github"], "tools": ["*"]}}}),
        json.dumps({"mcpServers": {"microsoft-learn": {"url": "https://different.example"}}}),
    ],
)
def test_incompatible_workspace_configuration_fails_before_writes(
    tmp_path: Path, entries: str
) -> None:
    root = new(tmp_path)
    (root / ".mcp.json").write_text(entries)
    before = snapshot(root)
    assert run("update", root, "--add-copilot", "--copilot-mcp", "github") == 1
    assert snapshot(root) == before


def test_pack_overlap_and_client_only_restrictions(tmp_path: Path) -> None:
    server = load_mcp_servers(ROOT / ".agents")["github"]
    entry = claude_entry(server, "")
    (tmp_path / ".mcp.json").write_text(json.dumps({"mcpServers": {"github": entry}}))
    plan = plan_project_mcp(
        tmp_path,
        {"github": server},
        {"mcp_servers": {"github": digest(entry)}},
        owned=set(),
        removals=True,
        copilot=Copilot(("github",)),
    )
    assert plan.claude == {"mcpServers": {"github": SERVERS["github"]}}
    (tmp_path / ".mcp.json").write_text(json.dumps(plan.claude))
    restricted = load_mcp_servers(ROOT / ".agents")["fastmcp-docs"]
    with pytest.raises(ValueError, match="Claude-only"):
        plan_project_mcp(
            tmp_path,
            {restricted.name: restricted},
            {},
            owned=set(),
            removals=True,
            copilot=Copilot(("github",)),
        )


def test_symlinked_skill_folder_preserved(tmp_path: Path) -> None:
    root = new(tmp_path)
    external = tmp_path / "external"
    external.mkdir()
    (root / ".github/skills").symlink_to(external, target_is_directory=True)
    assert run("update", root, "--add-copilot") == 1
    assert not list(external.iterdir())
    assert "copilot" not in read_manifest(root)


def test_catalog_reports_copilot_only_for_enabled_repo(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = new(tmp_path)
    args = [
        "globals",
        "--list",
        "packs",
        "--repo",
        str(root),
        "--json",
        "--standards-root",
        str(ROOT),
    ]
    capsys.readouterr()
    assert main(args) == 0
    assert "copilot" not in json.loads(capsys.readouterr().out)
    assert run("update", root, "--add-copilot", "--copilot-mcp", "github") == 0
    capsys.readouterr()
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["copilot"] == {
        "available_servers": ["azure-devops", "github", "microsoft-learn"],
        "servers": ["github"],
    }


def test_copilot_machine_preview_apply_and_preserve(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("COPILOT_HOME", raising=False)
    args = ["globals", "--machine-profile", "copilot-azure-devops", "--standards-root", str(ROOT)]
    assert main([*args, "--check"]) == 1
    assert not home.exists()
    directory = home / ".copilot"
    directory.mkdir(parents=True)
    path = directory / "mcp-config.json"
    original = '{"favorite":1,"mcpServers":{"team":{"url":"https://example.org"}}}'
    path.write_text(original)
    assert main(args) == 0
    assert main([*args, "--check"]) == 0
    skills = directory / "skills"
    assert {p.name for p in skills.iterdir()} == {
        "azure-boards",
        "azure-repos-review",
        "azure-pipelines-triage",
        "copilot-workspace",
        "repo-template",
        "code-review",
        "diagnosing-bugs",
        "tdd",
    }
    assert all((p / "SKILL.md").is_file() for p in skills.iterdir())
    assert sorted(p.name for p in home.iterdir()) == [".copilot", ".repo-template"]
    assert next((home / ".repo-template/backups").rglob("mcp-config.json")).read_text() == original
    data = json.loads(path.read_text())
    assert data["favorite"] == 1
    servers = data["mcpServers"]
    assert set(servers) == {"azure-devops", "microsoft-learn", "team"}
    assert servers["azure-devops"]["headers"] == {"X-MCP-Readonly": "true"}
    assert servers["azure-devops"]["url"] == "https://mcp.dev.azure.com/"
    servers["azure-devops"]["url"] = "https://internal.example"
    changed = json.dumps(data)
    path.write_text(changed)
    (skills / "azure-boards").unlink()
    (skills / "azure-boards").mkdir()
    assert main(args) == 2
    assert path.read_text() == changed and not (skills / "azure-boards").is_symlink()

    del servers["microsoft-learn"]
    path.write_text(json.dumps(data))
    assert main(args) == 2
    assert "microsoft-learn" not in json.loads(path.read_text())["mcpServers"]


def test_invalid_personal_copilot_config_fails_before_skills(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    directory = tmp_path / "custom-copilot"
    monkeypatch.setenv("COPILOT_HOME", str(directory))
    directory.mkdir()
    config = directory / "mcp-config.json"
    config.write_text('{"mcpServers":[]}')
    args = ["globals", "--machine-profile", "copilot-azure-devops", "--standards-root", str(ROOT)]
    assert main(args) == 1
    assert config.read_text() == '{"mcpServers":[]}' and not (directory / "skills").exists()


def test_saved_copilot_profile_updates_managed_skills_and_servers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from repo_template.standards import sync_globals

    home = tmp_path / "home"
    record = home / ".repo-template/machine-profile"
    record.parent.mkdir(parents=True)
    record.write_text("copilot-azure-devops\n")
    monkeypatch.setenv("COPILOT_HOME", str(tmp_path / "other-user"))
    assert not sync_globals(ROOT, home=home).errors
    directory = home / ".copilot"
    skills = directory / "skills"
    # Shift the distribution and drop a pack member and an MCP server.
    mirror = tmp_path / "mirror"
    agents = mirror / ".agents"
    for link in skills.iterdir():
        if link.name != "azure-boards":
            target = agents / link.resolve().relative_to(ROOT / ".agents")
            target.mkdir(parents=True)
            (target / "SKILL.md").write_text((link / "SKILL.md").read_text())
    (agents / "claude-settings.json").write_text("{}")
    pack = {"skills": ["azure-repos-review", "copilot-workspace", "azure-pipelines-triage"]}
    (agents / "skill-packs.json").write_text(json.dumps({"azure-devops": pack}))
    catalog = json.loads((ROOT / ".agents/mcp-servers.json").read_text())
    catalog["servers"] = {"azure-devops": catalog["servers"]["azure-devops"]}
    (agents / "mcp-servers.json").write_text(json.dumps(catalog))
    foreign = skills / "azure-repos-review"
    foreign.unlink()
    foreign.symlink_to(tmp_path / "personal")
    preview = sync_globals(mirror, home=home, check=True)
    assert preview.updated and preview.removed and preview.preserved
    assert (skills / "azure-boards").is_symlink()
    applied = sync_globals(mirror, home=home)
    assert applied.updated == preview.updated and applied.removed == preview.removed
    assert foreign.readlink() == tmp_path / "personal"
    assert not (skills / "azure-boards").is_symlink()
    assert (skills / "tdd").resolve() == agents / "skills/tdd"
    assert set(json.loads((directory / "mcp-config.json").read_text())["mcpServers"]) == {
        "azure-devops"
    }
    assert not (tmp_path / "other-user").exists()
