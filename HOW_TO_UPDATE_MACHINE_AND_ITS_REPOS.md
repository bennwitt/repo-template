# How to update a machine and its repositories

Already set up? Use the [everyday checklist](QUICK_LIST.md) for a first role preview and the
[cheat sheet](CHEAT_SHEET.md) for command lookup.

1. [Set up or update the machine](#1-set-up-or-update-the-machine): one script, on macOS or Linux.
2. [Update or adopt a repository](#2-update-or-adopt-a-repository): one question decides what
   to run.

`repo-template check` never writes anything: run it whenever you're unsure what `update` would do.

### Copilot-only machines with Azure DevOps

Use Git and a signed-in Copilot client on macOS or Linux. Obtain a complete copy of these
standards from your organization, including the hidden `.agents` directory. Keep it in a
stable folder because personal skill links point into it. From that folder run:

```bash
bash setup-machine.sh --machine-profile copilot-azure-devops --dir "$PWD" --yes
bash setup-machine.sh --check
```

Interactive setup offers the same choice. For a managed clone, set `REPO_TEMPLATE_URL` to
the Azure Repos clone URL of your organization's **standards mirror** and choose its local
destination with `--dir`. A supplied copy is used in place. Refresh that copy through your
organization's distribution process. The script remembers the choice in
`~/.repo-template/machine-profile`. Use `--machine-profile` to switch on a later run.

After setup, `repo-template globals --check` previews changes and `repo-template globals`
applies them. Open the application checkout in Copilot. In VS Code, inspect Skills and MCP
Servers in **Chat: Open Customizations**. In Copilot CLI use `/mcp`. Sign in with Microsoft
Entra ID and ask for a known work item by organization, project and ID. Inspect the returned
tool result. The Azure DevOps endpoint requires an Entra-backed Azure DevOps Services
organization. The organization name is supplied with each tool call. The catalog also
installs the Microsoft Learn documentation server. [Azure DevOps remote MCP](https://learn.microsoft.com/en-us/azure/devops/mcp-server/remote-mcp-server) · [Copilot MCP configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)

### Adopt a populated Azure Repos folder

With repo-template 0.9.0 or later, the saved Copilot machine profile selects the Azure baseline
for new projects. Use `--hosting azure-devops` to migrate a project scaffolded by 0.8.
The catalog's `azure-devops` pack selects skills. The hosting option selects CI, hooks and PR
files. A machine that already has the earlier Copilot setup can refresh the personal
`repo-template` skill by running `repo-template globals` from its updated standards checkout.

For example, let `~/Desktop/work` contain several projects and let `context-layer`
contain existing source material. Keep the parent as a plain directory. Put shared
conventions and a list of the child repositories in its `AGENTS.md`. When starting
Copilot from a child, reference the parent guide explicitly for cross-repository work.
Adopt only the child. Run the preview and read it before applying.

```bash
cd ~/Desktop/work
repo-template check ./context-layer --hosting azure-devops --pack retrieval
repo-template update ./context-layer --hosting azure-devops --pack retrieval --no-input
repo-template check ./context-layer
```

The retrieval pack adds search and evaluation skills for a context layer. To choose a
different focus, inspect `repo-template globals --list packs --repo ./context-layer`.
The full Azure profile links selected domain skills under `.github/skills/` from the
standards distribution. The generated ignore rules keep machine-specific links local.
The manifest shares the selection so teammates can restore it with `repo-template update .`.
Use the machine's read-only MCP servers or select reviewed shared servers with
`--copilot-mcp` on the preview and update.

For an existing non-Python project that only needs domain skills, use
`repo-template check . --hosting azure-devops --packs-only --pack retrieval`, then apply
the same options with `update`. The team shares the manifest. For personal use in a team
checkout, substitute `--personal`. The private manifest lives in `.git/`.
Both use Copilot's local skill links and the machine's configured MCP servers.

A preview with work to do exits 1. An update that reports preserved files exits 2.
For a hand-written pipeline or PR template, run `repo-template update ./context-layer` in a
terminal, compare the differences, then merge, keep yours, or take the baseline for each.
On migration, review any leftover GitHub files separately. The Azure baseline sets
`core.hooksPath` to `.azuredevops/hooks` when it can switch safely. If the previous hooks
were customized, review them and integrate their checks before changing the hook path.
Existing project guides are seeds and may still describe GitHub. Point them at
`docs/agents/azure-devops.md` in the child.

If the child was a plain folder, initialize Git once inside it with `git init -b main`,
then rerun the child's update to configure hooks. Existing checkouts can go straight to
`git status --short`. Review and stage the intended paths individually. Leave
`gartner/` in place and unstaged until the team decides how to handle its source material.
For the first push, pipeline registration, required PR build, work item and review, follow the
[Azure first-PR guide](src/repo_template/azure_assets/workflow.md).

### For developers using GitHub Copilot in VS Code

If the team has enabled Copilot, clone the repository and open its root in VS Code.
Sign in to your organization's Copilot account and follow `docs/agents/copilot.md`.
The starter skills are tracked and available before any machine setup.

Maintainers can use `repo-template new my-project --add-copilot` for a new Python/uv
repository. For an existing full repository, run `repo-template check . --add-copilot`,
review the preview, then run `repo-template update . --add-copilot`. Verify with
`repo-template check .` and commit the team files. Future updates use the recorded choice.
The [Copilot project guide](docs/project-baseline.md#github-copilot-in-vs-code) explains optional MCP server selection.

## 1. Set up or update the machine

For the **Claude/Codex with GitHub** profile you need Git, Claude Code (installed and signed in once) and Node 22 or 24 LTS. The script
installs `uv` if it's missing.

| | macOS | Linux |
| --- | --- | --- |
| Git | `xcode-select --install` | your package manager, e.g. `sudo apt install git` |
| Claude Code | `curl -fsSL https://claude.ai/install.sh \| bash`, then run `claude` once to sign in ([setup](https://docs.claude.com/en/docs/claude-code/setup)) | the same |
| Node 24 LTS | [nvm](https://github.com/nvm-sh/nvm): `nvm install 24`, or `brew install node@24` (then add `$(brew --prefix node@24)/bin` to `PATH`) | nvm: `nvm install 24` |
| Google Chrome, for the `playwright` pack's MCP server | [google.com/chrome](https://www.google.com/chrome/), or `brew install --cask google-chrome` | Google's `.deb` or `.rpm` |

Use nvm or Homebrew for Node: with the nodejs.org installer, `npm install -g` needs `sudo`.

1. **Get the script.**
   - A new machine:
     ```bash
     curl -fsSLO https://raw.githubusercontent.com/bennwitt/repo-template/main/setup-machine.sh
     ```
   - A machine already set up has it in its checkout. First, if
     `readlink ~/.claude/settings.json` prints a path ending in `/.claude/settings.json` inside
     that checkout, the machine was set up before 0.4.2: do
     [Appendix A, step 1](#appendix-a-setting-up-a-machine-by-hand) first (it pulls for you).
     Otherwise find the checkout and pull it:
     ```bash
     checkout=$(dirname "$(readlink ~/.agents)") && git -C "$checkout" pull --ff-only
     ```
     The script is then `"$checkout/setup-machine.sh"`.
2. **Run it**, and answer its questions (the defaults are safe):
   ```bash
   bash setup-machine.sh
   ```
   It asks where the standards repository goes: `~/aiDevStandards` on a new machine, otherwise
   the checkout the machine uses. Then it:
   - clones or pulls that repository, and installs the `repo-template` command;
   - writes `AI_DEV_STANDARDS` into a marked block of your shell profile (on a Mac, once you
     store a GitHub token in the Keychain ([1.1](#11-optional-tools)), also a line that reads it);
   - shows what `repo-template globals` would change (links for the five global skills, Claude
     Code settings, any MCP server this machine activated, the Git ignore lines in the file
     your Git reads),
     and applies it when you say yes. On a machine set up before the
     [minimal global defaults](docs/skill-packs.md#minimal-global-defaults), it also removes
     the 46 former global skill links, turns seven plugins off and removes the MCP servers
     that used to be installed everywhere;
   - offers each optional tool in [1.1](#11-optional-tools), with "no" as the default.

   - **Backups:** its block in your shell profile, and the settings, MCP and ignore files
     `globals` changes, are backed up to `~/.repo-template/backups/<time>/` first. (`uv`'s own
     setup adds a `PATH` line to your shell's startup files.)
   - **When something fails:** a failed clone or install stops it with a message and exit 1. A
     failed `globals` or profile step is reported, the rest still runs, and it exits 1 at the
     end. A failed optional tool is reported with the command to run later.
   - **Again any time:** it changes only what is missing or out of date. `--yes --dir PATH`
     answers every question with its default (it installs `uv` if needed, creates the folder and
     applies `globals`, but installs no optional tool); `--help` lists the options.
3. **Check it worked.** Open a new terminal, then:
   ```bash
   bash "$AI_DEV_STANDARDS/setup-machine.sh" --check   # each part: ok, or ! and what to do
   claude mcp list                                    # none from repo-template until you activate one
   ```
   `--check` changes nothing and exits 1 while a `!` line is left (`--offline` skips asking
   GitHub whether the checkout is current). Restart Claude Code (and Codex) so they pick up the
   new settings and servers.

To do these steps by hand instead, see [Appendix A](#appendix-a-setting-up-a-machine-by-hand).

### 1.1 Optional tools

The script offers each of these, at the versions `.agents/machine-tools.json` pins: each the
newest release at least one day old, except `typescript-language-server` 5.3 and TypeScript 6,
held back on purpose (6 needs Node 22.22, and TypeScript 7 has no `tsserver`). See the
[per-machine tool notes](docs/machine-settings.md#per-machine-tools). The commands below
are for installing one by hand; `--before` (the day
after the newest pin in the command was published) keeps each package's dependencies to
releases that old too.

| Tool | For | macOS | Linux |
| --- | --- | --- | --- |
| Language servers, Playwright CLI | the `typescript-lsp` and `pyright-lsp` plugins; the `playwright-cli` skill (`playwright` pack) | `npm install -g --ignore-scripts --before=2026-09-29T00:00:00Z typescript-language-server@5.3.0 typescript@6.0.3 pyright@1.1.414 @playwright/cli@0.1.22`, then `playwright-cli install-browser chromium` | the same |
| Azure CLI (`az`) | the `azure` and `foundry` packs | `brew install azure-cli` | Microsoft's packages: [install the Azure CLI on Linux](https://learn.microsoft.com/cli/azure/install-azure-cli-linux) |
| Azure Developer CLI (`azd`) 1.40.2 | the same packs | from [its release](https://github.com/Azure/azure-dev/releases): `azd-darwin-arm64.zip` (Apple silicon) or `azd-darwin-amd64.zip` | from the same release: `azd-linux-amd64.tar.gz` or `azd-linux-arm64.tar.gz` |
| GitHub token | the optional GitHub MCP server | a fine-grained, read-only token in the Keychain (the script stores it and reads it from your profile) | a file only you can read, sourced by your profile (below) |
| Codex CLI | Codex | `npm install -g --ignore-scripts --before=2026-12-16T00:00:00Z @openai/codex@0.178.0` | the same |
| Stagehand `browse` CLI | the `stagehand` pack's `stagehand-browse` skill (Node 22.18 or later) | `npm install -g --ignore-scripts --before=2026-11-20T00:00:00Z browse@0.12.0` | the same |

- **Azure:** after installing `az`, run `az login` and pick the subscription with
  `az account set --subscription "<name>"`. On a Mac the script installs `az` with Homebrew
  (install it first from [brew.sh](https://brew.sh)), which takes the current release: the one
  exception to the one-day rule. It installs `azd` as `~/.local/bin/azd` whenever the one on
  your `PATH` isn't the pinned version, only once the download's SHA-256 matches the pin, then
  runs `azd config set auth.useAzCliAuth true`. An `azd` elsewhere (Homebrew's, say) is named,
  for you to remove, so the pinned one runs. By
  hand, compare the asset's SHA-256 (`shasum -a 256` on a Mac, `sha256sum` on Linux) with its
  `sha256` in `.agents/machine-tools.json` before you put `azd` on your `PATH`.
- **GitHub token on Linux:**
  ```bash
  install -m 600 /dev/null ~/.config/github-token        # then put this line in it:
  #   export GITHUB_PERSONAL_ACCESS_TOKEN=<your token>
  echo '[ -f ~/.config/github-token ] && . ~/.config/github-token' >> ~/.bashrc   # or ~/.zshrc
  ```
- **Codex:** after installing it, run `codex` once, then the setup script again, so Codex gets
  its MCP servers.
- **Stagehand:** the `stagehand` pack is self-hosted, with no Browserbase account. Its MCP
  server launches the machine's Chrome (or attaches to `STAGEHAND_CDP_URL`) and asks the
  OpenAI-compatible model you host. Set these in your shell profile, outside the script's
  block, then restart the client:
  ```bash
  export STAGEHAND_MODEL_BASE_URL=http://127.0.0.1:8000/v1   # your server, ending in /v1
  export STAGEHAND_MODEL=<the model it serves>
  # export STAGEHAND_MODEL_API_KEY=...                       # only if the server needs a key
  ```
  The model must return JSON for a JSON schema (vLLM, Ollama and llama.cpp's server can). The
  script's profile block already turns off the `browse` CLI's telemetry and update check.
- **Figma:** in a repository with the `figma` pack, sign in to Figma's server once per client:
  `/mcp` in Claude Code (select `figma`, then authenticate in the browser), or
  `codex mcp login figma`. A personal access token can't sign it in; keep `FIGMA_TOKEN` in your
  shell profile, outside the script's block, for publishing Code Connect mappings
  (`FIGMA_ACCESS_TOKEN="$FIGMA_TOKEN" npx figma connect publish`). It needs the Code Connect:
  Write and File content: Read scopes, and lasts 90 days at most.
- **MongoDB:** in a repository with the `mongodb` pack, the official server runs in read-only
  mode and reaches the deployment named by `MDB_MCP_CONNECTION_STRING` (or several, as a JSON
  object in `MDB_MCP_CONNECTION_STRINGS`). Set it in your shell profile, outside the script's
  block, with a user that has read-only roles, then restart the client; without it, the
  `connect` tool takes a connection string per session. Atlas tools need
  `MDB_MCP_API_CLIENT_ID` and `MDB_MCP_API_CLIENT_SECRET` too.
- **Plugins that need a sign-in:** greptile (`/greptile:login` in Claude Code) and atlassian
  (authorize it in `/mcp`). Both are installed off: turn one on with `/plugin` first.

### GitHub MCP authentication

No MCP server is installed by default. To connect GitHub on this machine, run
`repo-template globals --allow-mcp github`: it configures the server for Claude Code and Codex
and keeps the managed duplicate Claude plugin off. `--revoke-mcp github` takes it out again.
Its hosted `/mcp/readonly` endpoint exposes read tools only.
Use a fine-grained token with read access to the repositories needed for your chosen account;
organization policy/SSO approval may also apply. The MCP token, `gh` account and Git SSH identity
are separate. Never put a token value in the standards catalog or client configuration.

Export `GITHUB_PERSONAL_ACCESS_TOKEN` in the environment that launches each client, using your
machine's existing secret setup. A repository `.env` alone is not a machine-wide environment.
For a deliberate one-session launch from a trusted `.env`, uv can pass its values to the client:

```bash
uv run --no-project --env-file /path/to/trusted/.env -- claude
uv run --no-project --env-file /path/to/trusted/.env -- codex
```

Restart clients after configuration/environment changes and check GitHub in their MCP panel.
A successful read confirms authentication; `globals --check` alone confirms configuration.
The global `github-workflow` skill covers account context and PR/CI work, and `github-issues`
(`github` pack) covers issue tracking. Requested writes use separately authorized `gh` access.

## 2. Update or adopt a repository

Update the machine first: a repository written by a newer repo-template stops `check` and
`update` with "newer than this repo-template".

**Which kind of repository is it?**

```bash
cd /path/to/repo
grep -h '"profile"' .repo-template.json .git/repo-template.json 2>/dev/null
```

| It prints | Go to |
| --- | --- |
| `"profile": "python-uv"` or `"profile": "packs-only"` | [2.1 Update a templated repository](#21-update-a-templated-repository) |
| `"profile": "personal"` | [2.2 Update a personal repository](#22-update-a-personal-repository) |
| nothing | [2.3 Adopt a repository](#23-adopt-a-repository) |

To see which of your repositories need updating, check several at once; each gets one line
(`current`, what it would change, or `no manifest`):

```bash
repo-template check ~/code/service-a ~/code/web-b ~/code/tool-c
```

Or ask Claude Code to "update every repository on this machine": the `repo-template` skill finds
the adopted ones, checks them together, and updates each by its kind (on a branch, with a commit,
for the templated ones), then asks you about each push.

**Playwright is a pack now.** The `playwright` MCP server and the `playwright-cli` skill used to
be global; `globals` removes those global copies. A repository that drives a browser with them
adds the pack (with `--personal` for a personal repository):

```bash
repo-template check . --pack playwright
repo-template update . --pack playwright
```

### 2.1 Update a templated repository

1. Preview: `repo-template check .` If it prints "Standards are current.", you're done.
2. Start a branch from an up-to-date `main`:
   ```bash
   git switch main && git pull && git switch -c chore/repo-template-update
   ```
3. Apply: `repo-template update .` In a terminal it shows a diff for each file that differs from
   the baseline and asks:

   | Key | Choice |
   | --- | --- |
   | `o` | use the baseline |
   | `k` | keep yours (asked again only when the baseline's version changes) |
   | `m` | merge change by change |
   | `a` | always keep yours (never managed again) |
   | `s` | skip for now |

   Exit 2 means something is still waiting: a baseline file you haven't decided (run `update`
   again in a terminal), or another `!` line, which says its own fix.
4. Check:
   - every repository: `repo-template check .` prints "Standards are current.";
   - the full baseline also: `uv run pytest && uv run ruff check . && uv run ruff format --check . && uv run mypy src`.
5. Commit and push, then open a pull request:
   ```bash
   git add -A && git commit -m "chore: update repo-template" && git push -u origin HEAD
   ```

### 2.2 Update a personal repository

```bash
git status --short > /tmp/before.txt
repo-template update .
git status --short | diff /tmp/before.txt - && echo "nothing the team sees changed"
```

There is nothing to commit. To add a pack: `repo-template update . --pack <name>`. To drop one,
use `repo-template update . --remove-pack <name>`. Individual selections use `--skill`
and `--remove-skill`.

### 2.3 Adopt a repository

**Choose how.** Find out who commits to it:

```bash
git log --format='%an' | sort | uniq -c | sort -rn | head
```

| The repository is… | Use | What gets committed |
| --- | --- | --- |
| also other people's (a team's) | personal | nothing |
| yours, Python with uv | the full baseline | the baseline files, `.repo-template.json`, `.mcp.json` if a pack has servers |
| yours, another stack (TypeScript, say) | packs only | `.repo-template.json`, `.mcp.json` if a pack has servers |

Pick packs from the [pack table](SKILL_CATALOG.md#packs).
`dev-workflows` overlaps skills every machine already has (code review, debugging, tests,
architecture, requirements): add it only where you want both. It also includes the standalone
Ponytail skill: invoke `/ponytail full` for the smallest complete implementation, `lite` to
present the smaller option, or `ultra` to challenge unnecessary scope. Say "stop ponytail" to
end the session mode. Its plugin hooks and dashboard are not installed. `atlassian` needs an
Atlassian MCP server you connect and sign in to yourself; the pack brings none.

The [evaluated workflow selection](docs/skill-evaluation.md) adds eight portable Addy-derived
skills. Choose `delivery` for quality constraints, version-verified implementation and release
readiness; `performance` for measured optimization and web audits; `api` for compatibility and
idempotency; `sre` for feature instrumentation; and `dev-workflows` for simplification and
migration. For example: `repo-template update <repo> --pack delivery --pack performance`.
Existing pack users receive additions on their next `update`. These install skills by name,
not Addy's nine slash-command aliases, plugin hooks or personas.

Full-baseline `new` and `update` create `docs/agents/workflow.md` when missing. New AGENTS files
direct agents to use the `repo-template` skill and CLI before substantial implementation or when
a capability is missing. The guide covers catalog discovery, current selections, relevant
additions, `check`, `update --no-input` and verification. The terminal picker is for humans.
Existing AGENTS and workflow files are preserved even if they still contain older generated
text. To equip an established repository, manually merge the guide's **Equip the project with
relevant skills** section and the [AGENTS instruction](docs/engineering-workflows.md#equip-an-existing-project).
Retain project conventions and the recorded adoption profile. Packs-only and personal adoption
leave project docs alone; use the global `repo-template` skill for personal selection. `setup-matt-pocock-skills` configures tracker/triage/domain choices only when needed;
it does not install skills, require a remote for local work, or replace the CLAUDE import stub.
`code-review` includes uncommitted and relevant untracked work when requested.

`globals --upstream` checks both vendored skills and derived inputs. A changed derived input
requires manual comparison and merge; `--upgrade` never overwrites local adaptations. Deferred
skills and reasons are recorded in `.agents/skill-sources.json`; revisit them deliberately when
requirements change. No machine setup or deployment is implied by a readiness review.

### Verify the taxonomy checker

After updating the standards checkout, run the [bundled taxonomy example](docs/skill-packs.md#try-the-taxonomy-checker)
from its root. In a project that has selected `taxonomy-design`, you can also run
`uv run scripts/skos_check.py references/document-types.ttl` from the installed skill directory.
uv fetches the script's RDFLib dependency on first use. The sample should print
`3 concepts, 0 errors, 0 warnings`.

### MCP development updates

Follow the [MCP development baseline](docs/mcp-servers.md#mcp-development-baseline) and its locked fixtures.
The machine catalog supplies current guidance; project lockfiles still choose application SDKs.
After updating a clean standards checkout and reconciling globals, run the installed CLI's
`check` and `update --no-input` against a clean repository branch/worktree, then repeat `check`.
Existing `mcp` pack selections gain the new specialist skills; individual selections stay individual.
For personal adoption, compare Git status before and after. Keep active application work isolated.

If the machine standards checkout is dirty, preserve and review its edits before updating.
Only restore edits when authorized, after a verified backup; never discard them to make a pull work.
Avoid recursively formatting `.agents` or `.claude` links: these resolve into the machine catalog.
`globals --upstream` reports development-package drift; review and test it rather than running an
application-wide SDK upgrade. Inspector 2.12 needs Node >=22.19; the fixture uses Node 22.22.0.

### Apply a professional role recipe

List the available roles with `repo-template globals --list roles`. To see what the architect
and researcher roles would contribute to an adopted checkout, run this there:

```bash
repo-template globals --list roles --role ai-solutions-architect --role researcher --repo .
```

Look for `architecture-designer` from the architect role and `source-driven-development`
from both roles. Any existing project choices have an explicit source label. This is a
read-only preview on both machine profiles.

To use both skills in an **already adopted project**, select the catalog pack
`enterprise-architecture`. It supplies exactly those two skills and has no MCP servers.

```bash
repo-template check . --pack enterprise-architecture
```

A preview that proposes changes exits with code 1. Read its output before proceeding.
A full Python/uv adoption can include baseline updates. If the
preview matches what you want, apply it and verify:

```bash
repo-template update . --pack enterprise-architecture
repo-template check .
```

A clean final check prints `Standards are current.` Start a fresh agent session in the project
if needed, then try: “Use architecture-designer to compare two designs for searching our
document library. What evidence would help us choose?” For a first-time setup in someone
else’s repository, use the [personal adoption example](docs/professional-roles.md#review-an-azure-document-search-proposal).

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

Some packs exclude each other: `globals --list packs` shows `excludes:` for them. `playwright`
and `stagehand` do, so a repository has one browser stack, and `check` or `update` refuses a
selection with both, changing nothing. Switch in one command:
`repo-template update . --pack stagehand --remove-pack playwright`.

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

For Cloudflare's audit workflow, add `security` with `repo-template update <repo> --pack security`
(repositories already using that pack get it on their next `update`). Invoke `/security-audit`
explicitly and state the scope, `quick`, `standard`, or `deep` profile, and an agent-invocation
budget. Full audits require Node.js and subagents; executing target code also requires the
[sandbox controls for security audits](docs/engineering-workflows.md#optional-workflows). The skill does not
install a sandbox. Missing controls leave execution-dependent findings as `needs_validation`.
Reports default to `~/security-audit-skill/<repo-name>/run-<N>` outside the target repository.

**Personal** (also other people's repository):

1. `git status --short > /tmp/before.txt`
2. Preview: `repo-template check . --personal --pack <name>`
3. Apply: `repo-template update . --personal --pack <name>`
4. Check: `git status --short | diff /tmp/before.txt -` prints nothing, and `claude mcp list`
   shows the packs' servers.

It refuses a subfolder (run it at the top of the checkout), a linked worktree, a sparse checkout,
and a repository that has a `.repo-template.json` of its own. To undo it: set both `skill_packs` and `individual_skills` to
`[]` in `.git/repo-template.json`, run `repo-template update .`, then delete
`.git/repo-template.json` (deleting it first leaves the links, the ignore block and the servers
behind).

**The full baseline** (yours, Python with uv):

1. Look first. The baseline adds a pre-commit hook and CI that block every commit until these
   pass:
   ```bash
   uv lock --check                 # no uv.lock yet is fine: update creates it
   uvx ruff check --select E,F,I,B,UP,SIM --line-length 100 . --statistics | tail -3
   uvx ruff format --check --line-length 100 . | tail -1
   uv run --with mypy mypy --strict src | tail -1
   uv run --with pytest pytest -q | tail -1
   ```
   With hundreds of findings, clean up first, or adopt it packs-only for now.
2. Start a branch: `git switch main && git pull && git switch -c chore/adopt-repo-template`
3. Preview: `repo-template check . --pack <name>` (`--pack` is optional and repeatable).
4. Apply: `repo-template update . --pack <name>`, and decide each file that differs (the keys in
   [2.1](#21-update-a-templated-repository)).
   - **Adds:** `AGENTS.md`, `CLAUDE.md`, `GLOSSARY.md`, `docs/adr/`, the CI workflow,
     Dependabot, the PR template, the pre-commit hook, the pre-push hook that fills in pull
     request descriptions, the hooks that draft and check commit messages
     (`core.hooksPath .githooks`), `scripts/pr`, and
     `tests/test_smoke.py`, which expects `__version__` in `src/<package>/__init__.py`, equal to
     the project's version (`uv init --package` doesn't define it: add it, or delete the test).
   - **Merges:** `pyproject.toml` and `.gitignore`, then refreshes `uv.lock`.
   - **Leaves alone:** a tool the project already configures keeps its settings, and code in
     `src/` but not in `src/<package>/`, or where a `[tool.uv.build-backend]` `module-root` or
     `module-name` puts it, keeps its layout.
5. Fill in the Purpose and Boundaries sections of `AGENTS.md`.
6. Check: `uv sync --dev && uv run pytest`, and `repo-template check .` prints "Standards are
   current."
7. `git add -A && git commit -m "chore: adopt repo-template" && git push -u origin HEAD`, then
   open a pull request.

**Packs only** (yours, another stack):

1. `git switch main && git pull && git switch -c chore/repo-template-packs`
2. Preview: `repo-template check . --packs-only --pack <name>`
3. Apply: `repo-template update . --packs-only --pack <name>`
4. `git add -A && git commit -m "chore: adopt repo-template skill packs" && git push -u origin HEAD`
   (the skill links are ignored, so this commits only `.repo-template.json` and any `.mcp.json`).

Later runs need no flag: `repo-template update .`

## Troubleshooting

### Vendored skill files reported as untracked

An inherited `GIT_INDEX_FILE`, `GIT_DIR` or `GIT_WORK_TREE` can make older versions
of globals inspect another checkout's index. Current versions clear that context for
catalog validation. To diagnose a Mac installation, run these read-only commands in a
fresh terminal from the standards folder.

```bash
repo-template --version
git status --short -- .agents/packs/microsoft-foundry
git diff -- .agents/packs/microsoft-foundry/SKILL.md
git ls-files -- .agents/packs/microsoft-foundry/scripts/check-and-setup-dependencies.sh
repo-template globals --check --standards-root "$PWD"
```

The version output identifies the installed checkout. The tracked-file query should print
the script's path. If the error persists in a fresh terminal, compare the installed checkout
with the folder being checked and inspect the reported local changes before replacing files.
When an organization supplies a copy, it must preserve the standards repository's Git metadata
for vendored integrity checks. Keep a backup of local additions while restoring a complete
checkout from the organization's source.

If validation reports the same skill in both `.agents/skills` and `.agents/packs`,
inspect `.agents/.skill-lock.json` for a local change too. A duplicate installation
can replace the lock entry while the provenance record still identifies the vendored
version. Back up the duplicate folder and current lock file, move the duplicate outside
the catalog, and restore only that skill's lock entry from the known-good standards
revision. Run globals again to reconcile its generated provenance comment and validate
the retained skill folder.

| You see | Do |
| --- | --- |
| `newer than this repo-template` | pull the standards repository: `git -C "$(dirname "$(readlink ~/.agents)")" pull --ff-only`, then run it again |
| `Git wouldn't ignore this link` | run `repo-template globals` (it writes the ignore lines into the file Git reads), or add `.claude/`, `.agents/` and `.codex/` to the repository's `.gitignore` |
| exit 2 and `!` lines | a baseline file waiting for a decision: run `update` in a terminal; any other `!` line says its own fix (for `globals`, see the last row) |
| Claude Code asks to approve MCP servers | they're from the repository's `.mcp.json`: approve the ones you want (a personal repository never asks) |
| `playwright` isn't connected in `claude mcp list` (run in a repository with the `playwright` pack) | check `node --version` (22 or 24) and that `npx` is on the `PATH` Claude Code starts with, then restart Claude Code |
| a browser tool fails with `Chromium distribution 'chrome' is not found` | install Google Chrome (section 1) |
| Codex doesn't see a repository's servers | Codex reads `.codex/config.toml` only in a project you trust |
| the pre-commit hook blocks a commit | it runs the checks: fix what it reports |
| a pull request's description isn't filled in | read `.git/pr-description.log`: the pre-push hook needs `claude` and `gh` signed in (with a `gh` account that can edit the pull request), and leaves a description someone wrote alone |
| a pull request opened long after the push has no description | run `scripts/pr`: the pre-push hook waits 10 minutes for the pull request, and the script fills it in at once |
| `git commit` waits before the editor opens | the prepare-commit-msg hook is drafting the message with `claude -p`: `COMMIT_MESSAGE=0` turns it off, `COMMIT_MESSAGE_WAIT` shortens the wait (default 60 seconds), `COMMIT_MESSAGE_MODEL` names a faster model |
| a commit stops with `the subject ... doesn't say what changed` | the commit-msg hook wants more than "update" or "wip": say what the change does, or commit with `git commit --no-verify` |
| a workflow of the repository's own also fills in pull request descriptions | keep one: they race for a blank description. To keep the workflow, delete `.githooks/pre-push` and add it to `project_owned` |
| `globals` reports `changed on this machine; kept` or `configured by hand; kept` | yours wins; set it back to the standard's value to follow the standard again |

## Appendix A: setting up a machine by hand

What `setup-machine.sh` does, step by step. On a Mac the standards repository goes in your home
folder (`~/aiDevStandards`): macOS keeps the top of the disk read-only.

1. **A machine set up before 0.4.2:** check whether `~/.claude/settings.json` is a link into a
   standards checkout:
   ```bash
   readlink ~/.claude/settings.json    # ".../.claude/settings.json" inside a repo-template checkout
   ```
   If it is, migrate once, so this machine's settings carry over (a link into your own dotfiles
   isn't this case: skip it):
   ```bash
   link=$(readlink ~/.claude/settings.json) && cd "${link%/.claude/settings.json}" &&
     cp .claude/settings.json ~/claude-settings-before-0.4.2.json &&
     git checkout -- .claude/settings.json && git pull &&
     cp ~/claude-settings-before-0.4.2.json .claude/settings.json &&
     repo-template globals && rm .claude/settings.json
   ```
2. **Get the standards repository.**
   - A new machine:
     ```bash
     git clone https://github.com/bennwitt/repo-template.git ~/aiDevStandards
     ```
   - A checkout that exists: `checkout=$(dirname "$(readlink ~/.agents)")`, then
     `git -C "$checkout" pull --ff-only` (on `main`, with no uncommitted changes).
3. **Install the command:** `uv tool install --editable --force <checkout>`, then
   `uv tool update-shell` (puts `~/.local/bin` on `PATH`). Being editable, a later `git pull`
   updates it.
4. **Set `AI_DEV_STANDARDS`** in your shell profile (`~/.zshrc`, or `~/.bashrc` for bash on
   Linux): `export AI_DEV_STANDARDS="<checkout>"`. Then `globals` needs no `--standards-root`.
5. **Apply the globals:** `repo-template globals --check` (what would change), then
   `repo-template globals`.
   - **What it does:** links `~/.agents` and the five global skills, merges the portable settings
     into `~/.claude/settings.json`, installs the MCP servers this machine activated with
     `--allow-mcp` (none by default), and writes `.agents/`, `.claude/`,
     `.codex/`, `.playwright-cli/` and `.playwright-mcp/` into the file Git reads for ignores
     (`core.excludesFile` when set, else `$XDG_CONFIG_HOME/git/ignore`, else
     `~/.config/git/ignore`).
   - **Exit 0:** applied.
   - **Exit 2:** something on this machine was kept (a setting or MCP server you changed, a
     file it didn't create): read the `!` lines.
   - **Exit 1:** an error; fix it and run it again.
6. **The optional tools:** [1.1](#11-optional-tools).

## Selective Superpowers guidance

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

## Catalog freshness, native providers and optional writes

Before catalog maintenance, read [the maintenance guide](docs/maintenance.md). Inspect with
`repo-template globals --upstream --force --json --standards-root .`; preview application with
`repo-template globals --upgrade --auto --dry-run --catalog-only --standards-root .`.
The default freshness threshold is 24 hours, independent of the one-day executable-release
cooldown. Missing evidence warns while allowing validated local assets to be used offline.

Native plugins are optional and client-qualified, for example
`repo-template globals --check --plugin codex:langchain-mcp@langchain-plugins`.
Apply only after reviewing the provider; use `--remove-plugin` to restore managed fallback
assets, then reconcile affected repositories with `check`/`update`. Customized content is kept.
Every optional server is activated per machine with `--allow-mcp NAME`: the read-only
`github`, `huggingface` and `microsoft-learn`, and the write-capable `langsmith` and
`azure-write`. Remove that grant with `--revoke-mcp NAME` (`--allow-write-mcp` and
`--revoke-write-mcp` are the same flags under their earlier names). Client authentication stays machine-owned.
`--allow-write-mcp playwright-unsafe` is a pack server: after granting or revoking it, run
`repo-template update .` in each repository with the playwright pack. It goes to Claude Code's
local scope and the ignored `.codex/config.toml` only, and Claude Code asks before each
`browser_run_code_unsafe` call, which runs code in the server's process with your permissions.
`--allow-write-mcp figma-write` works the same way for the figma pack: it adds Figma's write
tools (editing the canvas, creating files, uploading assets), Claude Code asks before each
write, and you sign in to `figma-write` separately. Grant it only to people who write to the
canvas.

Updates are ad hoc. The CLI needs no maintenance App; the optional manually dispatched workflow
needs the scoped App and branch settings described in the guide. Optional native
and legacy LangChain examples run in separate locked environments under `examples/mcp/`.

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
