from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

from repo_template import __version__, catalog_view
from repo_template.catalog import catalog_document
from repo_template.copilot import SERVERS as COPILOT_SERVERS
from repo_template.copilot import Copilot
from repo_template.development import check_development
from repo_template.maintenance import (
    CachedGitHub,
    CachedRegistry,
    CheckCache,
    check_dependencies,
    freshness_warning,
    inspect_reference,
    inventory,
    read_json,
)
from repo_template.mcp import MCP_SERVERS_NAME, load_mcp_servers
from repo_template.model import Result
from repo_template.pins import HttpRegistry, Registry, check_pins
from repo_template.plugins import reconcile
from repo_template.repository import (
    AGENTS_DIR,
    SUBPROCESS,
    azure_baseline,
    create_repository,
    project_catalog,
    update_repository,
)
from repo_template.resolve import TerminalPrompt, resolve_conflicts, visible
from repo_template.roles import show_roles
from repo_template.scaffold import (
    manifest_version,
    normalize_project_name,
    preflight,
    read_manifest,
)
from repo_template.selection import Selection
from repo_template.standards import (
    MACHINE_PROFILES,
    find_standards_root,
    installed_root,
    machine_profile,
    sync_globals,
)
from repo_template.tools import check_machine_tools, load_machine_tools
from repo_template.upstream import (
    GhApi,
    HeadScanner,
    NetworkError,
    clean,
    upgrade,
    upstream_report,
)


def _python_version(value: str) -> str:
    if not re.fullmatch(r"3\.\d+", value):
        raise argparse.ArgumentTypeError("use a major.minor version such as 3.12")
    return value


class _Version(argparse.Action):
    """Prints the version line as it is: argparse's own would rewrap a long checkout path."""

    def __init__(self, option_strings: list[str], dest: str, **kwargs: object) -> None:
        super().__init__(option_strings, dest, nargs=0, help=str(kwargs.get("help", "")))

    def __call__(self, parser: argparse.ArgumentParser, *_: object) -> None:
        root = installed_root()
        print(f"repo-template {__version__}" + (f" ({root})" if root else ""))
        parser.exit()


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo-template",
        description="Create, update, and validate standardized repositories.",
    )
    parser.add_argument(
        "--version",
        action=_Version,
        help="show the version, and the standards repository this CLI runs from",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    create = subparsers.add_parser("new", help="create a new standardized repository")
    create.add_argument("name", help="repository name")
    create.add_argument(
        "--parent",
        type=Path,
        default=Path.cwd(),
        help="parent directory (default: current directory)",
    )
    create.add_argument("--description", help="one-line project description")
    create.add_argument(
        "--python", type=_python_version, default="3.12", help="Python version (default: 3.12)"
    )
    create.add_argument("--no-git", action="store_true", help="do not initialize Git")
    create.add_argument("--no-lock", action="store_true", help="do not create uv.lock")
    create.add_argument(
        "--pack",
        action="append",
        default=[],
        metavar="NAME",
        help="link a skill pack from the standards catalog into the repository",
    )

    update = subparsers.add_parser("update", help="add missing standards safely")
    update.add_argument(
        "path",
        type=Path,
        nargs="?",
        default=Path.cwd(),
        help="the repository (default: the current directory)",
    )
    update.add_argument(
        "--no-hooks", action="store_true", help="do not configure the repository hook path"
    )
    update.add_argument("--no-lock", action="store_true", help="do not create or refresh uv.lock")
    update.add_argument(
        "--pack",
        action="append",
        default=[],
        metavar="NAME",
        help="add a skill pack to the repository's manifest and link it",
    )
    update.add_argument(
        "--no-input",
        action="store_true",
        help="list files that differ from the baseline instead of asking about each one",
    )
    update.add_argument(
        "--packs-only",
        action="store_true",
        help="adopt a repository for its skill packs (and their MCP servers) alone: no baseline "
        "files, hook path or lockfile; recorded, so later runs need no flag",
    )
    update.add_argument(
        "--personal",
        action="store_true",
        help="adopt a repository you don't manage for your own skill packs: nothing anyone else "
        "sees changes (the record is in .git, the links in .git/info/exclude, the MCP servers "
        "in Claude Code's local scope); recorded, so later runs need no flag",
    )

    check = subparsers.add_parser(
        "check", help="report what update would change, without writing anything"
    )
    check.add_argument(
        "paths",
        type=Path,
        nargs="*",
        metavar="path",
        help="repositories to check (default: the current directory); with several, one "
        "summary line each",
    )
    check.add_argument("--no-hooks", action="store_true", help="ignore the Git hook path")
    check.add_argument("--no-lock", action="store_true", help="ignore uv.lock")
    check.add_argument(
        "--pack",
        action="append",
        default=[],
        metavar="NAME",
        help="plan as if this skill pack were added (as update --pack would)",
    )
    check.add_argument(
        "--packs-only",
        action="store_true",
        help="plan a packs-only adoption (as update --packs-only would)",
    )
    check.add_argument(
        "--personal",
        action="store_true",
        help="plan a personal adoption (as update --personal would)",
    )

    for command in (create, update, check):
        command.add_argument(
            "--hosting",
            choices=("github", "azure-devops"),
            help="select the repository host (default: recorded host, then machine profile)",
        )

        command.add_argument(
            "--add-copilot",
            action="store_true",
            help="enable shared GitHub Copilot skills and onboarding for VS Code (full profile)",
        )
        command.add_argument(
            "--copilot-mcp",
            action="append",
            default=[],
            choices=sorted(COPILOT_SERVERS),
            help="publish a reviewed read-only MCP server for a Copilot-enabled repository",
        )
        command.add_argument(
            "--skill",
            action="append",
            default=[],
            metavar="NAME",
            help="add an individual catalog skill without its whole pack or pack MCP servers",
        )
    for command in (update, check):
        command.add_argument(
            "--remove-copilot-mcp",
            action="append",
            default=[],
            choices=sorted(COPILOT_SERVERS),
            help="withdraw a published Copilot MCP server selection",
        )
        command.add_argument(
            "--remove-pack",
            action="append",
            default=[],
            metavar="NAME",
            help="remove an explicitly selected pack",
        )
        command.add_argument(
            "--remove-skill",
            action="append",
            default=[],
            metavar="NAME",
            help="remove an individual selection; selected packs still supply it",
        )
    update.add_argument(
        "--select",
        action="store_true",
        help="interactively select packs/skills, preview changes, then confirm",
    )

    globals_parser = subparsers.add_parser(
        "globals", help="install the selected machine profile from the standards catalog"
    )
    globals_parser.add_argument(
        "--standards-root",
        type=Path,
        help="the standards repository (default: $AI_DEV_STANDARDS, else the checkout this CLI "
        "is installed from)",
    )
    globals_parser.add_argument(
        "--machine-profile",
        choices=MACHINE_PROFILES,
        help="preview or apply this machine setup (default: the choice saved by setup-machine.sh)",
    )
    mode = globals_parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--list",
        nargs="?",
        const="all",
        choices=("all", "packs", "skills", "roles"),
        help="list the local catalog without changing the machine",
    )
    globals_parser.add_argument(
        "--role",
        action="append",
        default=[],
        metavar="ID",
        help="with --list roles: preview a professional role; repeat to compose roles",
    )
    globals_parser.add_argument("--json", action="store_true", help="emit machine-readable output")
    globals_parser.add_argument(
        "--plugin",
        action="append",
        default=[],
        metavar="CLIENT:ID",
        help="explicitly select a native plugin for codex or claude",
    )
    globals_parser.add_argument("--remove-plugin", action="append", default=[], metavar="CLIENT:ID")
    globals_parser.add_argument(
        "--allow-mcp",
        "--allow-write-mcp",
        dest="allow_write_mcp",
        action="append",
        default=[],
        metavar="NAME",
        help="activate an optional MCP server or write-capable plugin on this machine",
    )
    globals_parser.add_argument(
        "--revoke-mcp",
        "--revoke-write-mcp",
        dest="revoke_write_mcp",
        action="append",
        default=[],
        metavar="NAME",
        help="withdraw that activation",
    )
    globals_parser.add_argument(
        "--source",
        action="append",
        default=[],
        help="upstream source identity; repeat to select several",
    )
    globals_parser.add_argument("--force", action="store_true", help="inspect even fresh sources")
    globals_parser.add_argument(
        "--max-age-hours",
        type=float,
        default=24,
        help="successful-check freshness threshold (default: 24)",
    )
    globals_parser.add_argument("--dry-run", action="store_true", help="evaluate without applying")
    globals_parser.add_argument(
        "--auto", action="store_true", help="apply only updates admitted by the unattended policy"
    )
    globals_parser.add_argument(
        "--catalog-only",
        action="store_true",
        help="upgrade the catalog without changing this machine",
    )
    globals_parser.add_argument(
        "--repo", type=Path, help="with --list: show selections recorded for this repository"
    )
    mode.add_argument("--check", action="store_true", help="report changes without applying them")
    mode.add_argument(
        "--upstream",
        action="store_true",
        help="compare the vendored skills, license texts and MCP pins with upstream (GitHub, npm "
        "and PyPI; read-only)",
    )
    mode.add_argument(
        "--upgrade",
        action="store_true",
        help="vendor skills from upstream, each verified, scanned and shown before it goes live: "
        "the SKILLs named, or every changed one; a name that is an MCP server (or mcp:NAME) "
        "re-pins it to its newest release at least 1 day old",
    )
    globals_parser.add_argument(
        "skills",
        nargs="*",
        metavar="SKILL",
        help="with --upgrade: a vendored skill, or owner/repo@skill-or-path[#ref] to add one",
    )
    globals_parser.add_argument(
        "--no-input",
        action="store_true",
        help="with --upgrade: apply only the named skills, and only with a clean scan",
    )
    globals_parser.add_argument(
        "--allow-findings",
        metavar="REASON",
        help="with --upgrade: apply despite critical or high findings beyond a skill's reviewed "
        "allowance, recording REASON (asks for each skill)",
    )
    return parser


def _print_result(result: Result, *, check: bool = False, preserved: bool = True) -> None:
    verb = "Would create" if check else "Created"
    if result.created:
        print(f"{verb} ({len(result.created)}):")
        for path in result.created:
            print(f"  + {path}")
    verb = "Would update" if check else "Updated"
    if result.updated:
        print(f"{verb} ({len(result.updated)}):")
        for path in result.updated:
            print(f"  ~ {path}")
    verb = "Would remove" if check else "Removed"
    if result.removed:
        print(f"{verb} ({len(result.removed)}):")
        for path in result.removed:
            print(f"  - {path}")
    if result.preserved and preserved:
        print(f"Preserved for manual review ({len(result.preserved)}):")
        for path in result.preserved:
            print(f"  ! {path}")
    if result.notes:
        print(f"Notes ({len(result.notes)}):")
        for note in result.notes:
            print(f"  · {note}")
    if result.errors:
        print(f"Errors ({len(result.errors)}):", file=sys.stderr)
        for error in result.errors:
            print(f"  x {error}", file=sys.stderr)
    if not result.needs_attention:
        print("Standards are current.")


def _new(args: argparse.Namespace) -> int:
    project = normalize_project_name(args.name)
    target = args.parent.expanduser().resolve() / project
    description = args.description or f"{project} project."
    result = create_repository(
        target,
        name=project,
        description=description,
        python_version=args.python,
        git=not args.no_git,
        lock=not args.no_lock,
        packs=args.pack,
        skills=args.skill,
        hosting=args.hosting,
        add_copilot=args.add_copilot,
        copilot_mcp=args.copilot_mcp,
    )
    _print_result(result)
    print(f"\nRepository: {target}")
    return 1 if result.errors else 0


def _interactive(args: argparse.Namespace) -> bool:
    return not args.no_input and sys.stdin.isatty() and sys.stdout.isatty()


def _pick(args: argparse.Namespace) -> bool:
    if not _interactive(args):
        raise ValueError(
            "--select needs a terminal and cannot use --no-input; use --pack/--skill instead"
        )
    if not args.path.is_dir():
        raise ValueError(f"repository directory does not exist: {args.path}")
    manifest = read_manifest(args.path.resolve())
    before = Selection.from_manifest(manifest)
    initial = before.change(args.pack, args.skill, args.remove_pack, args.remove_skill)
    try:
        azure = azure_baseline(manifest, args.hosting, Path.home())
        chosen = catalog_view.choose(
            project_catalog(azure) if azure else AGENTS_DIR, initial, copilot_only=azure
        )
        if chosen is None:
            print("Selection cancelled; nothing changed.")
            return False
        args.pack = sorted(set(chosen.packs) - set(before.packs))
        args.skill = sorted(set(chosen.skills) - set(before.skills))
        args.remove_pack = sorted(set(before.packs) - set(chosen.packs))
        args.remove_skill = sorted(set(before.skills) - set(chosen.skills))
        print(visible("Packs: " + (", ".join(chosen.packs) or "none")))
        print(visible("Individual skills: " + (", ".join(chosen.skills) or "none")))
        preview = update_repository(
            args.path,
            check=True,
            hooks=not args.no_hooks,
            lock=not args.no_lock,
            packs=args.pack,
            skills=args.skill,
            remove_packs=args.remove_pack,
            remove_skills=args.remove_skill,
            packs_only=args.packs_only,
            personal=args.personal,
            hosting=args.hosting,
            add_copilot=args.add_copilot,
            copilot_mcp=args.copilot_mcp,
            remove_copilot_mcp=args.remove_copilot_mcp,
        )
        _print_result(preview, check=True)
        if preview.errors:
            raise ValueError("fix the preview errors before applying this selection")
        if input(
            "Apply this update, including the baseline changes shown above? [y/N] "
        ).strip().lower() in ("y", "yes"):
            return True
    except (EOFError, KeyboardInterrupt):
        print()
    print("Selection cancelled; nothing changed.")
    return False


def _update(args: argparse.Namespace) -> int:
    if args.select and not _pick(args):
        return 0
    hooks, lock = not args.no_hooks, not args.no_lock
    result = update_repository(
        args.path,
        hooks=hooks,
        lock=lock,
        packs=args.pack,
        skills=args.skill,
        remove_packs=args.remove_pack,
        remove_skills=args.remove_skill,
        packs_only=args.packs_only,
        personal=args.personal,
        hosting=args.hosting,
        add_copilot=args.add_copilot,
        copilot_mcp=args.copilot_mcp,
        remove_copilot_mcp=args.remove_copilot_mcp,
    )
    # Only baseline files conflict, so packs-only and personal runs never reach the second pass
    # below (which relies on the recorded profile, not the flags).
    if result.conflicts and _interactive(args):
        _print_result(result, preserved=False)
        print()
        try:
            outcomes = resolve_conflicts(
                result.root, result.conflicts, TerminalPrompt(), SUBPROCESS
            )
        except KeyboardInterrupt:
            print("\nStopped. Decisions made so far are applied; run update again to continue.")
            return 1 if result.errors else 2
        print("\nDecisions:")
        for path, outcome in outcomes:
            print(f"  {path}: {outcome}")
        print()
        first = result
        result = update_repository(args.path, hooks=hooks, lock=lock)
        # A failure in the first pass (say `uv lock`) isn't repeated by the second, which sees
        # pyproject.toml unchanged; it still decides the exit code.
        result.errors[:0] = [error for error in first.errors if error not in result.errors]
    _print_result(result)
    if result.conflicts and not _interactive(args):
        print("Run `repo-template update` in a terminal to compare and decide each file.")
    return _exit_code(result)


def _exit_code(result: Result) -> int:
    """Errors win over preserved files: fix what failed first, then decide what was kept."""
    return 1 if result.errors else (2 if result.preserved else 0)


def _check(args: argparse.Namespace) -> int:
    paths = args.paths or [Path.cwd()]
    if len(paths) == 1:
        result = update_repository(
            paths[0],
            check=True,
            hooks=not args.no_hooks,
            lock=not args.no_lock,
            packs=args.pack,
            skills=args.skill,
            remove_packs=args.remove_pack,
            remove_skills=args.remove_skill,
            packs_only=args.packs_only,
            personal=args.personal,
            hosting=args.hosting,
            add_copilot=args.add_copilot,
            copilot_mcp=args.copilot_mcp,
            remove_copilot_mcp=args.remove_copilot_mcp,
        )
        _print_result(result, check=True)
        return 1 if result.needs_attention else 0
    drifted = 0
    for path in paths:
        try:
            result = update_repository(
                path,
                check=True,
                hooks=not args.no_hooks,
                lock=not args.no_lock,
                packs=args.pack,
                skills=args.skill,
                remove_packs=args.remove_pack,
                remove_skills=args.remove_skill,
                packs_only=args.packs_only,
                personal=args.personal,
                hosting=args.hosting,
                add_copilot=args.add_copilot,
                copilot_mcp=args.copilot_mcp,
                remove_copilot_mcp=args.remove_copilot_mcp,
            )
        except (OSError, ValueError) as exc:
            print(f"{path}: error")
            print(f"repo-template: error: {path}: {exc}", file=sys.stderr)
            drifted += 1
            continue
        version = manifest_version(result.root) or "no manifest"
        print(f"{path}: {_summary(result)} ({version})")
        for error in result.errors:
            print(f"repo-template: error: {path}: {error}", file=sys.stderr)
        drifted += result.needs_attention
    return 1 if drifted else 0


def _summary(result: Result) -> str:
    """One line for a repository's check: what update would do there."""
    if not result.needs_attention:
        return "current"
    counts = [
        (len(result.created), "to create"),
        (len(result.updated), "to update"),
        (len(result.removed), "to remove"),
        (len(result.preserved), "for review"),
        (len(result.errors), "errors"),
    ]
    return ", ".join(f"{count} {label}" for count, label in counts if count)


def _upstream(root: Path, args: argparse.Namespace | None = None) -> int:
    cache = (
        CheckCache(root, force=args.force, max_age_hours=args.max_age_hours, dry_run=args.dry_run)
        if args
        else None
    )
    selected = args.source if args else []
    github: GhApi | CachedGitHub = GhApi()
    raw_registry = HttpRegistry()
    configuration = inventory(root)
    _validate_sources(root, selected)
    if cache:
        github = CachedGitHub(github, cache, configuration)
    registry: Registry = (
        CachedRegistry(raw_registry, cache, configuration) if cache else raw_registry
    )
    try:
        report = (
            upstream_report(root, github, cache=cache, selected=selected)
            if cache
            else upstream_report(root, github)
        )
        # Filtering the transport prevents unselected packages from being contacted.
        if selected:
            registry = _SelectedRegistry(registry, selected)
        check_development(root / ".agents", registry, datetime.now(UTC), report)
        check_dependencies(root, registry, datetime.now(UTC), report)
        if (root / ".agents" / MCP_SERVERS_NAME).is_file():
            servers = load_mcp_servers(root / ".agents")
            check_pins(servers, registry, datetime.now(UTC), report)
        tools = load_machine_tools(root / ".agents")
        if tools:
            if selected:
                tools = {
                    n: t
                    for n, t in tools.items()
                    if t.package in selected or f"{t.registry}:{t.package}" in selected
                }
            check_machine_tools(tools, registry, github, datetime.now(UTC), report)
    except NetworkError as exc:
        print(f"repo-template: error: {exc}", file=sys.stderr)
        return 3
    if cache:
        references = read_json(root / ".agents/skill-sources.json").get("references", {})
        for name, record in references.items():
            if selected and not (
                {name, record.get("source"), f"github:{record.get('source')}"} & set(selected)
            ):
                continue
            try:
                data = cache.inspect(name, record, partial(inspect_reference, record, github))
                report.available[name] = data["available_ref"]
            except (NetworkError, OSError, ValueError) as exc:
                report.errors.append(f"{name}: {clean(str(exc))}")
        report.sources.update(cache.observed)
    # A selection is an omission, not an upstream failure.
    report.errors = [e for e in report.errors if "source not selected" not in e]
    if cache and not selected:
        cache.complete()
    if args and args.json:
        print(json.dumps({"schema": 1, "inventory": configuration, **asdict(report)}, indent=2))
        return report.exit_code
    for title, lines in (
        ("Changed upstream", report.changed),
        ("Needs review", report.review),
        ("New upstream, not vendored", report.new),
        ("Notes", report.notes),
    ):
        if lines:
            print(f"{title} ({len(lines)}):")
            for line in lines:
                print(f"  {clean(line)}")
    for error in report.errors:
        print(f"repo-template: error: {clean(error)}", file=sys.stderr)
    if report.exit_code == 0:
        pins = (
            f" and {len(report.pins)} pins (MCP servers, development, tools)" if report.pins else ""
        )
        print(f"All {len(report.current)} vendored skills{pins} are current.")
    elif len(report.changed) > report.pin_changes:
        print("Run `repo-template globals --upgrade` to review and apply the skills.")
    return report.exit_code


class _SelectedRegistry:
    def __init__(self, registry: Registry, selected: list[str]) -> None:
        self.registry, self.selected = registry, selected

    def releases(self, registry: str, package: str) -> dict[str, datetime]:
        if package not in self.selected and f"{registry}:{package}" not in self.selected:
            raise NetworkError("source not selected")
        return self.registry.releases(registry, package)


def _validate_sources(root: Path, selected: list[str]) -> None:
    if not selected:
        return
    known: set[str] = set()
    for row in inventory(root):
        config = row.get("configuration", {})
        for source in (
            row.get("source"),
            config.get("source"),
            row["name"] if row["type"] == "source" else None,
        ):
            if source:
                known.update((source, f"github:{source}"))
        if row["type"] == "reference":
            known.add(row["name"])
        if package := config.get("package"):
            known.update((package, f"{config.get('registry')}:{package}"))
    for server in load_mcp_servers(root / ".agents").values():
        if server.pin:
            known.update((server.pin.package, f"{server.pin.registry}:{server.pin.package}"))
    # Derived inputs are included even when no vendored skill uses their source.
    from repo_template.catalog import derived_inputs

    for record in read_json(root / ".agents/skill-sources.json").get("local", {}).values():
        for item in derived_inputs(record):
            known.update((item["source"], f"github:{item['source']}"))
    unknown = set(selected) - known
    if unknown:
        raise ValueError("unknown --source: " + ", ".join(sorted(unknown)))


def _upgrade(root: Path, args: argparse.Namespace) -> int:
    _validate_sources(root, args.source)
    cache = CheckCache(
        root, force=args.force, max_age_hours=args.max_age_hours, dry_run=args.dry_run
    )
    configuration = inventory(root)
    if not (args.no_input or args.auto or args.dry_run) and not sys.stdin.isatty():
        print(
            "repo-template: error: --upgrade asks about each skill; run it in a terminal, or "
            "pass --no-input",
            file=sys.stderr,
        )
        return 1
    with HeadScanner(root) as scanner:
        outcome = upgrade(
            root,
            args.skills,
            github=CachedGitHub(GhApi(), cache, configuration),
            scanner=scanner,
            prompt=None if args.no_input or args.auto or args.dry_run else TerminalPrompt(),
            allow_findings=args.allow_findings,
            registry=CachedRegistry(HttpRegistry(), cache, configuration),
            automatic=args.auto,
            dry_run=args.dry_run,
            selected=args.source,
            catalog_only=args.catalog_only,
        )
    if args.json:
        data = asdict(outcome)
        data["result"]["root"] = str(root)
        print(json.dumps({"schema": 1, **data}, indent=2))
        return outcome.exit_code
    if outcome.result.needs_attention:
        _print_result(outcome.result)
    for title, names in (
        ("Refreshed", outcome.applied),
        ("Added", outcome.added),
        ("Removed", outcome.removed),
        ("Re-pinned MCP servers", outcome.repinned),
        ("Left as they are", outcome.undecided),
    ):
        if names:
            print(f"{title} ({len(names)}):")
            for name in names:
                print(f"  {clean(name)}")
    for refusal in outcome.refused:
        print(f"repo-template: refused: {clean(refusal)}", file=sys.stderr)
    if outcome.network:
        print(f"repo-template: error: {clean(outcome.network)}", file=sys.stderr)
    if outcome.changed:
        if outcome.result.errors:
            print("Fix the errors above before committing.")
        print("Review with `git status` and `git diff`, then commit:")
        document = catalog_document(root).name
        print(f"  git add .agents {document} THIRD_PARTY_NOTICES.md CHANGELOG.md .claude/skills")
        print(f"  git commit -m 'Upgrade skills: {', '.join(outcome.changed)}'")
    return outcome.exit_code


def _globals(args: argparse.Namespace) -> int:
    root = find_standards_root(args.standards_root)
    if args.list:
        selection = Selection()
        manifest = {}
        if args.repo is not None:
            if not args.repo.is_dir():
                raise ValueError(f"repository directory does not exist: {args.repo}")
            if args.list == "roles":
                manifest = preflight(args.repo, packs_only=False, add_packs=())
            else:
                manifest = read_manifest(args.repo.resolve())
            selection = Selection.from_manifest(manifest)
        azure = (
            azure_baseline(manifest, None, Path.home())
            if manifest and args.machine_profile is None
            else machine_profile(Path.home(), args.machine_profile) == "copilot-azure-devops"
        )
        if args.list == "roles":
            show_roles(
                root / ".agents",
                args.role,
                selection,
                json_output=args.json,
                profile="copilot-azure-devops" if azure else "claude-codex-github",
            )
            return 0
        catalog_view.show_catalog(
            root / ".agents",
            args.list,
            selection,
            json_output=args.json,
            copilot=Copilot.select(manifest) if args.repo is not None else None,
            copilot_only=azure,
        )
        return 0
    if args.upstream:
        return _upstream(root, args)
    if args.upgrade:
        return _upgrade(root, args)
    if args.plugin or args.remove_plugin or args.allow_write_mcp or args.revoke_write_mcp:
        if machine_profile(Path.home(), args.machine_profile) == "copilot-azure-devops":
            raise ValueError("plugin and write grants configure the Claude/Codex machine profile")
        servers = load_mcp_servers(root / ".agents")
        for name in [*args.allow_write_mcp, *args.revoke_write_mcp]:
            if ":" not in name and (name not in servers or not servers[name].opt_in):
                raise ValueError(f"{name}: not an optional MCP integration")
        result = reconcile(
            root / ".agents",
            Path.home(),
            args.plugin,
            args.remove_plugin,
            check=args.check,
            allow_write=args.allow_write_mcp,
            revoke_write=args.revoke_write_mcp,
        )
        _print_result(result, check=args.check)
        if args.check:
            baseline = sync_globals(root, check=True, profile=args.machine_profile)
            _print_result(baseline, check=True)
            return 1 if result.needs_attention or baseline.needs_attention else 0
        if result.errors:
            return _exit_code(result)
    result = sync_globals(root, check=args.check, profile=args.machine_profile)
    _print_result(result, check=args.check)
    if args.check:
        return 1 if result.needs_attention else 0
    return _exit_code(result)


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args, extra = parser.parse_known_args(argv)
    if (
        extra
        and args.command == "globals"
        and args.upgrade
        and not any(arg.startswith("-") for arg in extra)
    ):
        args.skills += extra  # skill names on both sides of an option
    elif extra:
        parser.error(f"unrecognized arguments: {' '.join(extra)}")
    upgrade_only = args.command == "globals" and (
        args.no_input or args.allow_findings is not None or args.skills
    )
    if upgrade_only and not args.upgrade:
        parser.error("SKILL, --no-input and --allow-findings work only with --upgrade")
    if args.command == "globals":
        if (
            args.plugin or args.remove_plugin or args.allow_write_mcp or args.revoke_write_mcp
        ) and (args.list or args.upstream or args.upgrade):
            parser.error("plugin and write activation options need globals or globals --check")
        if args.machine_profile and (args.upstream or args.upgrade):
            parser.error("--machine-profile works with globals, globals --list or globals --check")
        if args.role and args.list != "roles":
            parser.error("--role works only with --list roles")
        if args.repo is not None and not args.list:
            parser.error("--repo works only with --list")
        if args.json and not (args.list or args.upstream or args.upgrade):
            parser.error("--json works only with --list, --upstream or --upgrade")
        if (args.auto or args.catalog_only) and not args.upgrade:
            parser.error("--auto and --catalog-only work only with --upgrade")
        if (args.source or args.force or args.max_age_hours != 24 or args.dry_run) and not (
            args.upstream or args.upgrade
        ):
            parser.error("source, freshness and dry-run options need --upstream or --upgrade")
    if args.command in {"new", "update", "check"} and AGENTS_DIR.is_dir():
        warning = freshness_warning(AGENTS_DIR.resolve().parent)
        if warning:
            print(f"repo-template: warning: {warning}", file=sys.stderr)
    try:
        if args.command == "new":
            return _new(args)
        if args.command == "update":
            return _update(args)
        if args.command == "check":
            return _check(args)
        if args.command == "globals":
            return _globals(args)
    except (OSError, ValueError) as exc:
        # Exit 2 means "preserved for manual review" (and argparse usage errors), so a runtime
        # failure (unknown pack, unreadable manifest, non-empty target) exits 1.
        print(f"repo-template: error: {exc}", file=sys.stderr)
        return 1
    raise AssertionError("unreachable")


if __name__ == "__main__":
    raise SystemExit(main())
