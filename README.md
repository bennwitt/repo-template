# repo-template

**One standard for every repository you start and every machine you code on, built so AI coding
agents (Claude Code, Codex, and Copilot) find what they need and do their best work.**

`repo-template` is two things that belong together:

1. **A CLI that creates and safely updates Python/uv repositories.** A new repository comes out
   ready to work in: uv, pytest, Ruff, strict mypy, CI, Dependabot, a pre-commit secret scan,
   a pre-push hook that fills in pull request descriptions, and the context files agents read
   first (`AGENTS.md`, `GLOSSARY.md`, `docs/adr/`). Existing
   repositories move toward the same standard without losing local changes.
2. **A versioned catalog of agent skills and settings.** `.agents/skills/` (and `.agents/packs/`
   for skills only some repositories want) holds the skills you rely on: test-driven development, bug diagnosis, architecture review, spec → tickets →
   implementation, code review, LangChain/LangGraph, evals and more. One command links them
   into Claude Code and Codex, or installs the Copilot selection for Azure DevOps.

**Already set up?** Run `repo-template globals --list roles` to see the eight professional roles.
The [everyday checklist](QUICK_LIST.md) walks through previewing two roles and adding their
skills to a project. Use the [cheat sheet](CHEAT_SHEET.md) for command lookup or the
[machine and repository guide](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md) for first-time setup.

## Why this exists

AI agents are only as good as the repository they land in and the workflows they're given.

- **Agents need context in predictable places.** An `AGENTS.md` with the real commands and the
  system's purpose and boundaries, a `GLOSSARY.md` of domain terms, and ADRs that explain past
  decisions give an agent the context a new teammate would ask for. Skills such as
  `domain-modeling`, `codebase-design`, `improve-codebase-architecture` and `grill-with-docs`
  read and write exactly these files.
  Every generated repository has them.
- **Agents need a fast, strict feedback loop.** `tdd` and `diagnosing-bugs` work only when tests,
  lint and type checks fail loudly. Every repository gets the same `pytest` / `ruff` /
  `mypy --strict` loop, enforced by a pre-commit hook and CI.
- **Copied templates rot.** Cookiecutter-style templates are copied once and then drift.
  `repo-template update` keeps bringing repositories forward, and because it records what it
  generated, it never overwrites a change you made.
- **Skills drift between machines.** Hand-copying `~/.claude/skills` leaves every laptop slightly
  different. Updating the standards checkout and running `repo-template globals` refreshes
  the catalog for the selected machine profile. Credentials, history and caches stay local.

## How it works

A machine profile chooses client setup and hosting defaults. A professional role previews skills
for a task on either machine profile. Project adoption records the packs and skills you choose.

```mermaid
flowchart LR
  subgraph S["Standards repository (this repo)"]
    T["Project baseline<br/>src/repo_template/templates.py"]
    K["Skill catalog<br/>.agents/skills/ (global)<br/>.agents/packs/ (packs)"]
    R["Professional roles<br/>.agents/professional-roles.json"]
    C["Portable settings<br/>.agents/claude-settings.json"]
  end
  T -- "repo-template new / update" --> P1["my-service/"]
  T -- "repo-template new / update" --> P2["legacy-app/"]
  K -- "repo-template globals" --> H["~/.agents<br/>~/.claude/skills/*"]
  C -- "repo-template globals (merge)" --> H2["~/.claude/settings.json"]
  H --> A["Claude Code and Codex,<br/>in every repository"]
  H2 --> A
  K -- "Copilot machine setup" --> CP["Personal Copilot skills"]
  R -- "repo-template globals --list roles" --> V["Read-only skill preview"]
```

### Who owns each generated file

Every file in the project baseline has a policy that decides what `update` may do to it.

| Policy | Files | What `update` does |
| --- | --- | --- |
| **Managed** | CI workflow, Dependabot, PR template, pre-commit and pre-push hooks, `.editorconfig`, `.gitattributes`, `.python-version`, `CLAUDE.md` | Upgrades the file to the current standard **only if** it is unchanged since it was generated. Edited files are left alone and reported. |
| **Seed** | `README.md`, `AGENTS.md`, `GLOSSARY.md`, `CHANGELOG.md`, `.env.example`, issue templates, `docs/adr/README.md`, package `__init__.py`, smoke test | Created whenever it is missing (also after you delete it), then the file is yours: `update` never changes one that exists. To delete one for good, add it to `project_owned`. |
| **Merged** | `pyproject.toml`, `.gitignore`, `.vscode/*.json` | Adds what is missing and never removes anything: dev dependencies and tool tables in `pyproject.toml`, a marked block in `.gitignore`, missing keys, extension recommendations and tasks in VS Code files. Project metadata and dependencies are not touched. |

Each generated repository commits a `.repo-template.json` manifest that records the template
version, the project variables, and a SHA-256 of every managed file as generated. That hash is
how `update` tells "unchanged since generation, safe to upgrade" from "you edited this, leave it".

```mermaid
flowchart TD
  A["File in the baseline"] --> B{"Exists in the repository?"}
  B -- no --> C["Create it"]
  B -- yes --> D{"Policy"}
  D -- seed --> E["Leave it: project-owned"]
  D -- merged --> F["Add missing entries only"]
  D -- managed --> G{"Matches the hash recorded<br/>when it was generated?"}
  G -- yes --> H["Upgrade to the current standard"]
  G -- no --> I["Preserve it and report it<br/>for manual review"]
```

Running `update` a second time changes nothing.

### Global linking: portable files only, never machine state

`repo-template globals`:

- links `~/.agents` → `<standards>/.agents` (Codex and the `npx skills` CLI read global skills
  from here);
- merges the portable settings in `<standards>/.agents/claude-settings.json` into a real
  `~/.claude/settings.json` (see below);
- creates one link per skill that isn't in a skill pack,
  `~/.claude/skills/<name>` → `<standards>/.agents/skills/<name>`, and removes links to skills
  that were deleted or moved into a pack;
- keeps this repository's `.claude/skills/` mirror in step with the catalog (relative links, so
  they work on every machine);
- adds `.agents/`, `.claude/`, `.codex/`, `.playwright-cli/` and `.playwright-mcp/` to the
  global ignore file Git reads (`core.excludesFile` when set, in the system or global config or
  one they include, and expanded as Git expands it; else `$XDG_CONFIG_HOME/git/ignore`, else
  `~/.config/git/ignore`), in a marked block, so personal agent configuration never leaks into
  project repositories. Git is asked outside any repository, so an `includeIf` for some
  repositories doesn't decide it; the ignore file such an `includeIf` brings in (from the global
  config, a file it includes, or another included file) gets the block too. A relative
  `core.excludesFile` is reported, not guessed: as a problem for the file Git always reads, as a
  note for one it reads in some repositories. The always-read file being one you can't write (a
  system one) is an error naming it; a conditional one gets a note. A linked file is written
  through, and a block that lost a marker line, or has them out of order, is left alone.

It never links `~/.claude` itself, so credentials, sessions, history, caches and Claude's
`synced` directory stay on the machine. Anything it replaces is first moved to
`~/.repo-template/backups/<timestamp>/`.

### Portable settings: merged, not linked

`.agents/claude-settings.json` has three parts:

- `portable`: owned by repo-template and kept current on every machine, entry by entry. Each
  plugin switch, environment variable (telemetry opt-outs) and marketplace, each permission rule
  (deny reading `.env` and key files at any depth, ask before destructive Docker commands and
  before `playwright-cli run-code`), and each hook, identified by its event, matcher and command
  (the skill receipts, which always end in `|| true`).
- `defaults`: model, effort level, theme, notifications (only machine preferences are accepted
  here). Each one is written once, when a machine doesn't have it, and never again: after that it
  belongs to the machine (`/model` and `/config` write it), even if you remove it.
- `linked`: what the pre-0.4.2 link distributed, used once to migrate that link (below).

`globals` merges `portable` into `~/.claude/settings.json` and records what it wrote in
`~/.repo-template/globals-state.json`, so it can tell a change in the standards from a change you
made on this machine:

- an entry still as `globals` wrote it takes the new portable value, including `false` and
  removals;
- an entry you changed here is kept and reported under **Preserved for manual review**, as
  `! … enabledPlugins.<plugin> (changed on this machine; kept)`,
  `! … permissions.deny <rule> (removed on this machine)` or
  `! … hooks.<event> <matcher or *> <command> (changed on this machine; kept)`. That run exits
  `2`; later runs are quiet until the standard's value for that entry changes, which is reported
  once more;
- everything else in the file is never touched: your own plugins, rules and hooks (also hooks
  you add inside a portable matcher group), and values you already had before your first
  `globals` run.

To **change a portable setting for every machine**, edit `.agents/claude-settings.json` here,
commit, then `git pull && repo-template globals` elsewhere. A `/plugin` toggle or a hand edit of
`~/.claude/settings.json` stays on that machine. To **take the standard's value back** for an
entry you changed, set it to the value in `.agents/claude-settings.json` (or re-add the removed
rule): `globals` then treats it as current again. To **start over**, delete
`~/.repo-template/globals-state.json` together with every portable entry (or whole `enabledPlugins`,
`permissions` and `hooks` sections) in `~/.claude/settings.json`; the next run writes them again as
its own. Entries you leave in place after deleting the state file count as this machine's, and
defaults you removed are written again.

`permissions.allow` and settings that widen access to the machine, such as
`remoteControlAtStartup`, are never distributed: `globals` refuses a source that contains them.
A link at `~/.claude/settings.json` that repo-template didn't create (dotfiles, stow) is left
alone and reported once.

#### Upgrading a machine from a linked settings file (before 0.4.2)

Before 0.4.2, `~/.claude/settings.json` was a link to `.claude/settings.json` in this repository,
so Claude Code wrote `/model`, `/effort` and `/plugin` changes from every machine into that shared
file. That file is gone in 0.4.2. On each machine:

```bash
link=$(readlink ~/.claude/settings.json) &&      # <checkout>/.claude/settings.json
  cd "${link%/.claude/settings.json}" &&          # this repository's checkout
  cp .claude/settings.json ~/claude-settings-before-0.4.2.json &&   # this machine's view
  git checkout -- .claude/settings.json &&        # changes written through the link block the pull
  git pull &&                                     # removes .claude/settings.json: the link dangles
  cp ~/claude-settings-before-0.4.2.json .claude/settings.json &&   # Git ignores it now
  repo-template globals && rm .claude/settings.json
```

Putting the saved copy back before `globals` lets the migration see this machine's settings
through the link. It then backs up that content and the link target under
`~/.repo-template/backups/<timestamp>/`, writes a real file, and keeps everything the old shared
file didn't distribute (your own plugins, rules, hooks, `model`, `remoteControlAtStartup`). If you
skip that step, the dangling link is treated like a fresh machine: every portable entry and
default is written, and nothing of the old file is kept. Between the pull and `globals`, Claude
Code on that machine has no user settings: no deny rules, plugins or receipt hooks.

## Quick start

### Choose a machine profile

On macOS or Linux, run `bash setup-machine.sh`. First-time interactive setup asks which
workflow to install. The choice is saved for later setup runs and `repo-template globals`.

| Machine profile | What setup installs |
| --- | --- |
| `claude-codex-github` | Claude Code and Codex skills, client settings and the existing GitHub integrations. This is the default for a first unattended run. |
| `copilot-azure-devops` | Personal Copilot skills for Azure Boards, Azure Repos PR review, Azure Pipelines triage, Copilot configuration, repository setup, code review, debugging and TDD. Copilot gets read-only Azure DevOps and Microsoft Learn MCP tools. |

For a Copilot-only machine, run the script from an organization-supplied copy of the
standards, or set `REPO_TEMPLATE_URL` to your internal standards mirror. Open your Azure
Repos checkout directly after setup. The skills and servers are personal to the machine.
For noninteractive installation and verification, see the [machine guide](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#copilot-only-machines-with-azure-devops).

### Create or adopt an Azure Repos project

On a Copilot/Azure machine, `repo-template new my-project` selects the Azure Python/uv
baseline automatically. To adopt a populated project or migrate a repository created with
0.8, preview `repo-template check ./my-project --hosting azure-devops`, then apply the same
selection with `repo-template update ./my-project --hosting azure-devops`. The manifest
remembers the host on other machines. An existing GitHub project keeps its recorded host.

Preview the Copilot catalog from either machine with
`repo-template globals --list --machine-profile copilot-azure-devops`.

The Azure baseline includes pytest, Ruff, mypy, a local pre-commit hook, Azure Pipelines
with published test results and scheduled dependency review, an Azure Repos PR template,
and Copilot project instructions and skills. After the first push, register the pipeline
and enable required build validation on the target branch. See the
[Mac and existing-folder walkthrough](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#adopt-a-populated-azure-repos-folder)
and the [Azure first-PR guide](src/repo_template/azure_assets/workflow.md).

### GitHub Copilot in VS Code

Maintainers can opt a full Python/uv repository into Copilot with a flag. Choose the
creation command for a new repository, or preview and apply the update in an existing one.

```bash
repo-template new my-project --add-copilot
repo-template check . --add-copilot
repo-template update . --add-copilot
```

The manifest remembers the choice. The change adds a VS Code extension recommendation,
a guide in `docs/agents/copilot.md`, and tracked `code-review`, `diagnosing-bugs`, and
`tdd` skills with their supporting files and licenses in `.github/skills/`. Commit the
changes to share them. Teammates can open a clean clone and use their organization's
Copilot account and permitted model. Copilot reads the existing `AGENTS.md`. In VS Code,
open **Chat: Open Customizations**, check Instructions and Skills, then ask the agent to
use `code-review` on your staged changes.

MCP is a separate choice. Use your organization's approved tools directly, or preview a
repository selection with `repo-template check . --copilot-mcp microsoft-learn` and apply
it with `update`. Select `azure-devops` for Azure DevOps Services with Entra sign-in.
Select `github` for its read-only endpoint and
the machine's `GITHUB_PERSONAL_ACCESS_TOKEN`. Use `--remove-copilot-mcp NAME` to withdraw a
selection. Both Claude Code and Copilot can discover the shared root `.mcp.json`.
See the [Copilot guide](src/repo_template/copilot_assets/copilot.md) for verification.

### Install (once per machine)

Run [`setup-machine.sh`](setup-machine.sh) on macOS or Linux: download it, read it, run it. It
asks where this repository goes (`~/aiDevStandards` on a new machine), installs the CLI, applies
`globals` once you agree, and offers the per-machine tools. Run it again any time to update;
`--check` reports what is set up and what isn't, and changes nothing.

```bash
curl -fsSLO https://raw.githubusercontent.com/bennwitt/repo-template/main/setup-machine.sh
less setup-machine.sh && bash setup-machine.sh
```

`repo-template --version` prints the version and the standards repository the CLI runs from.

[HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md) has the
prerequisites, the per-machine tools for each OS, the same setup by hand, and how to update or
adopt your repositories.

The CLI is an editable install, so a `git pull` updates it and its templates without a
reinstall. `globals` finds this repository through `--standards-root`, else `AI_DEV_STANDARDS`
(the setup script sets it in your shell profile), else the checkout the CLI is installed from.
A root named either way must be a standards repository, or the command stops with an error, so
running it inside some other repository (which may well have `.agents/skills/` of its own, from
`npx skills add`) never relinks `~/.agents` there. With neither set, if you're inside a second
repo-template checkout, it stops and asks you to pass `--standards-root`. To work on another
checkout of this repository, name it: `repo-template globals --standards-root .`.

### Per-machine tools

The portable settings turn on plugins that need tools on each machine (language servers, the
Playwright CLI, `az` and `azd`, a GitHub token for the global GitHub MCP), and some skills drive
CLIs. `.agents/machine-tools.json` pins each one once, to its newest final release at least one
day old (a short supply-chain cooldown); `below` keeps one under a major version the machines
can't run yet, a `pinException` says why a release inside its cooldown is pinned, and `azd`'s
entry records each platform's release asset with its SHA-256. The setup script offers each tool
at its pin, with npm's `--before` set to the end of the newest pin's day so dependencies wait out
the cooldown too, and installs `azd` only once the download's SHA-256 matches; [section 1.1 of the guide](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#11-optional-tools)
lists them with the macOS and Linux commands. `globals --upstream` reports a newer release past
the cooldown, and an `azd` asset whose digest on GitHub differs from the recorded one; move a
pin by editing its `version` and `publishedAt` (and each asset's `sha256`), in the same commit
as the guide's commands. The Azure CLI is the exception: Homebrew and Microsoft's packages
install the current release.

- `browse`, Stagehand's CLI for the `stagehand` pack, needs Node 22.18 or later. The portable
  settings and the setup script's shell profile block set `BROWSERBASE_TELEMETRY_DISABLED=1` and
  `BROWSE_DISABLE_UPDATE_CHECK=1`, so it sends no telemetry and doesn't look for updates.
- `typescript-language-server` 6 needs Node 22.22 or later; 5.3 is the newest that runs on Node
  20, which is past its end of life. TypeScript 7 is the native compiler and has no `tsserver`,
  so the language server needs TypeScript 6.
- The `github` plugin fails to connect with "Authorization header is badly formatted" until
  `GITHUB_PERSONAL_ACCESS_TOKEN` is set in the environment Claude Code starts in. The token
  never goes in this repository.
- The Azure skills run `az` and `azd`, and the MCP server signs in through `az login`
  (`AZURE_TOKEN_CREDENTIALS=AzureCliCredential`); nothing stores an Azure key. The server is
  read-only; deploys, deletes, role assignments, admin consent, credential resets, extension
  installs and commands that print keys ask first (portable `permissions.ask`).

### Create a repository

```bash
repo-template new my-service --parent ~/code --description "Processes customer jobs."
cd ~/code/my-service
uv run pytest
```

`new` normalizes the name (`My Service` becomes the project `my-service` with package
`my_service`), refuses to write into a non-empty directory, runs `git init -b main`, points
`core.hooksPath` at `.githooks/`, and creates `uv.lock`. `--python 3.13` changes the Python
version (default `3.12`). Use `--no-git` or `--no-lock` only when another system owns those
steps.

### Bring an existing repository up to standard

```bash
repo-template check  /path/to/repo   # dry run: lists what would change, writes nothing
repo-template update /path/to/repo   # apply, then decide each file that differs
repo-template check  ~/code/*/       # several repositories: one summary line each
```

`update` creates what's missing, merges `pyproject.toml`, `.gitignore` and the VS Code files,
configures the Git hook path (skip with `--no-hooks`), and creates or refreshes `uv.lock` when
`pyproject.toml` changed (skip with `--no-lock`). `check` plans the same steps and also reports
`.repo-template.json` when it is out of date (a new template version, a stale hash), so a clean
`check` means `update` has nothing to do. While other files are out of date too, it lists the
manifest whenever its hashes would change.

A manifest written by a newer `repo-template` than the one you're running stops both commands:
`git pull` the standards repository first, so an out-of-date machine can't downgrade a repository.

#### Deciding files that differ

A file that exists and differs from the baseline is never changed silently. In a terminal,
`update` shows a diff of yours against the baseline and asks what to do:

| Choice | Effect |
| --- | --- |
| `o` use the baseline | Replace your file with the baseline's version. |
| `k` keep yours | Keep it, and record in `.repo-template.json` that you accepted this difference. You're asked again only when the baseline's version of the file changes. |
| `m` merge change by change | For each place the two differ: take the baseline's (`y`), keep yours (`n`), or keep both (`b`). A result that differs from the baseline is recorded like `k`. |
| `a` always keep yours | Add the file to `project_owned` in `.repo-template.json`; `update` leaves it alone for good, and doesn't recreate it if you delete it. |
| `s` skip for now | Leave it; `update` asks again next time. |

A merged file that `update` can't merge into (`pyproject.toml` or `.vscode/*.json` that doesn't
parse) offers only keep, always keep or skip: the baseline's version of it is a bare template that
would replace your project's metadata and dependencies, or your editor settings. Fix it by hand
and run `update` again.

A file under an old name (`CONTEXT.md` is now `GLOSSARY.md`, and a `CLAUDE.md` holding the agent
guide moves to `AGENTS.md`) can be moved for you: with `git mv` when the file is tracked, so its
history follows. `update` then lists the lines that still mention the old name. Commit the
staged moves on their own before anything else to keep that history.

Every decision is applied as you make it, so stopping halfway (Ctrl-C) loses nothing. Without a
terminal (scripts, CI, agents), or with `--no-input`, `update` lists the files under
**Preserved for manual review** and exits with `2`; the `repo-template` skill walks an agent
through the same decisions.

#### Adopting a repository the baseline didn't generate

`update` infers the name, description and Python version from `pyproject.toml`, and adapts to
what is already there:

- code that lives in `src/` but not in `src/<package>/`, or wherever a `[tool.uv.build-backend]`
  `module-root` or `module-name` puts it other than `src/<package>/`, keeps its layout: no
  package scaffold, smoke test or `[tool.mypy]` table that would name a package the repository
  doesn't have;
- a tool the project already configures (any `[tool.ruff…]`, `[tool.pytest…]` or `[tool.mypy]`
  table) keeps its settings, since adding even a line length changes how it formats code;
- a `CLAUDE.md` that holds the agent guide is offered a move into `AGENTS.md`, instead of
  `update` creating a generic `AGENTS.md` beside it;
- every managed file that differs comes up for a decision, because there's no generation hash
  to prove it unedited.

#### Packs only: a repository that isn't Python/uv

A repository with other tooling (a TypeScript app, say) can take just the skill packs and their
MCP servers:

```bash
repo-template update /path/to/web-app --packs-only --pack react
```

That writes a `.repo-template.json` whose `profile` is `packs-only`, the pack links, and the
packs' MCP servers (`.mcp.json`, and an ignored `.codex/config.toml`): no baseline file, hook path
or lockfile. Later `update` and `check` follow the recorded profile, so the flag is needed only
the first time, and `--pack` adds more. `check <repo> --packs-only --pack react` shows what it
would do first. It is refused for a repository on the Python/uv baseline, and for a
`.repo-template.json` another tool wrote, which it never overwrites; every refusal comes before
anything is written. To move a packs-only repository onto the Python/uv baseline later, delete
its `.repo-template.json` and run `update`.
Links are made only where Git ignores them: on a machine where `globals` ran, its global excludes
ignore `.agents/`, `.claude/` and `.codex/` in every repository; elsewhere the repository's own
`.gitignore` needs them, and `update` reports each link it couldn't make.

#### Personal: a repository you don't manage

In a team's repository, your skill packs and MCP servers are yours alone. `--personal` adopts it
without changing anything the team sees: nothing is committed, and `git status` stays as it was.

```bash
repo-template update /path/to/team-app --personal --pack react --pack playwright
```

- The manifest is `.git/repo-template.json`, inside the clone's own `.git` folder.
- The links it makes are listed in a repo-template block in `.git/info/exclude`, the clone's own
  ignore file, so they don't depend on the global excludes. Each line ignores only the link: a
  folder of the team's that replaces it after a pull shows as usual.
- The packs' servers go to Claude Code's local scope for this checkout (`~/.claude.json`, used
  only by you), never to `.mcp.json`, and to Codex in `.codex/config.toml`, which the block
  ignores. It goes only into a `.codex/config.toml` that holds nothing else, or one the
  repository's `.gitignore` ignores: never into one the repository tracks, or one with settings
  of your own that only your own rules might hide. If you add settings to the file later, the
  block comes out, and the file shows in `git status` like any file of yours.
- A path the repository tracks is never linked, listed or removed: a team skill with a pack
  skill's name is noted and left alone. A server the repository's `.mcp.json` defines is the
  team's, so the pack's isn't added.
- Every run checks again: a link or Codex block that Git would no longer ignore (the team
  changed its `.gitignore`) is taken out and reported.

Later runs follow the recorded profile, as with packs only. To drop packs or individual choices, use
`--remove-pack` or `--remove-skill` with `update`. To undo it entirely, set both `skill_packs`
and `individual_skills` to `[]`, run
`update` (it removes the links, the block, the Codex block and your local-scope servers), then
delete `.git/repo-template.json`; deleting it first leaves all of those behind.

It needs the top folder of a main checkout, and any run in a linked worktree of one is refused:
Git shares `info/exclude` with linked worktrees (so the Codex line applies there too), and
Claude Code keys local scope by the main checkout, so its servers show there as well, while the
skill links don't. It is refused too once the repository has a `.repo-template.json` of its own;
the error says how to undo the personal adoption first; in a sparse checkout, where a team
file outside the checkout can land on a link or the Codex file; and in a subfolder of a personal
checkout, unless that subfolder has a `.repo-template.json` of its own. `git clean -fdx` deletes
the links and the Codex file like any ignored file; `update` puts them back.

### Exit codes

| Command | `0` | `1` | `2` |
| --- | --- | --- | --- |
| `new` | created | created, but a Git or uv step failed | n/a |
| `update` | applied cleanly | an error was reported: a Git or uv step failed, or a listed skill pack isn't defined or lists a skill that isn't installed | files preserved for manual review |
| `check` | current (every path, when given several) | something would change, or an error was reported | n/a |
| `globals` | applied cleanly | an error was reported (for example an override for a missing skill, or settings that aren't valid JSON) | something was preserved: a portable setting or an MCP server entry changed or removed on this machine (reported once), a link at `~/.claude/settings.json` that repo-template didn't create, or a real folder in this repository's `.claude/skills/` mirror where a skill link belongs |
| `globals --check` | current | a link or setting would change, or something is reported for review (once: a setting changed on this machine, a link repo-template didn't create) | n/a |
| `globals --upstream` | every vendored skill and MCP pin is current | a skill changed upstream, or an MCP pin has a newer release past its cooldown | something needs review: a skill removed or moved upstream, a license text changed, a recorded commit that doesn't hold the vendored folder, or an MCP pin that was yanked, is recorded with the wrong time, or is younger than the cooldown without a `pinException` (or no longer needs one) |
| `globals --upgrade` (`130` if interrupted, after listing what it applied) | applied, or nothing to do | a skill was refused (it failed verification or the scan, or runs commands when it loads), or an error was reported | a skill was left as it is (skipped, kept though gone upstream, or with `--no-input` not named or not ready to apply unattended), or something was preserved while linking |

Every command also exits `1` with a `repo-template: error: …` line when it can't run at all: an
unknown pack, an unreadable manifest, a non-empty target for `new`, or a manifest from a newer
version. `globals --upstream` and `--upgrade` exit `3` when GitHub (or, for `--upstream`, npm or
PyPI) can't be reached or refuses a request; a repository, ref or folder that is gone (404) is
reported for that skill instead. Exit `2` otherwise means only "preserved for manual review" (and
command-line usage errors, which print the usage). When a run has both errors and preserved files, errors win and
the exit is `1`: fix what failed, rerun, then decide the preserved files.

With several paths, `check` prints one line per repository on stdout, such as
`../svc: current (0.4.1)` or `../api: 1 to create, 2 to update, 1 for review (0.3.0)` (the
version recorded in its manifest), and each error as a `repo-template: error: <path>: …` line on
stderr.

This makes the CLI easy to script, for example `repo-template check . || echo "standards drifted"`.

## What a generated repository contains

```text
my-service/
├── AGENTS.md              # purpose, boundaries, commands and working agreements for any agent
├── CLAUDE.md              # "@AGENTS.md": Claude reads the same guide as Codex
├── GLOSSARY.md            # domain terms only, kept by the domain-modeling skill
├── docs/adr/              # architecture decision records
├── README.md, CHANGELOG.md
├── pyproject.toml         # uv_build, pytest, Ruff, mypy --strict
├── src/my_service/        # __init__.py, py.typed
├── tests/test_smoke.py
├── .githooks/pre-commit   # secret scan, uv lock --check, ruff, mypy, pytest
├── .githooks/pre-push     # fills in the pull request's description after each push
├── .github/               # CI, Dependabot (uv and Actions), PR and issue templates
├── .vscode/               # interpreter, pytest, Ruff on save, tasks
├── .env.example           # .env, *.pem and *.key are ignored
├── .ai/receipt-policy.json # turns on skill receipts (see below)
└── .repo-template.json    # ownership manifest: commit it
```


## UX and interface design

Select `ux` for browser dashboards, management tools and other user interfaces, independent
of the application framework. It combines `frontend-design`, `ui-ux-pro-max`, `impeccable`
and `web-interface-guidelines`. Add it with the normal preview/apply workflow:

```bash
repo-template check . --pack ux
repo-template update . --pack ux --no-input
repo-template check .
```

Existing frontend packs and individual selections stay unchanged; add `ux` where the project
needs this broader design workflow. For a focused addition, select either new skill individually.
Use Impeccable to shape or critique the task flow, UI UX Pro Max for targeted pattern searches,
frontend-design for visual implementation, and web-interface-guidelines for the final review.
Scale the work to the task and preserve the application's existing architecture and live services.

These are vendored skills, not native plugin installations. No hooks, browser extension or engine
binary are installed by pack selection. Impeccable's launcher can download its checksum-pinned
engine when invoked; its documented fallback works from existing project context. UI UX Pro Max
uses a local Python search script: resolve it from the selected skill directory, rather than
assuming a Claude plugin root. See docs/evaluations/ux.md in the standards checkout for pinned
sources, admission findings, runtime details and verification limits. Restart the agent session
if the newly selected skills do not appear.

## The skill catalog

Global skills live in `.agents/skills/<name>/SKILL.md`, pack skills in
`.agents/packs/<name>/SKILL.md` (see below). `.claude/skills/` in this repository is a mirror of
symlinks to the global ones, so they appear when you open this repository in Claude Code.

A skill with `disable-model-invocation: true` runs only when you type `/name`, so it costs no
context until you use it. The others are listed in every session so the agent can pick them up
on its own. Claude Code's `/skill-doctor` shows each skill's per-turn context cost and how often
it is used; run it occasionally and prune what you never use.

### Browse and select packs or individual skills

```bash
repo-template globals --list packs                 # descriptions, members and pack MCP servers
repo-template globals --list skills                # descriptions; global vs repository skills
repo-template globals --list --repo .              # mark this repository's explicit selections
repo-template globals --list --json                # machine-readable catalog
repo-template update . --select                    # terminal picker, preview, then confirm
```

Listing reads the local standards catalog and changes nothing. Complete setup for your
machine profile before applying project selections.
The picker starts with existing choices. Toggle numbers or `pack:NAME` / `skill:NAME`, use
`packs`, `skills`, `all` or `/search` to browse, then `done` to preview the complete update.
`q`, EOF or Ctrl-C cancels before any writes; the final confirmation defaults to no.
Global skills are shown in listings but managed by `globals`, not the repository picker.

Scripted selection uses repeatable flags; `check` accepts the same additions and removals:

```bash
repo-template check . --pack delivery --skill code-simplification
repo-template update . --pack delivery --skill code-simplification
repo-template update . --remove-pack delivery --remove-skill code-simplification
```

`--skill` also works with `new`. Individual selections are recorded in `individual_skills`
beside `skill_packs` in the manifest. They link the complete skill directory, including its
references and scripts, but do not select sibling skills or a pack's MCP servers. Select the
pack when you need its servers or companion skills. The effective skills are the union of both
lists: removing a pack keeps individual selections, and removing an individual selection keeps
skills still supplied by a selected pack. Project-owned files and links are preserved.

For first adoption, add `--packs-only` or `--personal` to the picker or scripted update as
appropriate. Later runs remember the profile. The picker previews baseline changes too for a
full-baseline repository; it is not a skills-only update mode. `--select` needs a terminal and
cannot be combined with `--no-input`. The manifest records the CLI version that wrote it. A CLI
older than that recorded version asks you to update before it can write the project.

### Professional role recipes

Browse the professional roles with `repo-template globals --list roles`. Combine them in one
read-only preview with `repo-template globals --list roles --role ai-solutions-architect --role researcher`.
The combined line beginning `skill:source-driven-development <-` shows that both roles
supply that skill. Add `--repo .` from your project root to include its explicit selections.
Saving a project choice uses the existing `--pack` or `--skill` flags. See the
[worked walkthrough](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#apply-a-professional-role-recipe).

The opt-in `enterprise-architecture` pack groups `architecture-designer` and
`source-driven-development` for workload decisions and SDK compatibility checks.
The [professional role guide](docs/professional-roles.md) includes an Azure review worksheet,
exercises for process discovery, stakeholder updates and pilot release decisions, private and
shared adoption examples, and eight recipes for the two machine profiles.

### MCP development baseline

The `mcp` pack covers Python and TypeScript servers and clients. Use `mcp-developer` to select
an SDK and protocol path; `mcp-servers` for Python compatibility/integration; `fastmcp-server`
for upstream FastMCP authoring; `python-mcp-server-generator` for an official-SDK Python server;
and `mcp-typescript-sdk-upgrade-to-v2` only for a requested TypeScript migration.

The [development baseline](.agents/mcp-development.json) records protocol 2026-07-28 and exact
reviewed package pins. [Locked executable fixtures](examples/mcp/README.md) verify modern and
legacy clients, real transports, schemas, auth/ownership boundaries and cancellation. The
[evaluation](docs/evaluations/mcp.md) records sources, security review and validation limits.
`globals --upstream` also checks these development pins under the one-day policy; it reports
new releases for review, without upgrading applications. Revise pins and fixture locks together.

Existing `mcp` pack users receive the added skills on update. Individual selections retain their
scope. Updating machine skills does not change application SDK dependencies or enable new
protocol entry points. Existing AGENTS/workflow seeds still need manual reconciliation.
Format only project-owned files: recursive formatters must not follow installed skill symlinks.

### Engineering workflow

A typical feature moves through these skills:

```mermaid
flowchart LR
  G["/grill-with-docs<br/>stress-test the idea"] --> S["/to-spec"] --> T["/to-tickets"] --> I["/implement"] --> R["code-review"]
```

| When you want to… | Use |
| --- | --- |
| Bring a repository to this standard | `repo-template` (this repository's own skill: check, update, resolve preserved files, packs) |
| Find the right skill or flow | `/ask-matt` |
| Stress-test a plan | `grilling`, `/grill-me`, `/grill-with-docs` (also writes ADRs and glossary terms) |
| Turn a discussion into work | `/to-spec`, `/to-tickets`, `/wayfinder` (work larger than one session) |
| Build | `/implement`, `/implement-spec`, `tdd`, `prototype` |
| Simplify an implementation | `/ponytail full` (optional `dev-workflows` pack; explicit session mode) |
| Audit security with independent verification | `/security-audit` (optional `security` pack; explicit invocation) |
| Fix a hard bug or regression | `diagnosing-bugs` |
| Stop and question an approach | `/wait-what` |
| Improve structure | `/improve-codebase-architecture`, `codebase-design`, `domain-modeling` |
| Review changes | `code-review` (against repository standards and against the spec) |
| Describe a PR | `pr` |
| Manage issues | `/triage`, `/to-questionnaire` |
| Pause and resume | `/handoff`, `/claude-handoff` |
| Write | `writing-for-agents`, `/writing-fragments`, `/writing-shape`, `/writing-beats` |
| Research, learn, reflect | `research`, `/teach`, `/loop-me`, `/retro` |
| Steps only a human can do | `wizard` |

`setup-matt-pocock-skills` configures already installed workflows: tracker, triage labels and
domain-doc locations in `docs/agents/*.md`. Run it when tracker-dependent work needs missing
configuration; ordinary tests, debugging and review of a supplied spec do not need it. The local
adaptation preserves `AGENTS.md` as the authority and the `CLAUDE.md` import stub, supports local
Markdown without a remote, and keeps remote label creation separate from local configuration.
The adapted `code-review` covers the requested committed, staged, unstaged and untracked scope.

New full-baseline `AGENTS.md` files direct agents to use the `repo-template` skill and CLI
before substantial implementation or when the stack or task needs a missing capability. The
[workflow guide](docs/agents/workflow.md#equip-the-project-with-relevant-skills) explains how to
discover packs and individual skills, inspect current selections, choose useful additions,
preview with `check`, apply with `update --no-input`, and verify. Agents retain the repository's
profile and existing choices; `update --select` is for a human at a terminal. A full-profile
update also reconciles baseline files. The guide then selects one core process per task and
adds focused domain checks.

Existing full-baseline repositories get the guide when missing. Existing AGENTS and workflow
files are preserved, including older generated copies: updating the CLI does not refresh these
seeds. Merge the guide's **Equip the project with relevant skills** section into the project's
guide and add this instruction to its AGENTS:

> Use the `repo-template` skill and CLI to equip this project with relevant packs and individual
> skills. Before substantial implementation, or when the stack or task needs a missing
> capability, read [docs/agents/workflow.md](docs/agents/workflow.md) for discovery, preview,
> application and verification within the user's authorized scope.

Packs-only and personal adoption create neither document; keep team instructions intact and
use the global `repo-template` skill for personal selection.

For Ponytail, add `dev-workflows` with `repo-template update <repo> --pack dev-workflows`,
then invoke `/ponytail full` to favor the smallest complete change. `lite` presents the smaller
option, and `ultra` also challenges unnecessary scope. Say "stop ponytail" to end the mode.
The template vendors the standalone skill with explicit invocation; its plugin hooks, dashboard
and review/audit companions are not included.

The [full Pocock/Addy evaluation](docs/skill-evaluation.md) retains Pocock's core workflow and
selects eight Addy-derived skills, adapted for portability and this baseline's boundaries:

| Pack | Added capability |
| --- | --- |
| `delivery` | `constraint-driven-development`, `source-driven-development`, `shipping-and-launch`: measurable checks, version-sensitive implementation evidence and release readiness |
| `performance` | `performance-optimization`: matched measurements, profiling and source-only web audits that do not invent runtime scores |
| `api` | `api-and-interface-design`: compatibility and atomic idempotency/retry contracts |
| `sre` | `observability-and-instrumentation`: feature telemetry, bounded labels and end-to-end verification |
| `dev-workflows` | `code-simplification`, `deprecation-and-migration`: behavior-preserving refactoring and phased retirement/recovery |

Add packs with `repo-template update <repo> --pack delivery --pack performance` as needed.
Existing `api`, `sre` and `dev-workflows` users receive additions on their next `update`.
These are self-contained MIT-derived skills with pinned provenance; upstream commands, hooks
and persona installations are not required. The nine Addy command goals map to our selected
skills in the evaluation; `/spec`, `/build`, `/webperf` and `/ship` are not installed aliases.
Release readiness reports evidence and a rollout/recovery plan; it does not deploy.
The SRE pack's `monitoring-expert` also corrects raw-path metric labels and alert aggregation
found during comparison. Experimental Pocock skills retain their existing explicit invocation;
the workflow guide identifies them so availability is not mistaken for a default recommendation.

For Cloudflare's security audit, add `security` with
`repo-template update <repo> --pack security`, then explicitly invoke `/security-audit` and
state the paths to audit, a `quick`, `standard` (default), or `deep` profile, and a maximum
number of agent invocations. For example: `/security-audit Audit ./src using the quick profile,
with at most 12 agent invocations, and write reports to ~/audits/my-project`. A quick or scoped
run reports partial coverage. The pack's `security-reviewer` remains available for routine reviews.

Full audits require Node.js and an agent with subagents. They track coverage, independently
verify findings, and validate JSON records before producing Markdown reports. Reports default
to `~/security-audit-skill/<repo-name>/run-<N>` outside the target. Running target code additionally
requires an OS-enforced sandbox with external networking disabled, an empty allowlisted
environment, read-only source/toolchain, scratch-only writes, and resource/time limits.
The skill provides instructions and validators, not that sandbox: missing execution or artifact
promotion controls leave affected findings as `needs_validation`. Source review can still proceed.
The workflow reviews local source and isolated fixtures; it does not probe deployed services.

`git-guardrails-claude-code` is frozen upstream with two known bypasses (`git -C <dir> push`, and
no blocking at all without `jq`), so treat it as a reminder, not a guarantee.

### Skill packs: domain skills only where they apply

A skill's description is listed in every session, so a LangChain skill costs context in a repository
that has nothing to do with LangChain, and its broad triggers can fire there. Skills that only make
sense in some repositories are grouped into packs in `.agents/skill-packs.json`, and live in
`.agents/packs/` rather than `.agents/skills/`. `globals` doesn't link them into `~/.claude/skills`,
and Codex, which reads `~/.agents/skills` on its own, never sees them there; a repository opts in
instead:

```bash
repo-template new my-agent --pack langchain        # start with a pack
repo-template update /path/to/repo --pack gradio   # add one later (also applies the baseline)
```

The pack is recorded under `skill_packs` in `.repo-template.json`, and `update` links each of its
skills into the repository's `.claude/skills/` (for Claude Code) and `.agents/skills/` (for Codex),
as links to `~/.agents/packs/`. To drop a pack, use `update --remove-pack NAME`; links no
remaining pack or individual selection supplies are removed. Other content stays untouched. Links from before pack skills
moved to `.agents/packs/` are repointed by the next `update`. On another machine, `update`
recreates the links. If `skill_packs` lists a pack that `skill-packs.json` no longer defines
(renamed, or a machine that hasn't pulled), `update` reports it and removes no links at all, since
it can't tell which ones belonged to that pack.

`update` only makes links it can own, and reports the rest for you to decide:

- A link is made only where Git ignores it (generated repositories ignore both folders), so a
  link to this machine's catalog is never committed.
- A file, a folder, or a link it didn't make (such as `npx skills add` leaves) keeps its name.
- Nothing is linked into a folder that resolves outside the repository, or into the catalog
  (a repository whose `.agents` is a link to `~/.agents`); `check` keeps reporting it.
- Codex reads a repository's `.agents/skills` from the Git root down to the folder it runs in.
  Without a `.git` folder (`new --no-git`) it sees pack skills only when run from the root.

A skill can belong to several packs; it's linked once. A skill lives in `.agents/packs/` exactly
when some pack lists it, and integrity says which `git mv` to run when that changes.

Two packs can exclude each other (`"excludes": [...]` on either one; it holds both ways, and the
two share no skill). `new`, `check` and `update` refuse a selection that would bring both into a
repository, through the packs or an individual skill from either, before changing anything, and
`globals --list` shows each pack's exclusions. `playwright` and `stagehand` exclude each other,
so a repository has one browser stack; switch in one command:

```bash
repo-template update /path/to/repo --pack stagehand --remove-pack playwright
```

Packs with no server are plain skill groups. `retrieval` covers search end to end: lexical
(`bm25-tuning`), semantic and hybrid with rank fusion (`hybrid-search`, `reranking`), index
choice and compression (`ann-algorithms`, `vector-quantization`), Postgres with pgvector and
`pg_textsearch` (the two Timescale skills, shared with `databases`), and evaluation
(`evaluate-rag`, `rag-evaluation`, with `rag-architect` for the overall design).
`prompt-optimization` measures and improves prompts: `promptfoo-evals` for assertion-based
evals in CI, the DSPy skills and `gepa-optimize-anything` for metric-driven optimization, and
`reasoning-model-prompting` for choosing and prompting instant versus reasoning models.
`agent-patterns` holds `agent-architecture`, a framework-neutral design and audit skill;
`algorithms` holds Big-O analysis and data-structure choice; `librechat` is the LibreChat
counterpart of `openwebui`, with LibreChat's own docs skill, an operator skill and
`librechat-agents` for its SDK and tool registries.
`pragmatic-design` is for deciding how much to design: `seventy-two-percent-plan` writes a
one-page plan that settles the one-way doors (runtime, store kind, hosting shape, contract,
identifiers) with boring choices, declares the data disposable and the downtime tolerance,
lists what is deliberately skipped with the trigger to add it, and sketches the hardening path
a larger team would take; `the-fool` runs the pre-mortem on it.
`knowledge-graph` covers a graph from text end to end: `ontology-building` and `kg-builder`
for the schema and the build, `knowledge-graph-extraction` for an evidence-anchored pipeline
with a gold-set harness, and `graph-rag` for deciding whether graph retrieval is worth having
and proving it against vector search at equal budget (`graphrag` and `lightrag` are the tool
skills). `taxonomy` is for controlled vocabularies: `taxonomy-design` to build and govern one
(with a SKOS check), `taxonomy-classification` to file content under it with evidence.
`neo4j` holds Neo4j's own skills for Cypher, modeling, Graph Data Science, vector indexes and
GraphRAG; no server comes with it.

### Try the taxonomy checker

From the root of this standards checkout, run the bundled example with the locked RDFLib dependency:

```bash
uv run --locked python .agents/packs/taxonomy-design/scripts/skos_check.py .agents/packs/taxonomy-design/references/document-types.ttl
```

Expect `3 concepts, 0 errors, 0 warnings`. Replace the final path with your own taxonomy
in Turtle format (`.ttl`) and add `--json` for a machine-readable report.

### MCP servers: global and per pack

GitHub is a global server for Claude Code and Codex, using
`https://api.githubcopilot.com/mcp/readonly`. Both clients read `GITHUB_PERSONAL_ACCESS_TOKEN`
from their process environment; the catalog stores only the variable name. `globals` disables
the managed Claude GitHub plugin to avoid duplicates while preserving machine-owned overrides.
The endpoint filters out write tools; choose a least-privilege read-only token for the intended
personal or work account too. Authentication is separate from `gh auth`; a repository `.env`
is not loaded automatically. A clean standards check verifies configuration, not a live login.

`github-workflow` and `github-issues` are global skills alongside `pr`, `code-review` and
`github-actions-hardening`. They use available MCP reads and task-authorized `gh` writes.
See [machine authentication](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#github-mcp-authentication).

`.agents/mcp-servers.json` defines each MCP server once: what it runs (a pinned `npx`/`uvx`
package, a server this repository holds, or a URL), for which clients, which of its tools are denied, and why it's here. A
**global** server is installed on every machine by `globals`; a **pack** server comes with a
pack (`"mcp": [...]` in `.agents/skill-packs.json`, optionally with extra `--flag` values).

The catalog refuses what it can't vouch for:

- a command other than `npx` or `uvx`, and args that don't run the pinned package first
  (`npx -y package@version`, `uvx --from package==version <tool>`): no `--package`, `--with`
  or `--index` that would run something else. The one other command is `repo-template-mcp`,
  with a single argument: a folder in `servers/` holding a `pyproject.toml` and `uv.lock`;
- a pin less than one day old without a `pinException` giving the reason: `globals --check`
  reports it, `globals` and `update` don't install that server, and `--upstream` says when an
  exception can go;
- a flag that widens access (`--dangerously-*`, `--insecure-*`, a `--transport` other than
  stdio, a value after `--read-only`), and pack args other than the flags the server lists in
  `packArgs` (so a pack can add `--namespace`, never undo `--read-only`);
- a tenant, subscription or client ID (a GUID, `AZURE_SUBSCRIPTION_ID`, `--subscription`):
  each machine has its own, through `az login` or its environment;
- anything that looks like a secret: env names like `*_TOKEN`, `*_PAT` or `*AUTH*`, secret-like
  flags or values in args (pack args included), and credentials or a query in a URL. Servers
  are read-only and contain no secret values. The sole authentication exception is GitHub’s
  `bearerTokenEnv` reference to `GITHUB_PERSONAL_ACCESS_TOKEN` at its fixed global read-only URL.

| Where | Claude Code | Codex |
| --- | --- | --- |
| global | user scope (`~/.claude.json`), through `claude mcp add-json --scope user` | `~/.codex/config.toml` |
| pack | the repository's `.mcp.json` (committed; Claude Code asks before it starts one) | the repository's `.codex/config.toml` (ignored by Git; Codex reads it only in a project you trust) |
| pack, personal repository | local scope for that checkout (`~/.claude.json`), through `claude mcp add-json --scope local` | the repository's `.codex/config.toml`, as above |

- Each client gets its own rendering. Claude Code gets `${NAME:-default}` for each default, so
  a machine can override it by exporting `NAME`; Codex expands nothing, so it gets the value.
- A pinned `npx` server runs with `npm_config_before` set to its pin's date and an npm cache of
  its own, so the one-day cooldown covers its dependencies on a first install too.
- A denied tool is denied in both clients: as `mcp__*__<tool>` in the portable settings (the
  catalog check fails if one is missing) and as `disabled_tools` in Codex. A tool an optional
  server `allow`s is denied server by server instead (`mcp__<server>__<tool>`), since a glob
  would deny it there too, and the optional server's call is a portable `permissions.ask` rule.
- repo-template owns each entry by name and by a digest of what it wrote, recorded in
  `~/.repo-template/globals-state.json` for global servers (and, under
  `claude_mcp:local:<checkout>`, a personal repository's) and under `mcp_servers` in a
  repository's `.repo-template.json` for pack servers. An entry changed by hand is kept and
  reported once, one removed stays removed, and one no longer in the catalog (or that no pack
  uses) is removed only if it is unchanged. In a repository the kept and removed entries are
  recorded under `mcp_kept`; delete a name there to have repo-template manage it again (for a
  personal repository, delete `.git/repo-template.json` and adopt it again with `--personal`:
  a new adoption starts its record afresh). A config file that is gone
  (a new machine, a reset) starts fresh. `--check` reads the configs and runs nothing.
- In Codex's file, only a `[mcp_servers.<name>]` table is taken over; the same server written
  as an inline table or dotted keys is left as it is. A symlinked `~/.codex/config.toml` is
  written through. With `CLAUDE_CONFIG_DIR` set elsewhere, Claude Code's servers are skipped:
  it wouldn't read the deny rules in `~/.claude/settings.json`.
- An entry repo-template doesn't own that runs a server this client gets from it globally (the
  same URL or package) gets a note with the command that removes it.
- `.mcp.json` and `.codex/config.toml` can be taken over by listing them in `project_owned`. A
  `.codex` that is a link out of the repository is left alone, and while a listed pack isn't
  defined (renamed, or not pulled yet) neither file changes.

The `playwright` server replaces the `playwright` plugin, which the portable settings now turn
off: the plugin runs `@playwright/mcp@latest` with a persistent profile. The server and the
`playwright-cli` skill belong to the `playwright` pack, not the globals, so a repository chooses
Playwright: `repo-template update . --pack playwright`. The server runs with every optional
capability (`--caps=vision,pdf,devtools,network,storage,testing,config`); its
`browser_run_code_unsafe` tool, which runs code in the server's own process, stays denied.
`globals` removes the global copies an earlier release installed (Claude Code's user-scope
`playwright` entry, Codex's `[mcp_servers.playwright]` table and the `playwright-cli` skill
link), leaving any you changed by hand.

A pack can offer an optional, write-capable server (`"optIn": true, "access": "write"`) that
reaches a repository only on a machine granted it. The playwright pack's `playwright-unsafe` is
the same pinned server with `browser_run_code_unsafe` allowed, which runs code in the server's
own process, so it can do anything this machine's user can:

```bash
repo-template globals --allow-write-mcp playwright-unsafe    # this machine only
repo-template update /path/to/repo                           # each repository with the pack
repo-template globals --revoke-write-mcp playwright-unsafe   # then update each one again
```

`update` writes it to Claude Code's local scope for that checkout and to the ignored
`.codex/config.toml`, never to the committed `.mcp.json` or the manifest, so nobody else's
checkout changes; it records the entry in `~/.repo-template/globals-state.json` and removes it
once the grant or the pack is gone. Claude Code asks before every `browser_run_code_unsafe` call;
in Codex its own approval policy applies. It runs a browser of its own beside the `playwright`
server's, so browse in `playwright-unsafe` when run-code needs to see the page. `globals` never
installs it on its own, and stagehand repositories, which can't have the playwright pack, never
get it.

A server this repository holds lives in `servers/NAME`, a uv project with its own lockfile, and
runs as `repo-template-mcp NAME`: a command installed beside `repo-template` that runs
`uv run --locked` in that folder of the standards checkout `~/.agents` links to. A committed
`.mcp.json` names only the command and the server, never a path on one machine; the lockfile is
the pin, and its `exclude-newer` keeps the cooldown. `codex.env_vars` lists the variables Codex
passes through from the machine's environment (Claude Code passes its whole environment), so
the values stay on the machine.

The `stagehand` pack runs Stagehand self-hosted. Its `stagehand` server is
`servers/stagehand-mcp`: Stagehand's act, extract and observe, with navigation, snapshots and
screenshots, on a headless local Chrome with a fresh profile, or the Chrome at
`STAGEHAND_CDP_URL`, answered by the OpenAI-compatible model at `STAGEHAND_MODEL_BASE_URL`
(`STAGEHAND_MODEL`, and `STAGEHAND_MODEL_API_KEY` if it needs one), each set on the machine.
It has no Browserbase code path, and a Chrome it launches can't resolve browserbase.com.
Without a model, navigation, snapshots and screenshots still work, and the model tools say
what to set. `stagehand-docs` searches Stagehand's docs, with its feedback tool denied. Run
its tests with `uv run --project servers/stagehand-mcp pytest servers/stagehand-mcp`.

The `figma` pack connects Figma's own remote server, `https://mcp.figma.com/mcp`, which each
person signs in to once per client: `/mcp` in Claude Code, `codex mcp login figma` in Codex.
Nothing is stored, and a personal access token can't sign it in; `FIGMA_TOKEN` is for
publishing Code Connect mappings. Its `figma` server reads: design context and code for a
linked frame, variables, screenshots, outlines, library search and Code Connect maps. Claude
Code denies its 15 write tools on that server, and Codex gets an allowlist of the 19 read tools
Figma documents. Those write tools (`use_figma`, which edits the canvas through the Plugin API,
and the tools that create files, turn web UI into layers, upload assets, generate images or
save Code Connect mappings) are offered by the optional `figma-write`, which works like
`playwright-unsafe`: `globals --allow-write-mcp figma-write`, then `update` in each repository
with the pack, and Claude Code asks before every write. Weave's run tools are denied everywhere.
If Figma's own plugin is installed by hand, Claude Code asks before each of its write tools
too. The pack's skills are `figma-workspace` (Moore's Sandbox, Dev and Prod folders, the library
release, and the one-time setup) and `figma-implement-design` (design to code with the read
tools, and Code Connect). A Dev or Full seat gets 200 calls a day on Professional; View and
Collab seats get 20 a month.

The `mongodb` pack runs MongoDB's official server, `mongodb-mcp-server`, pinned and started
in its read-only mode, so only its read, connect and metadata tools exist in the session: list
databases, collections, indexes and schemas, `find`, `aggregate`, `count`, `explain`, and the
search-index listings the `mongodb-search-and-ai` skill asks for; create, update and delete
tools are never registered, and telemetry is off. The deployment comes from
`MDB_MCP_CONNECTION_STRING` on the machine (Codex passes it through `codex.env_vars`), or
from the `connect` tool in a session; the committed `.mcp.json` holds no connection string.
Use a database user with read-only roles too: the flag is the server's guardrail, the role is
the boundary.

### Selective Superpowers guidance

`review-feedback` handles incoming findings in `dev-workflows`; `skill-evaluation` compares
skill outcomes in `agent-evals`. Both can be selected individually. Existing global
implementation, diagnosis and TDD skills keep their names, with durable progress for substantial
tasks, evidence-based completion, focused tracing/waits and reuse of agreed test seams.
The [evaluation and selection](docs/evaluations/superpowers.md) records the source decisions.
No Superpowers plugin or universal lifecycle router is installed. After updating the machine
catalog, reconcile existing pack users with `repo-template check .` and
`repo-template update . --no-input`; individual choices stay individual. Existing workflow
seed files are preserved, so merge relevant guidance manually. Format project files only,
avoiding installed skill symlinks.

### Catalog: every skill, where it applies, and where it comes from

Generated by `repo-template globals` from the lock, the packs and `.agents/skill-sources.json`
(the full license texts are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). "Global" skills
are linked on every machine; repository skills are linked where the skill or its pack is selected.
Every vendored
skill is byte for byte the upstream folder in the lock, which `globals --check` and the tests
verify, and its Source links to the upstream commit recorded for that folder. The one sanctioned
difference is the frontmatter fields an override changes, which are marked in the SKILL.md
itself.

<!-- >>> repo-template catalog: generated by `repo-template globals`; don't edit -->
| Pack | What it's for | Skills |
| --- | --- | --- |
| `agent-evals` | Agent and skill evaluations: outcome-based comparisons, regression scenarios, controlled trials, Harbor verifiers and calibration. | `eval-engineering`, `langsmith-dataset`, `langsmith-evaluator`, `langsmith-experiment-diagnosis`, `langsmith-online-eval-engineering`, `langsmith-trace`, `skill-evaluation` |
| `agent-patterns` | Framework-neutral agent design: workflow versus agent, the core patterns, requirements discovery, and auditing an existing agent's architecture. | `agent-architecture` |
| `algorithms` | Algorithms and data structures: Big-O analysis of code, lowering complexity, and choosing a data structure for the operations needed. | `complexity-analyzer`, `data-structure-selector` |
| `api` | API contracts, compatibility and retry/idempotency semantics, REST/OpenAPI resources, and GraphQL schemas, resolvers and federation. | `api-and-interface-design`, `api-designer`, `graphql-architect` |
| `atlassian` | Jira and Confluence through an Atlassian MCP server. It needs a sign-in, so connect one yourself (such as the Atlassian plugin); the pack ships none. | `atlassian-mcp` |
| `azure` | Azure: prepare, validate and deploy with azd, diagnostics, resource lookup, Storage, App Insights, Entra app registration and azure-identity. | `appinsights-instrumentation`, `azure-deploy`, `azure-diagnostics`, `azure-identity-py`, `azure-identity-ts`, `azure-prepare`, `azure-resource-lookup`, `azure-storage`, `azure-validate`, `entra-app-registration` |
| `azure-devops` | Copilot workflows for Azure Boards, Azure Repos pull requests and Azure Pipelines. | `azure-boards`, `azure-pipelines-triage`, `azure-repos-review`, `copilot-workspace` |
| `cli` | Command-line tools: subcommands and flags, interactive prompts, progress output and shell completion. | `cli-developer` |
| `databases` | PostgreSQL and SQL: writing and reviewing queries, schema and index design, execution plans and tuning, pgvector indexes and hybrid text search. | `database-optimizer`, `pgvector-semantic-search`, `postgres-hybrid-text-search`, `postgres-pro`, `sql-pro` |
| `delivery` | Quality constraints, version-verified implementation and release readiness. Complements the core spec, plan, implementation, testing and review workflows; readiness does not deploy. | `constraint-driven-development`, `shipping-and-launch`, `source-driven-development` |
| `dev-workflows` | Optional workflows for code review, debugging, tests, architecture and ADRs, requirements, secure full-stack features, behavior-preserving simplification, and deprecation or schema migration. They overlap global skills, so add the pack only where requested. Ponytail runs only when explicitly invoked. Includes evidence-based handling of incoming review feedback. | `architecture-designer`, `code-reviewer`, `code-simplification`, `debugging-wizard`, `deprecation-and-migration`, `feature-forge`, `fullstack-guardian`, `ponytail`, `review-feedback`, `test-master`, `the-fool` |
| `enterprise-architecture` | Architecture decisions and version-sensitive SDK reviews using workload constraints, alternatives and primary sources. | `architecture-designer`, `source-driven-development` |
| `fastapi` | FastAPI services for agents: tests, lifespan, auth, CORS, Open WebUI tool servers, and an OpenAI-compatible chat endpoint in front of a graph. | `fastapi-expert`, `fastapi-services` |
| `figma` | Figma for designers and developers: Figma's read-only MCP server, an optional write server for the canvas, and Moore's Figma space (Sandbox, Dev, Prod) and design-to-code workflow | `figma-implement-design`, `figma-workspace` |
| `foundry` | Microsoft Foundry: agents, models, evaluation and the Foundry SDK, through the Azure MCP foundry tools. | `azure-ai`, `azure-ai-projects-ts`, `foundry-langchain`, `microsoft-foundry` |
| `golang` | Go services: goroutines and channels, interfaces and generics, gRPC or REST, testing and pprof. | `golang-pro` |
| `gradio` | Building Gradio apps and calling Gradio apps through their API | `frontend-design`, `gradio`, `hf-gradio` |
| `knowledge-graph` | Knowledge graphs from text and retrieval over them: ontology design, evidence-anchored extraction, entity resolution, provenance, graph RAG design with an equal-budget evaluation, and the Microsoft GraphRAG and LightRAG tools. | `graph-rag`, `graphrag`, `kg-builder`, `knowledge-graph-extraction`, `lightrag`, `ontology-building` |
| `langchain` | LangChain, LangGraph, Deep Agents and LangSmith (langchain-ai/langchain-skills) | `deep-agents-core`, `deep-agents-memory`, `deep-agents-orchestration`, `deepagents-python-quickstart`, `deepagents-typescript-quickstart`, `ecosystem-primer`, `langchain-dependencies`, `langchain-fundamentals`, `langchain-middleware`, `langchain-python-quickstart`, `langchain-rag`, `langchain-typescript-quickstart`, `langgraph-cli`, `langgraph-fundamentals`, `langgraph-human-in-the-loop`, `langgraph-persistence`, `langgraph-python-quickstart`, `langgraph-typescript-quickstart`, `managed-deep-agents` |
| `librechat` | LibreChat as the chat front end: librechat.yaml, custom endpoints, MCP servers, agents and deployment; the @librechat/agents SDK and tool registries. | `librechat`, `librechat-agents`, `librechat-docs` |
| `local-inference` | Local models on a workstation GPU: vLLM, llama.cpp and Ollama, recipes, memory sizing, benchmarks, and Meta Muse Glimmer. | `hf-mem`, `huggingface-local-models`, `llama-app`, `llama-cpp`, `local-model-serving`, `model-recipes`, `muse-glimmer`, `vllm-bench-serve` |
| `mcp` | Develop Python and TypeScript MCP servers and clients: current protocol, FastMCP, official SDKs, migration, auth, real transports and compatibility tests. | `fastmcp-server`, `mcp-developer`, `mcp-servers`, `mcp-typescript-sdk-upgrade-to-v2`, `python-mcp-server-generator` |
| `ml-engineering` | Machine-learning engineering: training pipelines and experiment tracking, fine-tuning with LoRA or QLoRA, RAG systems, and prompt design and evaluation. | `fine-tuning-expert`, `ml-pipeline`, `prompt-engineer`, `rag-architect` |
| `mongodb` | MongoDB: schema design patterns, query and index optimization, Atlas Search, Atlas Vector Search and hybrid search, with the official MCP server in read-only mode. | `mongodb-query-optimizer`, `mongodb-schema-design`, `mongodb-search-and-ai` |
| `neo4j` | Neo4j, from its official skills: Cypher 25, graph data modeling, Graph Data Science algorithms, vector indexes, GraphRAG retrievers and document import. | `neo4j-cypher-skill`, `neo4j-document-import-skill`, `neo4j-gds-skill`, `neo4j-graphrag-skill`, `neo4j-modeling-skill`, `neo4j-vector-index-skill` |
| `openwebui` | Open WebUI as the chat front end for your own agents: connections, Pipes, Tools, Filters, tool servers and deployment. | `frontend-design`, `openwebui` |
| `performance` | Measured browser, service, database and memory performance: matched baselines, profiling, experiment records and honest source-only audits. Uses available tools; ships no MCP server. | `performance-optimization` |
| `playwright` | Playwright, complete: drive a real browser through the Playwright MCP server (every optional capability) or the playwright-cli skill, and write, debug and read traces of end-to-end tests. | `playwright-best-practices`, `playwright-cli`, `playwright-expert`, `playwright-trace` |
| `pragmatic-design` | Right-sized design for one use case: the 72% plan (appetite, one-way doors, boring technology, disposable data, a deliberately-skipped list and a hardening path), with a pre-mortem to stress-test it. | `seventy-two-percent-plan`, `the-fool` |
| `prompt-optimization` | Prompt evaluation and optimization: promptfoo evals, DSPy programs, metrics and GEPA, GEPA for any text artifact, and prompting reasoning versus instant models. | `dspy-evaluation-harness`, `dspy-fundamentals`, `dspy-gepa-optimizer`, `gepa-optimize-anything`, `prompt-engineer`, `promptfoo-evals`, `reasoning-model-prompting` |
| `react` | React and shadcn/ui front ends; with the langchain pack, LangGraph useStream chat UIs. | `frontend-design`, `react-expert`, `react-native-expert`, `shadcn`, `vercel-composition-patterns`, `vercel-react-best-practices`, `web-interface-guidelines` |
| `retrieval` | Search and retrieval: BM25 and lexical tuning, semantic and hybrid search with rank fusion, reranking, ANN index selection and quantization, pgvector, and retrieval evaluation. | `ann-algorithms`, `bm25-tuning`, `evaluate-rag`, `hybrid-search`, `pgvector-semantic-search`, `postgres-hybrid-text-search`, `rag-architect`, `rag-evaluation`, `reranking`, `vector-quantization` |
| `security` | Secure coding and security review: authentication and authorization, input validation, the OWASP Top 10, and audit reports with remediation. Cloudflare security-audit adds coverage tracking and independent finding verification; runs only when explicitly invoked. | `secure-code-guardian`, `security-audit`, `security-reviewer` |
| `spring-boot` | Spring Boot 3 services: REST controllers, Spring Security 6, Spring Data JPA and WebFlux. | `spring-boot-engineer` |
| `sre` | Reliability: SLOs, incidents, feature instrumentation, bounded metrics, logs, tracing, alert/runbook verification, and chaos experiments. | `chaos-engineer`, `monitoring-expert`, `observability-and-instrumentation`, `sre-engineer` |
| `stagehand` | Stagehand browser automation, self-hosted on your own Chrome and model: Stagehand v4 code (act, extract, observe), this repository's stagehand MCP server, and the browse CLI. Excludes the playwright pack. | `stagehand`, `stagehand-browse` |
| `taxonomy` | Taxonomies, controlled vocabularies and ontologies: design and governance, SKOS encoding with a validation script, classifying content against a taxonomy with evidence, and ontology building, review and refactoring. | `ontology-building`, `taxonomy-classification`, `taxonomy-design` |
| `typescript` | TypeScript repositories (deep-module boundaries, shoehorn test data) | `migrate-to-shoehorn`, `setup-ts-deep-modules`, `typescript-pro` |
| `ux` | Framework-neutral UX and interface design: task flows, hierarchy, accessibility, visual direction, searchable patterns and rendered review. | `frontend-design`, `impeccable`, `ui-ux-pro-max`, `web-interface-guidelines` |
| `vision` | Computer vision in Python: OpenCV, and Meta SAM 3 segmentation. | `opencv-python`, `sam3` |

| Skill | Where | Source | License | Notes |
| --- | --- | --- | --- | --- |
| `agent-architecture` | pack `agent-patterns` | [github/awesome-copilot](https://github.com/github/awesome-copilot/tree/a255a193d1318e5a9ca3e9e575897f9a7845c099/skills/agent-architecture) | MIT |  |
| `ann-algorithms` | pack `retrieval` | [claude-dev-suite/claude-dev-suite](https://github.com/claude-dev-suite/claude-dev-suite/tree/fd177d06f6bbb35c4474529e197a93fd24f5d16d/skills/vector-stores/ann-algorithms) | MIT |  |
| `api-and-interface-design` | pack `api` | this repository | MIT | derived from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/api-and-interface-design) |
| `api-designer` | pack `api` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/api-designer) | MIT |  |
| `appinsights-instrumentation` | pack `azure` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/5aa6e04819634ca4945ef57d6aa059eb4f5944e7/skills/appinsights-instrumentation) | MIT |  |
| `architecture-designer` | pack `dev-workflows`, pack `enterprise-architecture` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/architecture-designer) | MIT |  |
| `ask-matt` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336/skills/engineering/ask-matt) | MIT | runs only as `/ask-matt` |
| `atlassian-mcp` | pack `atlassian` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/63a6720222acfe0311422568ed9e65262107c64d/skills/atlassian-mcp) | MIT |  |
| `azure-ai` | pack `foundry` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/5aa6e04819634ca4945ef57d6aa059eb4f5944e7/skills/azure-ai) | MIT |  |
| `azure-ai-projects-ts` | pack `foundry` | [microsoft/skills](https://github.com/microsoft/skills/tree/fc164ba1d7a0c10377dbcc1c9ac07253b9329fdb/.github/plugins/azure-sdk-typescript/skills/azure-ai-projects-ts) | MIT |  |
| `azure-boards` | pack `azure-devops` | this repository | MIT |  |
| `azure-deploy` | pack `azure` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/5aa6e04819634ca4945ef57d6aa059eb4f5944e7/skills/azure-deploy) | MIT | description overridden |
| `azure-diagnostics` | pack `azure` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/5aa6e04819634ca4945ef57d6aa059eb4f5944e7/skills/azure-diagnostics) | MIT | description overridden |
| `azure-identity-py` | pack `azure` | [microsoft/skills](https://github.com/microsoft/skills/tree/fc164ba1d7a0c10377dbcc1c9ac07253b9329fdb/.github/plugins/azure-sdk-python/skills/azure-identity-py) | MIT |  |
| `azure-identity-ts` | pack `azure` | [microsoft/skills](https://github.com/microsoft/skills/tree/fc164ba1d7a0c10377dbcc1c9ac07253b9329fdb/.github/plugins/azure-sdk-typescript/skills/azure-identity-ts) | MIT |  |
| `azure-pipelines-triage` | pack `azure-devops` | this repository | MIT |  |
| `azure-prepare` | pack `azure` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/9bbcb2e7188e02dab5cc47d981f34f38a2d0419d/skills/azure-prepare) | MIT | description overridden |
| `azure-repos-review` | pack `azure-devops` | this repository | MIT |  |
| `azure-resource-lookup` | pack `azure` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/5aa6e04819634ca4945ef57d6aa059eb4f5944e7/skills/azure-resource-lookup) | MIT | description overridden |
| `azure-storage` | pack `azure` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/5aa6e04819634ca4945ef57d6aa059eb4f5944e7/skills/azure-storage) | MIT | description overridden |
| `azure-validate` | pack `azure` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/5aa6e04819634ca4945ef57d6aa059eb4f5944e7/skills/azure-validate) | MIT | description overridden |
| `bm25-tuning` | pack `retrieval` | [claude-dev-suite/claude-dev-suite](https://github.com/claude-dev-suite/claude-dev-suite/tree/fd177d06f6bbb35c4474529e197a93fd24f5d16d/skills/retrieval/bm25-tuning) | MIT |  |
| `chaos-engineer` | pack `sre` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/chaos-engineer) | MIT |  |
| `claude-handoff` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336/skills/in-progress/claude-handoff) | MIT | runs only as `/claude-handoff` |
| `cli-developer` | pack `cli` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/cli-developer) | MIT |  |
| `code-documenter` | global | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/code-documenter) | MIT |  |
| `code-review` | global | this repository | MIT | derived from [mattpocock/skills](https://github.com/mattpocock/skills/tree/59db609eb1e18aaf59b63284d0e52255aff0c63c/skills/engineering/code-review) |
| `code-reviewer` | pack `dev-workflows` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/code-reviewer) | MIT |  |
| `code-simplification` | pack `dev-workflows` | this repository | MIT | derived from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/code-simplification) |
| `codebase-design` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/d80fa0f4ebe0c5714af0adf8670336065233ecc6/skills/engineering/codebase-design) | MIT |  |
| `complexity-analyzer` | pack `algorithms` | [a5c-ai/babysitter](https://github.com/a5c-ai/babysitter/tree/feb68abe397acc14f32b34984975c48fedba2b33/library/specializations/algorithms-optimization/skills/complexity-analyzer) | MIT |  |
| `compose-gpu-serving` | global | this repository | MIT |  |
| `constraint-driven-development` | pack `delivery` | this repository | MIT | derived from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/constraint-driven-development) |
| `copilot-workspace` | pack `azure-devops` | this repository | MIT |  |
| `data-structure-selector` | pack `algorithms` | [a5c-ai/babysitter](https://github.com/a5c-ai/babysitter/tree/feb68abe397acc14f32b34984975c48fedba2b33/library/specializations/algorithms-optimization/skills/data-structure-selector) | MIT | description overridden |
| `database-optimizer` | pack `databases` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/database-optimizer) | MIT |  |
| `debugging-wizard` | pack `dev-workflows` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/debugging-wizard) | MIT |  |
| `deep-agents-core` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/d00eed0bf1b3debfb8e248f98037da7ad07a0972/config/skills/deep-agents-core) | MIT |  |
| `deep-agents-memory` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/d00eed0bf1b3debfb8e248f98037da7ad07a0972/config/skills/deep-agents-memory) | MIT |  |
| `deep-agents-orchestration` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/d00eed0bf1b3debfb8e248f98037da7ad07a0972/config/skills/deep-agents-orchestration) | MIT |  |
| `deepagents-python-quickstart` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/514d17f139972d4513c4c01c799881a381567159/config/skills/deepagents-python-quickstart) | MIT |  |
| `deepagents-typescript-quickstart` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/514d17f139972d4513c4c01c799881a381567159/config/skills/deepagents-typescript-quickstart) | MIT |  |
| `deprecation-and-migration` | pack `dev-workflows` | this repository | MIT | derived from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/deprecation-and-migration) |
| `diagnosing-bugs` | global | this repository | MIT | derived from [mattpocock/skills](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336/skills/engineering/diagnosing-bugs); derived from [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging/root-cause-tracing.md) |
| `docker-build-strategies` | global | [docker/skills](https://github.com/docker/skills/tree/f79172733725e2fd236343ee7b963c446ed85d09/skills/docker-build-strategies) | Apache-2.0 | description overridden |
| `docker-compose-patterns` | global | [docker/skills](https://github.com/docker/skills/tree/f79172733725e2fd236343ee7b963c446ed85d09/skills/docker-compose-patterns) | Apache-2.0 | description overridden |
| `docker-destructive-guardrails` | global | [docker/skills](https://github.com/docker/skills/tree/f79172733725e2fd236343ee7b963c446ed85d09/skills/docker-destructive-guardrails) | Apache-2.0 | description overridden |
| `domain-modeling` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/d80fa0f4ebe0c5714af0adf8670336065233ecc6/skills/engineering/domain-modeling) | MIT |  |
| `dspy-evaluation-harness` | pack `prompt-optimization` | [intertwine/dspy-agent-skills](https://github.com/intertwine/dspy-agent-skills/tree/623dca091e43c9c6485ffff066f60639354ec591/skills/dspy-evaluation-harness) | MIT |  |
| `dspy-fundamentals` | pack `prompt-optimization` | [intertwine/dspy-agent-skills](https://github.com/intertwine/dspy-agent-skills/tree/623dca091e43c9c6485ffff066f60639354ec591/skills/dspy-fundamentals) | MIT |  |
| `dspy-gepa-optimizer` | pack `prompt-optimization` | [intertwine/dspy-agent-skills](https://github.com/intertwine/dspy-agent-skills/tree/623dca091e43c9c6485ffff066f60639354ec591/skills/dspy-gepa-optimizer) | MIT |  |
| `ecosystem-primer` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/9feb8147562f0f186b081b343e5ccaf53e9e7a18/config/skills/ecosystem-primer) | MIT |  |
| `entra-app-registration` | pack `azure` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/5aa6e04819634ca4945ef57d6aa059eb4f5944e7/skills/entra-app-registration) | MIT | description overridden |
| `eval-engineering` | pack `agent-evals` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/fc2010384ddb4f0ccc5317e25c82c246f7bc6bf7/config/skills/eval-engineering) | MIT |  |
| `evaluate-rag` | pack `retrieval` | [ai-evals-course/evals-skills](https://github.com/ai-evals-course/evals-skills/tree/80d5f7b0127c7572ed9e9339937adbfd7240ffeb/skills/evaluate-rag) | Apache-2.0 |  |
| `fastapi` | global | [fastapi/fastapi](https://github.com/fastapi/fastapi/tree/7a0a3f0b286c6c865cf4398ea0e957a87b8bffa4/fastapi/.agents/skills/fastapi) | MIT | description overridden |
| `fastapi-expert` | pack `fastapi` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/fastapi-expert) | MIT |  |
| `fastapi-services` | pack `fastapi` | this repository | MIT |  |
| `fastmcp-server` | pack `mcp` | [PrefectHQ/fastmcp](https://github.com/PrefectHQ/fastmcp/tree/901575873111515457755df6872d7b0ccdf9407b/skills/fastmcp-server) | Apache-2.0 |  |
| `feature-forge` | pack `dev-workflows` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/feature-forge) | MIT |  |
| `figma-implement-design` | pack `figma` | this repository | MIT |  |
| `figma-workspace` | pack `figma` | this repository | MIT |  |
| `find-skills` | global | [vercel-labs/skills](https://github.com/vercel-labs/skills/tree/773fb2c7bbf16781670a3520affc4abd0c6151ae/skills/find-skills) | MIT | description overridden |
| `fine-tuning-expert` | pack `ml-engineering` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/fine-tuning-expert) | MIT |  |
| `foundry-langchain` | pack `foundry` | this repository | MIT |  |
| `frontend-design` | pack `gradio`, pack `openwebui`, pack `react`, pack `ux` | [anthropics/skills](https://github.com/anthropics/skills/tree/dbd4588f9e1033efb41dad4bef2f7947c8993d44/skills/frontend-design) | Apache-2.0 |  |
| `fullstack-guardian` | pack `dev-workflows` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/fullstack-guardian) | MIT |  |
| `gepa-optimize-anything` | pack `prompt-optimization` | [gepa-ai/gepa](https://github.com/gepa-ai/gepa/tree/ce5b0d6e3d6af6c6dbec6de2c54536bbb961d309/.claude/skills/gepa-optimize-anything) | MIT |  |
| `git-guardrails-claude-code` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/321658273cb1d20b76026717d027d505790106d4/skills/misc/git-guardrails-claude-code) | MIT |  |
| `github-actions-hardening` | global | [github/awesome-copilot](https://github.com/github/awesome-copilot/tree/df566343b3a685e821f8ebe8ea70a2a8eb8b857b/skills/github-actions-hardening) | MIT | description overridden |
| `github-issues` | global | this repository | MIT | derived from [github/awesome-copilot](https://github.com/github/awesome-copilot/tree/edbecfa9099c4addae1f500cca1ac067204b30fd/skills/github-issues) |
| `github-workflow` | global | this repository | MIT |  |
| `golang-pro` | pack `golang` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/63a6720222acfe0311422568ed9e65262107c64d/skills/golang-pro) | MIT |  |
| `gradio` | pack `gradio` | [gradio-app/gradio](https://github.com/gradio-app/gradio/tree/b79748e4801ad9a73c6839a637a68dcad9a366b3/.agents/skills/gradio) | Apache-2.0 |  |
| `graph-rag` | pack `knowledge-graph` | this repository | MIT |  |
| `graphql-architect` | pack `api` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/graphql-architect) | MIT |  |
| `graphrag` | pack `knowledge-graph` | [TerminalSkills/skills](https://github.com/TerminalSkills/skills/tree/42289059901710441bfa8081c08c3a9f36b93f9c/skills/graphrag) | Apache-2.0 |  |
| `grill-me` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/fcf0071560d32913c9d4f820e0d7ca467c881619/skills/productivity/grill-me) | MIT | runs only as `/grill-me` |
| `grill-with-docs` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/447ca70872026d5b79d6073a546dac082117fed7/skills/engineering/grill-with-docs) | MIT | runs only as `/grill-with-docs` |
| `grilling` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/productivity/grilling) | MIT |  |
| `handoff` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336/skills/productivity/handoff) | MIT | runs only as `/handoff` |
| `hf-gradio` | pack `gradio` | [gradio-app/gradio](https://github.com/gradio-app/gradio/tree/3cae4986c69fc851a4b18c340f7cbeb9dcdee410/.agents/skills/hf-gradio) | Apache-2.0 |  |
| `hf-mem` | pack `local-inference` | [huggingface/skills](https://github.com/huggingface/skills/tree/c3ff942be3e07116b475253f0a8fc4f54682c1a8/skills/hf-mem) | Apache-2.0 |  |
| `huggingface-local-models` | pack `local-inference` | [huggingface/skills](https://github.com/huggingface/skills/tree/c3ff942be3e07116b475253f0a8fc4f54682c1a8/skills/huggingface-local-models) | Apache-2.0 |  |
| `hybrid-search` | pack `retrieval` | [claude-dev-suite/claude-dev-suite](https://github.com/claude-dev-suite/claude-dev-suite/tree/fd177d06f6bbb35c4474529e197a93fd24f5d16d/skills/rag/hybrid-search) | MIT |  |
| `impeccable` | pack `ux` | [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/b49177d32788f2dc585c42831d845dacf1ebed2c/.agents/skills/impeccable) | Apache-2.0 | description overridden |
| `implement` | global | this repository | MIT | derived from [mattpocock/skills](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336/skills/engineering/implement); derived from [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans); runs only as `/implement` |
| `implement-spec` | global | this repository | MIT | derived from [mattpocock/skills](https://github.com/mattpocock/skills/tree/c612defa9e5cf9372262d0279eb124993ba77b71/skills/engineering/implement-spec); derived from [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development); runs only as `/implement-spec` |
| `improve-codebase-architecture` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/improve-codebase-architecture) | MIT | runs only as `/improve-codebase-architecture` |
| `kg-builder` | pack `knowledge-graph` | [Mathews-Tom/armory](https://github.com/Mathews-Tom/armory/tree/c489031f83fd53cebaa96ad693e0ad980c75e0a9/skills/kg-builder) | MIT | description overridden |
| `knowledge-graph-extraction` | pack `knowledge-graph` | this repository | MIT | derived from [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks/tree/ef99c70e2e6d5e4f5e227ee6745df32bcac72fdc/capabilities/knowledge_graph) |
| `langchain-dependencies` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/d00eed0bf1b3debfb8e248f98037da7ad07a0972/config/skills/langchain-dependencies) | MIT | description overridden |
| `langchain-fundamentals` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/d00eed0bf1b3debfb8e248f98037da7ad07a0972/config/skills/langchain-fundamentals) | MIT | description overridden |
| `langchain-middleware` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/d00eed0bf1b3debfb8e248f98037da7ad07a0972/config/skills/langchain-middleware) | MIT | description overridden |
| `langchain-python-quickstart` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/514d17f139972d4513c4c01c799881a381567159/config/skills/langchain-python-quickstart) | MIT |  |
| `langchain-rag` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/6c63acc130304741ce2a52e497ab58a7072f54c0/config/skills/langchain-rag) | MIT | description overridden |
| `langchain-typescript-quickstart` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/514d17f139972d4513c4c01c799881a381567159/config/skills/langchain-typescript-quickstart) | MIT |  |
| `langgraph-cli` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/16a992f09ab3ccfb642dd4f08d350d833d1990bf/config/skills/langgraph-cli) | MIT |  |
| `langgraph-fundamentals` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/657ca08b6b8a4c8c9a2ef6cd49ec451597bdf1bc/config/skills/langgraph-fundamentals) | MIT |  |
| `langgraph-human-in-the-loop` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/d00eed0bf1b3debfb8e248f98037da7ad07a0972/config/skills/langgraph-human-in-the-loop) | MIT |  |
| `langgraph-persistence` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/488e510f880b8c4c6994fab37736faa7d1971d94/config/skills/langgraph-persistence) | MIT |  |
| `langgraph-python-quickstart` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/514d17f139972d4513c4c01c799881a381567159/config/skills/langgraph-python-quickstart) | MIT |  |
| `langgraph-typescript-quickstart` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/514d17f139972d4513c4c01c799881a381567159/config/skills/langgraph-typescript-quickstart) | MIT |  |
| `langsmith-dataset` | pack `agent-evals` | this repository | MIT | derived from [langchain-ai/langsmith-skills](https://github.com/langchain-ai/langsmith-skills/tree/13c168b28dbc3a7679e8f0358160063ad3329694/config/skills/langsmith-dataset) |
| `langsmith-evaluator` | pack `agent-evals` | this repository | MIT | derived from [langchain-ai/langsmith-skills](https://github.com/langchain-ai/langsmith-skills/tree/13c168b28dbc3a7679e8f0358160063ad3329694/config/skills/langsmith-evaluator) |
| `langsmith-experiment-diagnosis` | pack `agent-evals` | this repository | MIT | derived from [langchain-ai/langsmith-skills](https://github.com/langchain-ai/langsmith-skills/tree/13c168b28dbc3a7679e8f0358160063ad3329694/config/skills/langsmith-experiment-diagnosis) |
| `langsmith-online-eval-engineering` | pack `agent-evals` | this repository | MIT | derived from [langchain-ai/langsmith-skills](https://github.com/langchain-ai/langsmith-skills/tree/13c168b28dbc3a7679e8f0358160063ad3329694/config/skills/langsmith-online-eval-engineering) |
| `langsmith-trace` | pack `agent-evals` | this repository | MIT | derived from [langchain-ai/langsmith-skills](https://github.com/langchain-ai/langsmith-skills/tree/13c168b28dbc3a7679e8f0358160063ad3329694/config/skills/langsmith-trace) |
| `legacy-modernizer` | global | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/legacy-modernizer) | MIT |  |
| `librechat` | pack `librechat` | [TerminalSkills/skills](https://github.com/TerminalSkills/skills/tree/42289059901710441bfa8081c08c3a9f36b93f9c/skills/librechat) | Apache-2.0 |  |
| `librechat-agents` | pack `librechat` | this repository | MIT |  |
| `librechat-docs` | pack `librechat` | [LibreChat-AI/docs](https://github.com/LibreChat-AI/docs/tree/9594a7a7158e6fee41d9f319a1ed59037eab5552/public/.well-known/agent-skills/librechat-docs) | MIT |  |
| `lightrag` | pack `knowledge-graph` | [TerminalSkills/skills](https://github.com/TerminalSkills/skills/tree/42289059901710441bfa8081c08c3a9f36b93f9c/skills/lightrag) | Apache-2.0 |  |
| `llama-app` | pack `local-inference` | this repository | MIT |  |
| `llama-cpp` | pack `local-inference` | [magnus919/agent-skills](https://github.com/magnus919/agent-skills/tree/3d56c09c5218b066a735925fbfce8d97851bb992/llama-cpp) | MIT |  |
| `local-model-serving` | pack `local-inference` | this repository | MIT |  |
| `loop-me` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/321658273cb1d20b76026717d027d505790106d4/skills/in-progress/loop-me) | MIT | runs only as `/loop-me` |
| `managed-deep-agents` | pack `langchain` | [langchain-ai/langchain-skills](https://github.com/langchain-ai/langchain-skills/tree/16a992f09ab3ccfb642dd4f08d350d833d1990bf/config/skills/managed-deep-agents) | MIT |  |
| `mcp-developer` | pack `mcp` | this repository | MIT | derived from [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/mcp-developer) |
| `mcp-servers` | pack `mcp` | this repository | MIT |  |
| `mcp-typescript-sdk-upgrade-to-v2` | pack `mcp` | this repository | CC-BY-4.0 | derived from [modelcontextprotocol/typescript-sdk](https://github.com/modelcontextprotocol/typescript-sdk/tree/1e608caeb5130b2ad0fa067c84b26a038c1c6e36/skills/mcp-typescript-sdk-upgrade-to-v2) |
| `microsoft-foundry` | pack `foundry` | [microsoft/azure-skills](https://github.com/microsoft/azure-skills/tree/9bbcb2e7188e02dab5cc47d981f34f38a2d0419d/skills/microsoft-foundry) | MIT | description, disable-model-invocation overridden; runs only as `/microsoft-foundry` |
| `migrate-to-shoehorn` | pack `typescript` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/697d4ce9742da558fd1ba6697c8e9775e2e302dd/skills/misc/migrate-to-shoehorn) | MIT |  |
| `ml-pipeline` | pack `ml-engineering` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/ml-pipeline) | MIT |  |
| `model-recipes` | pack `local-inference` | [vllm-project/vllm](https://github.com/vllm-project/vllm/tree/eca54bd1d937e778a939c240a2ed966fbcb12f85/.agents/skills/model-recipes) | Apache-2.0 |  |
| `mongodb-query-optimizer` | pack `mongodb` | [mongodb/agent-skills](https://github.com/mongodb/agent-skills/tree/4946a8d3ca032c01c5d2374c558e2fcbbfcefeca/skills/mongodb-query-optimizer) | Apache-2.0 |  |
| `mongodb-schema-design` | pack `mongodb` | [mongodb/agent-skills](https://github.com/mongodb/agent-skills/tree/4946a8d3ca032c01c5d2374c558e2fcbbfcefeca/skills/mongodb-schema-design) | Apache-2.0 |  |
| `mongodb-search-and-ai` | pack `mongodb` | [mongodb/agent-skills](https://github.com/mongodb/agent-skills/tree/4946a8d3ca032c01c5d2374c558e2fcbbfcefeca/skills/mongodb-search-and-ai) | Apache-2.0 |  |
| `monitoring-expert` | pack `sre` | this repository | MIT | derived from [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/monitoring-expert) |
| `muse-glimmer` | pack `local-inference` | this repository | MIT |  |
| `neo4j-cypher-skill` | pack `neo4j` | [neo4j/agent-skills](https://github.com/neo4j/agent-skills/tree/6f45dec0a80fa4cddb7fa14910ecaf55b20f66f1/neo4j-cypher-skill) | MIT | description overridden |
| `neo4j-document-import-skill` | pack `neo4j` | [neo4j/agent-skills](https://github.com/neo4j/agent-skills/tree/6f45dec0a80fa4cddb7fa14910ecaf55b20f66f1/neo4j-document-import-skill) | MIT | description, allowed-tools overridden |
| `neo4j-gds-skill` | pack `neo4j` | [neo4j/agent-skills](https://github.com/neo4j/agent-skills/tree/6f45dec0a80fa4cddb7fa14910ecaf55b20f66f1/neo4j-gds-skill) | MIT | description, allowed-tools overridden |
| `neo4j-graphrag-skill` | pack `neo4j` | [neo4j/agent-skills](https://github.com/neo4j/agent-skills/tree/6f45dec0a80fa4cddb7fa14910ecaf55b20f66f1/neo4j-graphrag-skill) | MIT | description, allowed-tools overridden |
| `neo4j-modeling-skill` | pack `neo4j` | [neo4j/agent-skills](https://github.com/neo4j/agent-skills/tree/6f45dec0a80fa4cddb7fa14910ecaf55b20f66f1/neo4j-modeling-skill) | MIT | description, allowed-tools overridden |
| `neo4j-vector-index-skill` | pack `neo4j` | [neo4j/agent-skills](https://github.com/neo4j/agent-skills/tree/6f45dec0a80fa4cddb7fa14910ecaf55b20f66f1/neo4j-vector-index-skill) | MIT | description, allowed-tools overridden |
| `observability-and-instrumentation` | pack `sre` | this repository | MIT | derived from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/observability-and-instrumentation) |
| `ontology-building` | pack `knowledge-graph`, pack `taxonomy` | [mgillett43/ontology-skills](https://github.com/mgillett43/ontology-skills/tree/e83dc68c486b21103d128d2e320f3e9b694a7469/plugins/ontology-building/skills/ontology-building) | CC-BY-4.0 | description overridden |
| `opencv-python` | pack `vision` | this repository | MIT |  |
| `openwebui` | pack `openwebui` | this repository | MIT |  |
| `performance-optimization` | pack `performance` | this repository | MIT | derived from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/performance-optimization) |
| `pgvector-semantic-search` | pack `databases`, pack `retrieval` | [timescale/pg-aiguide](https://github.com/timescale/pg-aiguide/tree/1aef6e452b97fae580d57677a807fd0d601ddc7b/skills/pgvector-semantic-search) | Apache-2.0 |  |
| `playwright-best-practices` | pack `playwright` | [currents-dev/playwright-best-practices-skill](https://github.com/currents-dev/playwright-best-practices-skill/tree/283d5cbc5d11aac1abda058b16ad22c317d54dc0/playwright-best-practices) | MIT | description overridden |
| `playwright-cli` | pack `playwright` | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli/tree/b85c7a736bb473bf55b584e54a09ffa698d6d871/skills/playwright-cli) | Apache-2.0 |  |
| `playwright-expert` | pack `playwright` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/playwright-expert) | MIT |  |
| `playwright-trace` | pack `playwright` | [microsoft/playwright](https://github.com/microsoft/playwright/tree/cfe490d941f992655948eee8fd4fd94e1c4234bf/packages/playwright-core/src/tools/skills/playwright-trace) | Apache-2.0 |  |
| `ponytail` | pack `dev-workflows` | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail/tree/09c434ab73ca43761c5d8b0c5d341926c2fba710/skills/ponytail) | MIT | description, disable-model-invocation overridden; runs only as `/ponytail` |
| `postgres-hybrid-text-search` | pack `databases`, pack `retrieval` | [timescale/pg-aiguide](https://github.com/timescale/pg-aiguide/tree/1aef6e452b97fae580d57677a807fd0d601ddc7b/skills/postgres-hybrid-text-search) | Apache-2.0 |  |
| `postgres-pro` | pack `databases` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/postgres-pro) | MIT |  |
| `pr` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/e484a8095543718ced436b9b49a8160ed4554000/skills/engineering/pr) | MIT |  |
| `prompt-engineer` | pack `ml-engineering`, pack `prompt-optimization` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/prompt-engineer) | MIT |  |
| `promptfoo-evals` | pack `prompt-optimization` | [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo/tree/0d4978bace531463ebf200800f396fab9db4c21a/.claude/skills/promptfoo-evals) | MIT |  |
| `property-based-testing` | global | [trailofbits/skills](https://github.com/trailofbits/skills/tree/123037ec8aed26f0d86327cc39137ee5043e5deb/plugins/property-based-testing/skills/property-based-testing) | CC-BY-SA-4.0 | description overridden |
| `prototype` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/321658273cb1d20b76026717d027d505790106d4/skills/engineering/prototype) | MIT |  |
| `python-mcp-server-generator` | pack `mcp` | this repository | MIT | derived from [github/awesome-copilot](https://github.com/github/awesome-copilot/tree/f25421d3f1b8b3bb217f78a7c0567cf7ec117cd8/skills/python-mcp-server-generator) |
| `rag-architect` | pack `ml-engineering`, pack `retrieval` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/rag-architect) | MIT |  |
| `rag-evaluation` | pack `retrieval` | [claude-dev-suite/claude-dev-suite](https://github.com/claude-dev-suite/claude-dev-suite/tree/fd177d06f6bbb35c4474529e197a93fd24f5d16d/skills/rag/rag-evaluation) | MIT |  |
| `react-expert` | pack `react` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/react-expert) | MIT |  |
| `react-native-expert` | pack `react` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/react-native-expert) | MIT |  |
| `reasoning-model-prompting` | pack `prompt-optimization` | this repository | MIT |  |
| `repo-template` | global | this repository | MIT |  |
| `reranking` | pack `retrieval` | [claude-dev-suite/claude-dev-suite](https://github.com/claude-dev-suite/claude-dev-suite/tree/fd177d06f6bbb35c4474529e197a93fd24f5d16d/skills/rag/reranking) | MIT |  |
| `research` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/research) | MIT |  |
| `retro` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/a7d038f6bf7f01b516408e95e2fb56e0b338fa6f/skills/engineering/retro) | MIT | runs only as `/retro` |
| `review-feedback` | pack `dev-workflows` | this repository | MIT | derived from [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/receiving-code-review) |
| `ruff` | global | [astral-sh/claude-code-plugins](https://github.com/astral-sh/claude-code-plugins/tree/f3ce88a7ba830f53afd6d944c1d0278ed318e142/plugins/astral/skills/ruff) | MIT OR Apache-2.0 |  |
| `sam3` | pack `vision` | this repository | MIT |  |
| `secure-code-guardian` | pack `security` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/secure-code-guardian) | MIT |  |
| `security-audit` | pack `security` | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill/tree/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit) | MIT | description, disable-model-invocation overridden; runs only as `/security-audit` |
| `security-reviewer` | pack `security` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/security-reviewer) | MIT |  |
| `setup-matt-pocock-skills` | global | this repository | MIT | derived from [mattpocock/skills](https://github.com/mattpocock/skills/tree/59db609eb1e18aaf59b63284d0e52255aff0c63c/skills/engineering/setup-matt-pocock-skills); runs only as `/setup-matt-pocock-skills` |
| `setup-ts-deep-modules` | pack `typescript` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/321658273cb1d20b76026717d027d505790106d4/skills/in-progress/setup-ts-deep-modules) | MIT | runs only as `/setup-ts-deep-modules` |
| `seventy-two-percent-plan` | pack `pragmatic-design` | this repository | MIT |  |
| `shadcn` | pack `react` | this repository | MIT | derived from [shadcn-ui/ui](https://github.com/shadcn-ui/ui/tree/d51870f66fd13cc975d82ecbb9eace3cff066878/skills/shadcn) |
| `shipping-and-launch` | pack `delivery` | this repository | MIT | derived from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/shipping-and-launch); derived from [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/verification-before-completion) |
| `skill-evaluation` | pack `agent-evals` | this repository | MIT | derived from [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-skills) |
| `skill-scanner` | global | [getsentry/skills](https://github.com/getsentry/skills/tree/d18b7aa8ba878354e5c348310230e652f7690f9c/skills/skill-scanner) | Apache-2.0 |  |
| `source-driven-development` | pack `delivery`, pack `enterprise-architecture` | this repository | MIT | derived from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/aeac41d4d005999432bb7312f7ff06383a91d59d/skills/source-driven-development) |
| `spec-miner` | global | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/spec-miner) | MIT |  |
| `spring-boot-engineer` | pack `spring-boot` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/spring-boot-engineer) | MIT |  |
| `sql-pro` | pack `databases` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/sql-pro) | MIT |  |
| `sre-engineer` | pack `sre` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/sre-engineer) | MIT |  |
| `stagehand` | pack `stagehand` | this repository | MIT | derived from [browserbase/stagehand](https://github.com/browserbase/stagehand/tree/5a5b48acfadf637f2243233745fc5fc277b89b34/packages/docs/v4) |
| `stagehand-browse` | pack `stagehand` | this repository | MIT | derived from [browserbase/stagehand](https://github.com/browserbase/stagehand/tree/bc45be1ab9bcc196c2519b3f09b7b6a40ac60404/packages/cli/skills/browse) |
| `supply-chain-risk-auditor` | global | [trailofbits/skills](https://github.com/trailofbits/skills/tree/123037ec8aed26f0d86327cc39137ee5043e5deb/plugins/supply-chain-risk-auditor/skills/supply-chain-risk-auditor) | CC-BY-SA-4.0 |  |
| `taxonomy-classification` | pack `taxonomy` | this repository | MIT |  |
| `taxonomy-design` | pack `taxonomy` | this repository | MIT |  |
| `tdd` | global | this repository | MIT | derived from [mattpocock/skills](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336/skills/engineering/tdd); derived from [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/test-driven-development) |
| `teach` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336/skills/productivity/teach) | MIT | runs only as `/teach` |
| `test-master` | pack `dev-workflows` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/test-master) | MIT |  |
| `the-fool` | pack `dev-workflows`, pack `pragmatic-design` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/the-fool) | MIT |  |
| `to-questionnaire` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/321658273cb1d20b76026717d027d505790106d4/skills/productivity/to-questionnaire) | MIT | runs only as `/to-questionnaire` |
| `to-spec` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/5c89081d4bbeb3d039a42093653f90bb698d780e/skills/engineering/to-spec) | MIT | runs only as `/to-spec` |
| `to-tickets` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336/skills/engineering/to-tickets) | MIT | runs only as `/to-tickets` |
| `triage` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/d80fa0f4ebe0c5714af0adf8670336065233ecc6/skills/engineering/triage) | MIT | runs only as `/triage` |
| `typescript-pro` | pack `typescript` | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills/tree/36f3fe8052da7c57083783268c6ea3265d075265/skills/typescript-pro) | MIT |  |
| `ui-ux-pro-max` | pack `ux` | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/2de1134dc4d1cfe112934611ae5803ae17a1bd7e/.claude/skills/ui-ux-pro-max) | MIT | description overridden |
| `uv` | global | [astral-sh/claude-code-plugins](https://github.com/astral-sh/claude-code-plugins/tree/f3ce88a7ba830f53afd6d944c1d0278ed318e142/plugins/astral/skills/uv) | MIT OR Apache-2.0 |  |
| `vector-quantization` | pack `retrieval` | [claude-dev-suite/claude-dev-suite](https://github.com/claude-dev-suite/claude-dev-suite/tree/fd177d06f6bbb35c4474529e197a93fd24f5d16d/skills/vector-stores/vector-quantization) | MIT |  |
| `vercel-composition-patterns` | pack `react` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/063bee94c3f4df8453406c830b0a7df0f2860278/skills/composition-patterns) | MIT |  |
| `vercel-react-best-practices` | pack `react` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/063bee94c3f4df8453406c830b0a7df0f2860278/skills/react-best-practices) | MIT | description overridden |
| `vllm-bench-serve` | pack `local-inference` | [vllm-project/vllm-skills](https://github.com/vllm-project/vllm-skills/tree/c99623410c1531148ff9b39fe1dcb27efbf4bf23/plugins/vllm-skills/skills/vllm-bench-serve) | Apache-2.0 |  |
| `wait-what` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/d80fa0f4ebe0c5714af0adf8670336065233ecc6/skills/productivity/wait-what) | MIT | runs only as `/wait-what` |
| `wayfinder` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/wayfinder) | MIT | runs only as `/wayfinder` |
| `web-interface-guidelines` | pack `react`, pack `ux` | this repository | MIT | derived from [vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937/command.md) |
| `wizard` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336/skills/engineering/wizard) | MIT |  |
| `writing-beats` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/321658273cb1d20b76026717d027d505790106d4/skills/in-progress/writing-beats) | MIT | runs only as `/writing-beats` |
| `writing-for-agents` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/321658273cb1d20b76026717d027d505790106d4/skills/productivity/writing-for-agents) | MIT |  |
| `writing-fragments` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/5c89081d4bbeb3d039a42093653f90bb698d780e/skills/in-progress/writing-fragments) | MIT | runs only as `/writing-fragments` |
| `writing-shape` | global | [mattpocock/skills](https://github.com/mattpocock/skills/tree/5c89081d4bbeb3d039a42093653f90bb698d780e/skills/in-progress/writing-shape) | MIT | runs only as `/writing-shape` |

| MCP server | Where | Clients | Runs | Denied tools | Why |
| --- | --- | --- | --- | --- | --- |
| `azure` | pack `azure`, pack `foundry` | claude, codex | `uvx msmcp-azure@3.0.0` |  | Read-only Azure tools through az login; each pack picks its namespaces (no Key Vault). App Service settings, which can hold connection strings, are returned only after a consent prompt. The foundry and arm namespaces proxy Microsoft's hosted servers, so which of their tools count as read-only comes from those services at run time, and foundryextensions can call deployed models, which spends tokens. The first start downloads about 62 MB. |
| `azure-devops` | global | copilot | https://mcp.dev.azure.com/ |  | Azure DevOps Services for Copilot machines. The client sends X-MCP-Readonly: true and supplies the organization on each call. Sign in with Microsoft Entra ID. |
| `azure-write` | global | claude, codex | `uvx msmcp-azure@3.0.0` |  | Optional infrastructure-changing Azure and Foundry tools. Activate explicitly on this machine; client approvals remain unchanged. |
| `docs-langchain` | pack `langchain` | claude, codex | https://docs.langchain.com/mcp | `submit_feedback` | Searches the LangChain, LangGraph and Deep Agents docs, current to the release, instead of what a model remembers. |
| `fastmcp-docs` | pack `mcp` | claude, codex | https://gofastmcp.com/mcp | `submit_feedback` | Searches the FastMCP docs (two read-only tools); its feedback tool is denied. |
| `figma` | pack `figma` | claude, codex | https://mcp.figma.com/mcp | `add_code_connect_map`, `create_generative_plugin`, `create_new_file`, `create_shader`, `generate_diagram`, `generate_figma_design`, `generate_image`, `generate_vector_illustration`, `html_to_figma`, `send_code_connect_mappings`, `send_code_to_figma`, `update_generative_plugin`, `update_shader`, `upload_assets`, `use_figma`, `weave_upload_asset`, `weave_run_tool`, `weave_cancel_tool_run`, `weave_run_model` | Figma's own remote server, read-only: design context and code for a linked frame, variables, screenshots, outlines, library search and Code Connect maps. Each person signs in to Figma in the client (/mcp in Claude Code, codex mcp login figma); nothing is stored, and a personal access token can't sign it in. Its write tools are denied here and offered by figma-write; Weave's run tools are denied everywhere. Codex gets only the read tools Figma documents. A Dev or Full seat gets 200 calls a day on Professional; View and Collab seats get 20 a month. |
| `figma-write` | pack `figma` | claude, codex | https://mcp.figma.com/mcp | `weave_upload_asset`, `weave_run_tool`, `weave_cancel_tool_run`, `weave_run_model` | Optional: the same Figma server with its write tools: use_figma builds and edits frames, components and variables through the Plugin API; others turn web UI or HTML into layers, create files, upload assets, generate images, and save Code Connect mappings. It reaches a repository with the figma pack only on a machine granted it (globals --allow-write-mcp figma-write), in that checkout's Claude Code local scope and ignored Codex file, and Claude Code asks before every write. Sign in to it separately. Figma needs edit access to the file, and a Dev seat writes only to drafts; write in the Sandbox folder, since writing is in beta. |
| `github` | global | claude, codex | https://api.githubcopilot.com/mcp/readonly |  | GitHub-hosted read-only repository, issue and pull-request tools for both clients. Authentication references a machine-owned GITHUB_PERSONAL_ACCESS_TOKEN; no token value is stored. Replaces the Claude GitHub plugin. The endpoint filters tools; use a least-privilege read-only token as well. |
| `gradio-docs` | pack `gradio` | claude, codex | https://gradio-docs-mcp.hf.space/gradio_api/mcp/ |  | Searches and loads the Gradio docs for the gradio pack. |
| `huggingface` | global | claude, codex | https://huggingface.co/mcp |  | Finds and inspects models, datasets and Spaces on the Hub, anonymously (read-only). |
| `langsmith` | global | claude, codex | https://api.smith.langchain.com/mcp |  | Optional authenticated LangSmith workspace integration. Complete OAuth in the client; this template stores no credentials. |
| `microsoft-learn` | global | codex, copilot | https://learn.microsoft.com/api/mcp |  | Microsoft and Azure documentation for Codex and Copilot; Claude Code has it from the microsoft-docs plugin. |
| `mongodb` | pack `mongodb` | claude, codex | `npx mongodb-mcp-server@3.3.0` |  | MongoDB's official server for the mongodb pack, pinned, in --readOnly mode: only its read, connect and metadata tools are registered, so it can list databases, collections, indexes and schemas, run find and aggregate, explain queries and inspect search indexes, and never create, update or delete. The deployment comes from the machine's MDB_MCP_CONNECTION_STRING (or the connect tool); no connection string is stored here, and telemetry is off. Atlas tools appear only when MDB_MCP_API_CLIENT_ID and MDB_MCP_API_CLIENT_SECRET are set on the machine. |
| `playwright` | pack `playwright` | claude, codex | `npx @playwright/mcp@0.0.83` | `browser_run_code_unsafe` | Drives a real browser for the playwright pack, with every optional capability (coordinate clicks, PDF, devtools tracing and video, network routing, storage and cookies, test assertions, config). Pinned, with a fresh profile each session (--isolated), headless, and output written outside the repository; replaces the playwright plugin, which runs @latest with a persistent profile. browser_run_code_unsafe stays denied: it runs code in the server's own process. |
| `playwright-unsafe` | pack `playwright` | claude, codex | `npx @playwright/mcp@0.0.83` |  | Optional: the playwright pack's server with browser_run_code_unsafe allowed, which runs code in the server's own process, so it can do anything this machine's user can. Only in repositories with the playwright pack, on a machine granted it (globals --allow-write-mcp playwright-unsafe), and only in Claude Code's local scope and the ignored .codex/config.toml, never the committed .mcp.json. Claude Code asks before each call. It runs its own browser beside the playwright server's: browse in it for run-code to see the page. |
| `reference-langchain` | pack `langchain` | claude, codex | https://reference.langchain.com/mcp |  | Looks up LangChain API symbols and their signatures. |
| `shadcn` | pack `react` | claude, codex | `npx shadcn@4.22.1` |  | Searches and views items in the project's shadcn registries, and gives the command that adds one (it installs nothing itself). |
| `stagehand` | pack `stagehand` | claude, codex | `repo-template-mcp stagehand-mcp` |  | This repository's own self-hosted Stagehand server: act, extract and observe, with navigation, snapshots and screenshots, on a headless local Chrome with a fresh profile (or your Chrome over STAGEHAND_CDP_URL), answered by your OpenAI-compatible model (STAGEHAND_MODEL_BASE_URL, STAGEHAND_MODEL). It has no Browserbase code path, and a Chrome it launches can't resolve browserbase.com. The first start installs its locked dependencies. |
| `stagehand-docs` | pack `stagehand` | claude, codex | https://docs.stagehand.dev/mcp | `submit_feedback` | Searches and reads the Stagehand docs (two read-only tools); its feedback tool is denied. The docs cover Browserbase features this template doesn't use. |
<!-- <<< repo-template catalog -->

Claude Code plugins (skill-creator, GitHub, hookify, and others) are enabled through the
portable settings in `.agents/claude-settings.json` rather than vendored here; the `playwright`
plugin is off, replaced by the `playwright` pack's pinned MCP server.

### Skill receipts

Every generated repository has `.ai/receipt-policy.json`. It turns on a record of which skills
ran there:

```json
{"mode": "announce", "logPath": ".ai/skill-receipts.jsonl"}
```

The portable Claude settings register `.agents/hooks/skill_receipt.py` for two hook events:
`PostToolUse` on the `Skill` tool (the model or a subagent used a skill) and `UserPromptExpansion`
(you typed `/skill-name`). Each use appends one line to the log:

```json
{"time": "2026-10-01T20:26:36+00:00", "skill": "tdd", "trigger": "user", "source": "userSettings", "session": "…", "args": "add login"}
```

`mode` is `off`, `log` (append only) or `announce` (append and show a one-line notice in the
session). Repositories without a policy file are ignored, the log is ignored by Git, and the hook
always exits cleanly, so it can never block a session. Receipts cover Claude Code only; Codex has
hooks, but no event that reliably identifies a skill.

### Add, update, or remove a skill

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
pinned to their upstream blob SHAs (`"licenseFiles": {"LICENSE": "<blob sha>"}`). It lists the
skills deliberately not vendored (`ignored`, with why) and the skills reviewed and allowed to run
commands when they load (`allowCommands`; Claude Code runs `!`-prefixed inline code and
```` ```! ```` blocks in a SKILL.md as it loads). From all of this, `repo-template globals`
regenerates the catalog block above and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), once
the catalog has no errors. A skill with a problem isn't linked until it's fixed: linking is when
a skill goes live.

Vendor skills with `globals --upgrade`, which never commits. It starts only from a clean
`.agents`, `.claude/skills`, README, CHANGELOG and notices, so its changes can be reviewed on
their own, and only one runs at a time in a repository. Then:

```bash
repo-template globals --upstream                    # what changed upstream (read-only)
repo-template globals --upgrade                     # one of: review each changed skill in turn,
repo-template globals --upgrade tdd wizard          #   or only these,
repo-template globals --upgrade owner/repo@a-skill  #   or add one (a folder path, if it isn't
                                                    #   named after the skill; #v1.2 pins a tag)
repo-template globals --upgrade mcp:shadcn          # re-pin an MCP server (see below)
uv run pytest
git add .agents README.md THIRD_PARTY_NOTICES.md CHANGELOG.md .claude/skills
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
final release at least one day old is reported as a change; a younger one is a note with the day
its cooldown ends. Pre-releases, and releases yanked or deprecated, are never offered. A pin
younger than one day needs a `pinException` giving the reason, and `--upstream` says when it no
longer does. `globals --upgrade mcp:<name>` (or the bare name, when no vendored skill has it)
re-pins a server to its newest final release past the cooldown: the version in its args, its
`version` and `publishedAt` move together and a `pinException` goes, after it shows the change
and asks (`--no-input` applies it: you named it). It notes the server in `CHANGELOG.md`, and names any
catalog file still holding the old version (a skill from the same package) for you to update.
The per-machine tools in `.agents/machine-tools.json` are checked the same way.

A weekly workflow (`.github/workflows/catalog-drift.yml`) runs `globals --upstream` with a
read-only token and fails when something changed, so drift shows up without anyone looking.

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
every other machine, run `git pull && repo-template globals`. To write a new skill, use the `skill-creator` plugin
and follow `writing-for-agents`.

## Safety guarantees

- An edited file is never overwritten. It is reported for review and `update` exits with `2`.
- `update` is idempotent: a second run changes nothing.
- `check` and `globals --check` never write.
- Files are written atomically (temporary file, then rename), keeping their line endings.
- Global files are backed up before being replaced with links.
- `~/.claude` is never linked wholesale: individual skills are linked, and the portable settings
  are merged into `~/.claude/settings.json`, entry by entry, keeping changes made on the machine.
- Generated repositories ignore `.env`, `.env.*`, `*.pem`, `*.key`, `.agents/`, `.claude/`,
  `.codex/`, Playwright's session, login, trace and report folders, `.azure/` and `.foundry/`; a
  repository's `.codex/config.toml` is written only where Git ignores it. The pre-commit hook
  blocks added lines holding a private-key header, or an AWS, OpenAI, Anthropic, Hugging Face or
  Meta API key in its usual form; it doesn't look inside files Git treats as binary, or at a
  key split across lines. Its checks run without Git's repository variables, so a commit from a
  worktree can't have tests write into the repository.
- The pre-push hook never stops or slows a push. In the background, once the pushed commit
  shows in an open pull request, it has `claude -p` (read-only: the pull request's diff, checks
  and the repository's files) fill in the PR template, and saves it with `gh pr edit`. It
  writes only over a description that is empty, the untouched template, nothing but the
  branch's commit messages (`gh pr create --fill`), or its own that nobody has edited since;
  anything else is left alone. It skips the default branch, tags, deletions and machines
  without `claude` and `gh`; `PR_DESCRIPTION=0` turns it off, and `.git/pr-description.log`
  says what it did. To keep a repository without it, delete it and add `.githooks/pre-push` to
  `project_owned` (deleted alone, `update` puts it back). Do that, too, where a workflow of the
  repository's own already fills in descriptions (a `pull_request_target` job that writes one
  into a blank pull request, say): each writes only over a description nobody wrote, so
  whichever finishes first wins and the other's work is lost.
- The CLI never creates GitHub repositories, pushes commits, or copies secrets.

## Current limitations

- New full-baseline repositories include the workflow guide, but tracker, triage and domain
  configuration still depends on project choices. Run `setup-matt-pocock-skills` when those
  conventions are needed and missing; ordinary local work is available immediately.
- Python/uv is the only full project profile; any other repository can take packs only
  (`update --packs-only`).

## License

repo-template's own code and documentation are under the MIT License ([LICENSE](LICENSE)).
Vendored agent skills under `.agents/skills/` and `.agents/packs/` keep their own licenses: the
catalog above names each one, and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) has the full texts. A vendored
skill's entry in `.agents/skill-overrides.json`, and the `SKILL.md` it produces, are under that
skill's license.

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

## Catalog maintenance and optional native integrations

Catalog freshness defaults to 24 hours since a successful upstream check. Ordinary repository
operations remain offline and warn when evidence is missing or stale; “Standards are current”
still means the repository needs no reconciliation. Executable releases have a one-day cooldown.

Use `globals --upstream --force --json` for a complete inspection, or filter with `--source`.
`globals --upgrade --auto --dry-run --catalog-only` previews automatically eligible changes.
Updates are ad hoc: run the CLI when needed, or manually dispatch the Catalog maintenance workflow
to test eligible updates and publish one App-owned PR. The workflow has no recurring schedule.
Reviewed exceptions, local adaptations, executable changes and removals remain for review.

Vendored assets remain the default. Explicit client-qualified `--plugin` / `--remove-plugin`
selection uses native client commands; confirmed plugin assets suppress managed duplicates after
normal project reconciliation. Write-capable integrations additionally require machine-local
`--allow-write-mcp`; pack selection alone never grants writes, and a granted pack server stays in
this machine's own client config.

Read [maintenance and activation](docs/maintenance.md) for options, cache semantics, provider
verification, GitHub App setup and rollback. The [optional native LangChain example](examples/mcp/langchain/README.md)
locks beta MCPAdapter and one injectable LangGraph across local, FastAPI and Foundry hosts.
The separate legacy environment preserves the older adapter. Five attributed LangSmith skills
extend `agent-evals`; authenticated LangSmith MCP remains independently selectable.
