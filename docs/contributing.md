# Develop repo-template and maintain its catalog

Use this guide when changing the standards checkout itself. For ordinary machine and project updates, use the [operator guide](../HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md).

## Developing this repository

```bash
uv sync --dev
uv run pytest
uv run ruff check .
uv run mypy src
uv run repo-template --help
uv run --project servers/stagehand-mcp pytest servers/stagehand-mcp   # needs Chrome for its live test
```

CI runs the tests on Linux, and on macOS under its `/bin/bash` 3.2 and BSD tools, which is what
`setup-machine.sh` meets on a Mac; `tests/test_setup_machine.py` also runs `shellcheck` (a dev
dependency) on it.

- Template content: `src/repo_template/templates.py`, one `add()` call per file with its policy.
- What each policy may do to a file (managed, seed, merged): `src/repo_template/policies.py`,
  one class per policy behind a single `decide` interface. Applying them to a repository and
  writing the manifest: `src/repo_template/scaffold.py`. Portable settings merge, its state file
  and the migration from the old link: `src/repo_template/settings.py`. Hook path and lockfile,
  shared by `new`, `update` and `check`: `src/repo_template/repository.py`. Global linking:
  `src/repo_template/standards.py`. Catalog provenance (integrity against the lock, licenses,
  the generated catalog block and notices): `src/repo_template/catalog.py`. SKILL.md
  frontmatter: `src/repo_template/skillfile.py`. The catalog against upstream, the only code
  that uses the network (`globals --upstream` and `--upgrade`): `src/repo_template/upstream.py`.
- This repository is the first consumer of its own baseline: it commits a `.repo-template.json`
  and `tests/test_baseline_sync.py` fails whenever `repo-template check .` would change anything,
  or the build pins differ. A Dependabot update here therefore fails CI until `templates.py`
  catches up.
- When you change generated content, bump the version in `pyproject.toml` and
  `src/repo_template/__init__.py`, add a `CHANGELOG.md` entry, and add tests for any change to
  rendering, conflict handling or symlink behaviour. Then run `uv run repo-template update .` and
  commit the refreshed `.repo-template.json` (and `uv.lock`) with the bump:
  `tests/test_baseline_sync.py` fails until this repository's manifest records the new version.
- `GLOSSARY.md` defines the domain terms used here, such as standards repository, project
  baseline, managed file, seed file, portable global, machine state and skill receipt.
- Claude Code sessions here load the skills linked in `.claude/skills/`: the global skills, which
  `globals` links, and fifteen pack skills for this repository's own work (vetting and writing
  skills, pins and workflows, the CLI, the MCP fixtures, the glossary, retiring a default).
  `DEVELOPMENT_SKILLS` in `tests/test_catalog.py` names them, and the links are committed and
  relative (`../../.agents/packs/NAME`), so every checkout uses its own copy of a skill.
  `repo-template update . --skill NAME` can't make them: it links only where Git ignores the
  link, and never into the catalog. To add or drop one, change the set and the link together.

## Add, update, or remove a skill

Every skill in `.agents/skills/` and `.agents/packs/` is recorded in one of two places, and
`globals --check` (and the tests) fail until it is:

- **vendored** skills in `.agents/.skill-lock.json` (source repository, path, and the upstream
  folder's git tree SHA), with the upstream commit and the tree it was recorded for under
  `skills` in `.agents/skill-sources.json`. The folder must hash to that SHA, `SKILL.md` body
  included; the only allowed difference is the frontmatter fields an override changes. The
  folder is linked as it is, so an untracked file in it, a symlink or a submodule is an error
  too. A skill that carries its own license (a LICENSE file, or a frontmatter `license` that
  isn't its repository's) records it under `skills` as well.
- **local** skills (written here, or derived from someone else's work) under `local` in
  `.agents/skill-sources.json`, with their license; a derived one also records the source, path,
  commit and license it came from (`derivedFrom`). A derived skill may list `additionalPaths`
  for reviewed source checklists, commands or personas beyond its primary `path`.

`.agents/skill-sources.json` also holds each source repository's license (an SPDX id), its
copyright line as stated upstream, and its license files, copied into `.agents/licenses/` and
pinned to their upstream blob SHAs (`"licenseFiles": {"LICENSE": "<blob sha>"}`). A source
that states no license at all is recorded as exactly that, never as a guessed one:
`"license": "NONE"` with `"noLicense"`, a sentence saying who decided to vendor it anyway and
why, and no `licenseFiles`. The catalog and the notices then show "none stated upstream" with
that sentence, and `globals --upstream` reports a license file that appears there later, which
also stops a refresh until the real license is recorded. Vendoring such a skill copies work
nobody has licensed into this repository: that is the owner's decision to make, per source. It lists the
skills deliberately not vendored (`ignored`, with why) and the skills reviewed and allowed to run
commands when they load (`allowCommands`; Claude Code runs `!`-prefixed inline code and
```` ```! ```` blocks in a SKILL.md as it loads). From all of this, `repo-template globals`
regenerates the [skill catalog](../SKILL_CATALOG.md) and [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md), once
the catalog has no errors. A skill with a problem isn't linked until it's fixed: linking is when
a skill goes live.

Vendor skills with `globals --upgrade`, which never commits. It starts only from a clean
`.agents`, `.claude/skills`, README, the skill catalog, CHANGELOG and notices, so its changes can be reviewed on
their own, and only one runs at a time in a repository. Then:

```bash
repo-template globals --upstream                    # what changed upstream (read-only)
repo-template globals --upgrade                     # one of: review each changed skill in turn,
repo-template globals --upgrade tdd wizard          #   or only these,
repo-template globals --upgrade owner/repo@a-skill  #   or add one (a folder path, if it isn't
                                                    #   named after the skill; #v1.2 pins a tag)
repo-template globals --upgrade mcp:shadcn          # re-pin an MCP server (see below)
uv run pytest
git add .agents SKILL_CATALOG.md THIRD_PARTY_NOTICES.md CHANGELOG.md .claude/skills
git commit -m "Upgrade skills: tdd, wizard"
```

For each skill, `--upgrade`:

1. **Stages** the upstream folder in a staging folder at the repository root, through the GitHub
   API (`gh` with its telemetry off, or `$GH_TOKEN`). It refuses symlinks, submodules, unsafe
   paths, files that would be one file on a case-insensitive file system, `.gitignore`,
   `.gitattributes` and `.gitmodules` files, files this repository's Git ignores, more than
   2,000 files or 20 MB, and any file whose bytes don't match its blob SHA. Then it
   **verifies** that the folder hashes to upstream's tree SHA, from the listing and again from
   the files written.
2. **Scans** it with `skill-scanner` as committed at `HEAD`, never the copy being replaced, run
   by uv from an empty directory with its dependencies pinned to that commit's date. A crash,
   or critical or high findings beyond the skill's reviewed allowance (`allowFindings` under
   `skills` in `.agents/skill-sources.json`), refuse it. `--allow-findings REASON` applies it
   anyway, after you confirm, and records the reason and counts. A skill with a command that
   runs when it loads, in any of its Markdown files, is refused until it is allowed under
   `allowCommands`.
3. **Shows** each changed file (with its line counts, and whether it's binary or executable),
   then the diff, with control characters escaped so a file can't hide lines from you. For an
   overridden skill the diff is against its upstream original, and it says when upstream
   changed a field the override replaces. It names what needs your eyes: the files `skill-scanner`
   didn't read (it lists the ones it did), binary files, new URLs, and changed frontmatter that
   decides what the skill may do (such as `allowed-tools` or `hooks`). Code is shown even with
   a NUL byte in it. A clean scan is not a review. Then it asks: apply, skip, quit, or view the whole diff when it's long. A skill
   that moved upstream (its folder, or a folder named after it, holding its SKILL.md) is
   followed; one in several folders is left for you to name; one gone from the whole
   repository is removed only if you say so, along with its pack membership and
   `allowCommands` entry. Before any of this, a refresh is refused when its source's pinned
   license text changed upstream, and an addition or refresh that carries its own license is
   refused until that license is recorded. `--no-input` applies only the skills you name, and
   only when the scan is clean and nothing needs review; it never removes. `skill-scanner` itself
   is upgraded on its own, in a terminal.
4. **Swaps** it in and writes its records as one journaled transaction. The journal, written
   first, holds the record files as they were, so an error, a signal or a kill at any point
   before it completes rolls back to the state before it: now, or in the next run (`globals`
   reports the leftover). An override is applied to the staged copy, so the folder is never
   live without it, and records are re-read first, so edits made meanwhile are kept. It records the lock entry (keeping the lock's order and
   fields), the commit and tree, and a new source's license as GitHub identifies it, with
   every license and notice file at its root (refusing a license GitHub can't name). It
   records the new files with `git add -N`, which stages no content, then re-applies any
   override, links the skill, regenerates the catalog and notices, and notes the skills in
   `CHANGELOG.md` under `## Unreleased`, even when a later skill fails.

`--upstream` also confirms each recorded commit holds the vendored folder, says when upstream
changed a field an override replaces, and, for a skill pinned to a tag (not a branch), when a
newer release is out, with the command that re-pins it. A repository that is itself one skill
(`SKILL.md` at its root) can't be vendored yet.

For local derivations, it compares `derivedFrom.path`, `additionalPaths` and license inputs at
the recorded commit with current upstream. Changed inputs are review items (exit 2), requiring
a manual comparison and merge that preserves local corrections. Adopted source paths are not
reported as new skills, and `--upgrade` does not overwrite local adaptations.

It also checks each MCP server's pin (`.agents/mcp-servers.json`) against npm or PyPI. A newer
published final release is reported immediately. Pre-releases, yanked versions and deprecated
packages are excluded. `globals --upgrade mcp:<name>` (or the bare name, when no vendored skill has it)
re-pins a server to its newest final release. The version in its args, its
`version` and `publishedAt` move together and a `pinException` goes, after it shows the change
and asks (`--no-input` applies it: you named it). It notes the server in `CHANGELOG.md`, and names any
catalog file still holding the old version (a skill from the same package) for you to update.
The per-machine tools in `.agents/machine-tools.json` are checked the same way.

For an ad hoc freshness check or a tested update PR, follow the [catalog maintenance workflow](maintenance.md#ad-hoc-updates-and-optional-workflow-activation).

To change a vendored skill's description or other frontmatter, don't edit its `SKILL.md`:
integrity would flag it, and vendoring the skill again would undo it. Add the fields to
`.agents/skill-overrides.json` with a `why`:

```json
{"langchain-rag": {"why": "Upstream triggers on any RAG work.", "frontmatter": {"description": "…"}}}
```

`repo-template globals` applies them, marks the `SKILL.md` with a `# Changed by repo-template`
comment in its frontmatter that names the fields and links the original (Apache-2.0 asks for a
notice in each changed file), and records in the entry the upstream text of each field it
replaced (`base`) and the upstream file's blob SHA (`upstream`). That record is how integrity
checks the `SKILL.md`: the rest of it must be upstream's, and the fields exactly what the
override writes. It is also how `globals` re-applies the override after the skill is vendored
again; commit it with the override. An override value can't contain `---`: Claude Code ends the
frontmatter at the first one, even inside a value.

Keep descriptions you write (overrides and local skills) to 350 characters: every description
loads on every turn, in Claude Code and in Codex. To remove a skill, delete its folder and
every record of it: its lock entry or `local` record, its `skills` record, its override, any
`allowCommands` entry, and its place in `.agents/skill-packs.json`. Then run
`repo-template globals`, which removes the stale links and reports any record left behind. On
every other machine, run `git pull && repo-template globals`. To write a new skill, turn on
the `skill-creator` plugin with `/plugin` and follow `writing-for-agents`
(`.agents/packs/writing-for-agents/SKILL.md`). A new skill goes into a pack: the global set is
fixed at five, and `tests/test_catalog.py` fails when it changes.

## Catalog maintenance and optional native integrations

Use the [maintenance guide](maintenance.md) to check upstream versions, preview eligible upgrades, or configure the GitHub App that publishes tested catalog updates. It also covers native plugin selection and per-machine permissions for optional MCP servers.

The [optional native LangChain example](../examples/mcp/langchain/README.md)
locks beta MCPAdapter and one injectable LangGraph across local, FastAPI and Foundry hosts.
The separate legacy environment preserves the older adapter. Five attributed LangSmith skills
extend `agent-evals`; authenticated LangSmith MCP remains independently selectable.

[Back to the documentation overview](../README.md)
