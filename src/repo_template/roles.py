"""Read-only composition of professional roles from a local standards catalog."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

from repo_template.resolve import visible
from repo_template.selection import Selection, require_skills
from repo_template.standards import exclusion_conflicts, load_skill_packs


@dataclass(frozen=True)
class Role:
    description: str
    members: Selection


ROLE_CATALOG = "professional-roles.json"


def _unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"duplicate key {name!r}")
        result[name] = value
    return result


def _skill_origins(
    agents: Path, packs: dict[str, list[str]], choices: dict[str, Selection]
) -> dict[str, list[str]]:
    origins: dict[str, set[str]] = defaultdict(set)
    pack_sources: dict[str, list[str]] = defaultdict(list)
    for source, choice in choices.items():
        try:
            require_skills(choice.skills, agents)
            for skill in choice.skills:
                origins[skill].add(f"explicit skill:{skill}" if source == "explicit" else source)
            for pack in choice.packs:
                if pack not in packs:
                    raise ValueError(f"unknown pack {pack!r}")
                pack_sources[pack].append(source)
                label = (
                    f"explicit pack:{pack}" if source == "explicit" else f"{source} / pack:{pack}"
                )
                require_skills(packs[pack], agents)
                for skill in packs[pack]:
                    origins[skill].add(label)
        except ValueError as exc:
            raise ValueError(f"{source}: {exc}") from exc
    conflicts = exclusion_conflicts(list(pack_sources), list(origins), agents)
    if conflicts:
        supplied = [
            f"{kind}:{name} from {', '.join(sorted(sources))}"
            for kind, members in (("pack", pack_sources), ("skill", origins))
            for name, sources in sorted(members.items())
        ]
        raise ValueError("; ".join([*conflicts, *supplied]))
    return {skill: sorted(labels) for skill, labels in sorted(origins.items())}


def load_roles(agents: Path, packs: dict[str, list[str]]) -> dict[str, Role]:
    path = agents / ROLE_CATALOG
    try:
        definitions = json.loads(path.read_text(), object_pairs_hook=_unique_fields)
        if not isinstance(definitions, dict):
            raise ValueError("expected an object keyed by role ID")
        roles = {}
        for name, definition in definitions.items():
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
                raise ValueError(f"invalid role ID {name!r}")
            if not isinstance(definition, dict):
                raise ValueError(f"role:{name}: expected an object")
            extra = definition.keys() - {"description", "skill_packs", "individual_skills"}
            if extra:
                raise ValueError(f"role:{name}: unknown fields {sorted(extra)}")
            description = definition.get("description")
            if not isinstance(description, str) or not description.strip():
                raise ValueError(f"role:{name}: expected a description")
            try:
                members = Selection.from_manifest(definition)
            except ValueError as exc:
                raise ValueError(f"role:{name}: {exc}") from exc
            _skill_origins(agents, packs, {f"role:{name}": members})
            roles[name] = Role(description, members)
        return roles
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def show_roles(
    agents: Path,
    requested: list[str],
    explicit: Selection,
    *,
    json_output: bool,
    profile: str,
) -> None:
    path = agents / ROLE_CATALOG
    packs = load_skill_packs(agents)
    roles = load_roles(agents, packs)
    selected = sorted(set(requested))
    choices = {"explicit": explicit}
    for name in selected:
        if name not in roles:
            raise ValueError(f"unknown professional role {name!r}; see globals --list roles")
        choices[f"role:{name}"] = roles[name].members
    skills = _skill_origins(agents, packs, choices)
    clients = ["copilot"] if profile == "copilot-azure-devops" else ["claude", "codex"]
    if json_output:
        print(
            json.dumps(
                {
                    "catalog": str(path),
                    "profile": profile,
                    "clients": clients,
                    "roles": {name: asdict(role) for name, role in roles.items()},
                    "requested_roles": selected,
                    "skills": skills,
                },
                indent=2,
                sort_keys=True,
            )
        )
        return
    print(visible(f"Role preview for {profile} ({path})"))
    print(f"Project skill clients: {', '.join(clients)}. Role contributions are skills only.")
    for name in selected or sorted(roles):
        role = roles[name]
        print(visible(f"role:{name} — {role.description}"))
        members = [
            *(f"pack:{p}" for p in role.members.packs),
            *(f"skill:{s}" for s in role.members.skills),
        ]
        print(visible("    " + (", ".join(members) or "No required project skills.")))
    for skill, labels in skills.items():
        print(visible(f"skill:{skill} <- {', '.join(labels)}"))
