"""Opt-in, portable GitHub Copilot configuration for full repositories."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from repo_template.mcp import (
    AZURE_DEVOPS_READONLY_HEADERS,
    AZURE_DEVOPS_URL,
    GITHUB_READONLY_URL,
    GITHUB_TOKEN_ENV,
)
from repo_template.model import TemplateFile

ASSETS = Path(__file__).with_name("copilot_assets")
# Positive tool lists for the reviewed remote catalog endpoints. The GitHub
# credential is expanded by the client on the execution host.
SERVERS: dict[str, dict[str, Any]] = {
    "azure-devops": {
        "type": "http",
        "url": AZURE_DEVOPS_URL,
        "headers": AZURE_DEVOPS_READONLY_HEADERS.copy(),
        "tools": [
            "core_list_projects",
            "repo_repository",
            "repo_pull_request",
            "repo_pull_request_thread",
            "repo_file",
            "wit_work_item",
            "wit_query",
            "search_workitem",
            "pipelines_run",
            "pipelines_build",
            "pipelines_build_log",
        ],
    },
    "github": {
        "type": "http",
        "url": GITHUB_READONLY_URL,
        "headers": {"Authorization": f"Bearer ${{{GITHUB_TOKEN_ENV}}}"},
        "tools": ["get_file_contents", "issue_read", "pull_request_read"],
    },
    "microsoft-learn": {
        "type": "http",
        "url": "https://learn.microsoft.com/api/mcp",
        "tools": ["microsoft_docs_search", "microsoft_docs_fetch", "microsoft_code_sample_search"],
    },
}


@dataclass(frozen=True)
class Copilot:
    servers: tuple[str, ...] = ()

    @classmethod
    def select(
        cls,
        manifest: Mapping[str, Any],
        *,
        enable: bool = False,
        add: Sequence[str] = (),
        remove: Sequence[str] = (),
    ) -> Copilot | None:
        config = manifest.get("copilot", {})
        if not isinstance(config, dict) or config.keys() - {"servers"}:
            raise ValueError("invalid copilot configuration in the repository manifest")
        existing = config.get("servers", [])
        if not isinstance(existing, list) or not all(isinstance(s, str) for s in existing):
            raise ValueError("copilot.servers must be a list of server names")
        if not enable and "copilot" not in manifest:
            if add or remove:
                raise ValueError(
                    "enable GitHub Copilot in this repository with --add-copilot first"
                )
            return None
        unknown = (set(existing) | set(add) | set(remove)) - SERVERS.keys()
        if unknown:
            raise ValueError(f"unknown Copilot MCP server: {', '.join(sorted(unknown))}")
        if set(add) & set(remove):
            raise ValueError("cannot add and remove the same Copilot MCP server")
        return cls(tuple(sorted((set(existing) | set(add)) - set(remove))))


def starter_files() -> list[TemplateFile]:
    files = [TemplateFile("docs/agents/copilot.md", (ASSETS / "copilot.md").read_text())]
    for path in sorted((ASSETS / "skills").rglob("*")):
        if path.is_file():
            files.append(
                TemplateFile(f".github/{path.relative_to(ASSETS).as_posix()}", path.read_text())
            )
    return files


def check_destinations(root: Path, *, azure_devops: bool = False) -> None:
    """Keep shared files inside this checkout even if a team links its skills elsewhere."""
    names = [spec.relative_path for spec in starter_files()] + [".vscode/extensions.json"]
    if azure_devops:
        names += [
            "azure-pipelines.yml",
            ".azuredevops/pull_request_template.md",
            ".azuredevops/hooks/pre-commit",
            "docs/agents/azure-devops.md",
        ]
    for name in names:
        dest = root / name
        for path in (dest, *dest.parents):
            if path == root:
                break
            expected_type = path.is_file() if path == dest else path.is_dir()
            if path.is_symlink() or (path.exists() and not expected_type):
                raise ValueError(f"{name}: Copilot destination conflicts with {path}; preserved")
