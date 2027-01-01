# Repository guide

This repository owns the standard used to create and update other repositories.

## Purpose

`repo-template` is the single maintained source for repository engineering defaults and portable
AI-development configuration across machines. Domain terms are defined in `GLOSSARY.md`.

## Release selection

Across all projects, tools and packs, consider supported final releases as soon as published.
This overrides release-age waiting periods in historical plans or imported skill examples.
Retain compatibility bounds, integrity checks, authorization and the 24-hour maintenance cache.
The trusted scanner uses its own committed revision date to reproduce its environment.

## Boundaries

The CLI creates and updates Python/uv repository scaffolding (or, with `--packs-only`, only a
repository's skill packs and their MCP servers; with `--personal`, those for one person, in
a repository whose tracked and visible files it never changes) and installs global symlinks. It
does not create GitHub repositories, commit or push, copy secrets, or overwrite conflicting
project-owned files. Two generated files write to GitHub: the baseline's pre-push hook (after
a push, a read-only `claude -p` fills in the pull request's description, which `gh pr edit`
saves) and `scripts/pr`, which pushes the branch and opens its pull request when someone runs
it. The prepare-commit-msg hook gives `claude -p` the staged diff, without tools, to draft a
commit message. `globals` installs no MCP server on a Claude/Codex machine by default; it
installs the optional ones that machine activated (`--allow-mcp NAME`), through
`claude mcp add-json --scope user` and into `~/.codex/config.toml`, and `update` writes a
repository's pack MCP servers (`.mcp.json`, and an ignored `.codex/config.toml`; for a personal
repository Claude Code's local scope instead of `.mcp.json`, plus `.git/repo-template.json` and a
block in `.git/info/exclude`; an optional pack server this machine is granted goes only to the
local scope and the ignored Codex file).
`globals --upstream` (read-only: GitHub, npm and PyPI) and `globals --upgrade` (skills, and MCP
server re-pins) use the network; `--upgrade` records the files it vendors (skills and license
copies) with `git add -N` and leaves committing to you. Explicit `globals --plugin` selection
also uses native clients and the network. Optional writes need a machine-local capability grant;
pack selection never enables them. The maintenance workflow alone publishes and merges eligible
tested PRs through a scoped App. For freshness, admission, providers and automation activation,
read [docs/maintenance.md](docs/maintenance.md).

Machine setup records either `claude-codex-github` or `copilot-azure-devops` in
`~/.repo-template/machine-profile`. Copilot setup accepts an organization-supplied standards
folder or an explicit internal mirror. Its globals link personal skills and merge read-only
servers into Copilot's native `mcp-config.json`. Azure Repos application checkouts need no
repository adoption for this machine setup. A full project created or adopted with
`--hosting azure-devops` gets Azure Pipelines, native PR guidance, Copilot skills and local
checks. New full repositories default to the saved machine profile. Subsequent runs follow
the repository manifest. Exercise host changes against temporary repositories, including
older GitHub baselines and existing Azure pipeline or PR files.

For Claude/Codex, `setup-machine.sh` (macOS and Linux) clones or pulls the standards
repository (only a clean `main`), installs the CLI with `uv tool install --editable`, previews
`globals` before applying it, and offers the optional tools at the versions
`.agents/machine-tools.json` pins (`azd` only once its download's SHA-256 matches). Every
install it offers asks first, with optional tools defaulting to no. In a shell profile it writes
only its marked block, after a backup in `~/.repo-template/backups/`. `--check` reports what is
set up and changes nothing.

## Commands

- Install: `uv sync --dev`
- Test: `uv run pytest`
- Lint: `uv run ruff check .`
- Format: `uv run ruff format .` (CI and the pre-commit hook run `ruff format --check .`)
- Type-check: `uv run mypy src`
- Self-check: `uv run repo-template check .` prints "Standards are current."
- Catalog listing, read-only: `uv run repo-template globals --list --standards-root .`
- Professional role preview, read-only: `uv run repo-template globals --standards-root . --list roles --role ai-solutions-architect --role researcher`
- Catalog validation, read-only: `uv run repo-template globals --check --standards-root .`

## Agent workflows

This repository's own skills are the committed links in `.claude/skills/`: the global skills,
and the pack skills that `DEVELOPMENT_SKILLS` in `tests/test_catalog.py` names by the work they
are for. Read a skill's `SKILL.md` before the work it covers. To add one for work done here
often, add its name to that set and link it
(`ln -s ../../.agents/packs/NAME .claude/skills/NAME`). The CLI links pack skills in other
repositories only: here `.claude/skills/` is committed and `.agents/skills/` is the catalog, so
Codex sessions in this checkout get the global skills alone.

Before substantial implementation, read [docs/agents/workflow.md](docs/agents/workflow.md) for
choosing a workflow, review scope and evidence. Follow this repository's temporary-folder and
machine-change rules below when exercising the CLI itself.

## Design rules

- Keep the public CLI small: `new`, `update`, `check`, and `globals`.
- Updates must be idempotent and must not overwrite unrecognized user changes.
- A clean `check` means `update` has nothing to do.
- Keep project-specific instructions in generated `AGENTS.md`; keep reusable workflows in catalog skills.
- Keep the defaults minimal: a skill is global, and a plugin on by default, only when every
  session on every machine needs it. Everything else is a pack skill a repository selects.
  `tests/test_catalog.py` names both sets. No MCP server is a Claude/Codex machine default
  (`tests/test_plugins.py`): a new one is a pack server or `"optIn": true`.
- Never copy Claude credentials, history, caches, or machine state into this repository.
- Add tests for any change to rendering, update conflict handling, symlink behavior, personal
  adoption, `setup-machine.sh` (`tests/test_setup_machine.py`: stand-ins for `uv`,
  `repo-template` and the tools it installs, a temporary HOME, and `_converse` for answers typed
  in a terminal), the pre-push hook or `scripts/pr` (`tests/test_pr_description.py`: stand-ins for `gh` and
  `claude` that keep a pull request's state in files), or the commit-message hooks
  (`tests/test_commit_message.py`: stand-ins for `claude` and the editor).
- Try commands against temporary folders: `check` and `update` on a repository made in
  `mktemp -d`, and `HOME=$(mktemp -d) uv run repo-template globals --check --standards-root .`.
  A plain `globals` or a real `setup-machine.sh` run changes this machine: run one only when the
  user asks.
- A change users can see goes into `CHANGELOG.md` (Unreleased) and into every document that
  shows it: `README.md`, `HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md`, the `repo-template` skill, and
  `GLOSSARY.md` for a new term.
  Keep the README focused on choosing a task. Put detailed steps in the linked guide.
- Every skill is recorded with its license, or with an explicit record that upstream states
  none (`"license": "NONE"` and the owner's `noLicense` reason; never a guessed license):
  vendored ones in the lock (and byte-identical to it,
  except the frontmatter fields an override changes), local ones in
  `.agents/skill-sources.json`. Run `repo-template globals --standards-root .` after catalog
  changes; it records overrides and, once the catalog is clean, regenerates `SKILL_CATALOG.md`
  and notices.

## Safety invariants

- Existing unrecognized content is preserved.
- Replaced global files are backed up before symlinks are installed.
- `~/.claude` itself is never symlinked; individual skills are, and the portable settings are
  merged into `~/.claude/settings.json` without overwriting entries changed on the machine.
- Generated repositories never commit `.agents`, `.claude`, `.codex`, `.env`, or private keys.
- Hooks in the portable settings always exit 0, so they can never block a session.
- The generated pre-push hook always exits 0 and works in the background, so it can never block
  a push, and it writes only over a description nobody wrote: empty, the untouched template,
  the commit messages alone, or its own unedited one.
- The generated prepare-commit-msg hook always exits 0 and only drafts: it writes a message
  where there is none and an editor will open, so nothing is committed unseen. The commit-msg
  hook is the one that may stop a commit, and it reads only the message.
- MCP servers default to read-only and contain no secret values. No server is installed on a
  Claude/Codex machine by default: every global server there, read-only or write-capable,
  requires explicit machine-local activation. The optional GitHub server may reference the
  machine-owned `GITHUB_PERSONAL_ACCESS_TOKEN` at its fixed read-only endpoint. Definitions live in
  `.agents/mcp-servers.json`, and each
  denied tool is denied in both clients. repo-template never writes approval settings
  (`enableAllProjectMcpServers`, `enabledMcpjsonServers`) or Codex `[projects]`, trust,
  sandbox or approval settings, and an MCP entry changed by hand is kept.
