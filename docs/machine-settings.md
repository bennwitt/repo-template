# How machine settings are applied

For installation steps on macOS or Linux, use the [machine guide](../HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md). This reference explains which settings the installer manages, where backups go and how updates handle local edits.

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

## Choose a machine profile

On macOS or Linux, run `bash setup-machine.sh`. First-time interactive setup asks which
workflow to install. The choice is saved for later setup runs and `repo-template globals`.

| Machine profile | What setup installs |
| --- | --- |
| `claude-codex-github` | Claude Code and Codex skills, client settings and the existing GitHub integrations. This is the default for a first unattended run. |
| `copilot-azure-devops` | Personal Copilot skills for Azure Boards, Azure Repos PR review, Azure Pipelines triage, Copilot configuration, repository setup, code review, debugging and TDD. Copilot gets read-only Azure DevOps and Microsoft Learn MCP tools. |

For a Copilot-only machine, run the script from an organization-supplied copy of the
standards, or set `REPO_TEMPLATE_URL` to your internal standards mirror. Open your Azure
Repos checkout directly after setup. The skills and servers are personal to the machine.
For noninteractive installation and verification, see the [machine guide](../HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#copilot-only-machines-with-azure-devops).

## Which standards checkout the CLI uses

Run `repo-template --version` to see the CLI version and its standards checkout.

The CLI is an editable install, so a `git pull` updates it and its templates without a
reinstall. `globals` finds this repository through `--standards-root`, else `AI_DEV_STANDARDS`
(the setup script sets it in your shell profile), else the checkout the CLI is installed from.
A root named either way must be a standards repository, or the command stops with an error, so
running it inside some other repository (which may well have `.agents/skills/` of its own, from
`npx skills add`) never relinks `~/.agents` there. With neither set, if you're inside a second
repo-template checkout, it stops and asks you to pass `--standards-root`. To work on another
checkout of this repository, name it: `repo-template globals --standards-root .`.

## Per-machine tools

The portable settings turn on plugins that need tools on each machine (language servers, the
Playwright CLI, `az` and `azd`, a GitHub token for the optional GitHub MCP server), and some skills drive
CLIs. `.agents/machine-tools.json` pins each one once, to its newest final release at least one
day old (a short supply-chain cooldown); `below` keeps one under a major version the machines
can't run yet, a `pinException` says why a release inside its cooldown is pinned, and `azd`'s
entry records each platform's release asset with its SHA-256. The setup script offers each tool
at its pin, with npm's `--before` set to the end of the newest pin's day so dependencies wait out
the cooldown too, and installs `azd` only once the download's SHA-256 matches; [section 1.1 of the guide](../HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#11-optional-tools)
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
- The optional GitHub MCP server (`repo-template globals --allow-mcp github`) needs
  `GITHUB_PERSONAL_ACCESS_TOKEN` in the environment the client starts in. The token
  never goes in this repository.
- The Azure skills run `az` and `azd`, and the MCP server signs in through `az login`
  (`AZURE_TOKEN_CREDENTIALS=AzureCliCredential`); nothing stores an Azure key. The server is
  read-only; deploys, deletes, role assignments, admin consent, credential resets, extension
  installs and commands that print keys ask first (portable `permissions.ask`).

## Global linking: portable files only, never machine state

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

## Portable settings: merged, not linked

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

Plugins are installed off unless every session needs them: `pyright-lsp`, `typescript-lsp`
and `remember` are on, and a plugin such as `greptile`, `atlassian`, `chrome-devtools-mcp`,
`microsoft-docs`, `hookify`, `skill-creator` or `claude-code-setup` waits for `/plugin` on a
machine that uses it. A plugin that is on lists its skills and MCP tools in every session.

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

### Upgrading a machine from a linked settings file (before 0.4.2)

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

[Back to the documentation overview](../README.md)
