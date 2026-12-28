"""Offline drift checks; executable fixture suites run in their own locked environments."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

import pytest

from repo_template.development import load_development

ROOT = Path(__file__).resolve().parents[1]


def _check_python(root: Path) -> None:
    pins = load_development(root / ".agents")
    projects = {
        "examples/mcp/python": ["python-sdk", "fastmcp"],
        "servers/stagehand-mcp": ["stagehand", "fastmcp"],
        "examples/mcp/langchain": ["langchain", "langgraph", "langchain-azure-ai", "fastmcp"],
        "examples/mcp/legacy-langchain": ["langchain-mcp-adapters"],
    }
    assert {k for k, v in pins.items() if v.registry == "pypi"} == {
        key for group in projects.values() for key in group
    }
    for directory, keys in projects.items():
        path = root / directory
        py = tomllib.loads((path / "pyproject.toml").read_text())
        deps = py["project"]["dependencies"]
        lock = tomllib.loads((path / "uv.lock").read_text())
        locked = {entry["name"]: entry["version"] for entry in lock["package"]}
        assert "exclude-newer" not in py.get("tool", {}).get("uv", {})
        assert "exclude-newer" not in lock.get("options", {})
        for key in keys:
            pin = pins[key]
            extra = {"langchain": "[mcp]", "langchain-azure-ai": "[hosting]"}.get(key, "")
            assert f"{pin.package}{extra}=={pin.version}" in deps, directory
            assert locked[pin.package] == pin.version, directory
        if "langchain-mcp-adapters" in keys:
            assert locked["mcp"].startswith("1.") and f"mcp=={locked['mcp']}" in deps
            assert "fastmcp" not in locked
        else:
            assert locked["mcp"] == locked["mcp-types"] == pins["python-sdk"].version, directory


def test_fixture_direct_dependencies_match_development_baseline() -> None:
    _check_python(ROOT)
    npm = json.loads((ROOT / "examples/mcp/typescript/package.json").read_text())
    packages = json.loads((ROOT / "examples/mcp/typescript/package-lock.json").read_text())[
        "packages"
    ]
    for group in ("dependencies", "devDependencies"):
        assert packages[""][group] == npm[group]
        for name, version in npm[group].items():
            assert packages["node_modules/" + name]["version"] == version
    for pin in load_development(ROOT / ".agents").values():
        if pin.registry == "npm":
            assert (npm["dependencies"] | npm["devDependencies"])[pin.package] == pin.version


def test_one_stale_fastmcp_declaration_cannot_hide_behind_a_current_fixture(tmp_path: Path) -> None:
    import shutil

    for name in ("python", "langchain", "legacy-langchain", "stagehand-mcp"):
        folder = Path("servers" if name == "stagehand-mcp" else "examples/mcp") / name
        (tmp_path / folder).mkdir(parents=True)
        for file in ("uv.lock", "pyproject.toml"):
            shutil.copyfile(ROOT / folder / file, tmp_path / folder / file)
    (tmp_path / ".agents").mkdir()
    shutil.copy(ROOT / ".agents/mcp-development.json", tmp_path / ".agents")
    path = tmp_path / "servers/stagehand-mcp/pyproject.toml"
    path.write_text(re.sub(r"fastmcp==[0-9.]+", "fastmcp==0.0.1", path.read_text()))
    with pytest.raises(AssertionError, match="servers/stagehand-mcp"):
        _check_python(tmp_path)


def test_skills_keep_modern_and_legacy_guidance_separate() -> None:
    dev = ROOT / ".agents/packs/mcp-developer"
    assert "2026-07-28" in (dev / "references/protocol.md").read_text()
    assert "Current version: `2024-11-05`" not in (dev / "references/protocol.md").read_text()
    guide = (dev / "references/typescript-sdk.md").read_text()
    assert "serveStdio" in guide and "legacy only" in guide
    generator = (ROOT / ".agents/packs/python-mcp-server-generator/SKILL.md").read_text()
    assert "skip `uv init`" in generator
    assert "sdk_server.py" in generator
    migration = (ROOT / ".agents/packs/mcp-typescript-sdk-upgrade-to-v2/SKILL.md").read_text()
    assert "@modelcontextprotocol/codemod@2.4.0" in migration
    assert "@modelcontextprotocol/codemod@latest" not in migration
