---
name: repo-template
description: "Create, adopt and update repositories with repo-template: full, packs-only or personal profiles; check, update and preserved-file resolution. Use when bringing one or all repositories to standard, adopting a team repository, or adding relevant packs and individual skills for project work."
---

# repo-template

`repo-template` renders a project baseline into repositories and never overwrites what a project
changed: it preserves the file and reports it. `repo-template --help` lists every flag; this skill
covers the judgement calls the CLI leaves to you.

If `repo-template` isn't on `PATH`, the machine isn't set up: ask the user to run
`setup-machine.sh` from the standards repository (`HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md`,
section 1).

## Choose the path first

For a multi-repository workspace, keep shared guidance in the parent and target the
named child repository. For a populated child, preview and adopt it in place using
`check` and `update`. Leave existing documents and their staging decisions with the user.
When asked for a full Azure Repos baseline, including in a folder that has no Python files
yet, use `--hosting azure-devops` on both commands. This also migrates a 0.8 GitHub scaffold.
The Azure DevOps pack selects skills independently of the host. Add relevant domain packs
to the same preview and update, for example `--pack retrieval` for a search-focused context
layer. Resolve conflicts with the usual preserved-file workflow. The generated
`docs/agents/azure-devops.md` covers pipeline registration and required PR build validation.

Read the profile: `grep -h '"profile"' <repo>/.repo-template.json <repo>/.git/repo-template.json 2>/dev/null`

- `personal`: follow **A team's repository**.
- `python-uv`, `azure-devops` or `packs-only`: follow **Bring a repository to standard**. Every run follows the
  recorded profile, so pass no adoption flag.
- No manifest: find out whose repository it is before anything runs
  (`git -C <repo> log --format='%an' | sort | uniq -c | sort -rn | head`).
  - Other people commit to it: follow **A team's repository**. When unsure, ask the user.
  - The user's own, without a `pyproject.toml` (another stack): adopt it packs-only with
    `--packs-only --pack <name>` in step 1 and 2 below.
  - The user's own Python/uv repository: **Bring a repository to standard**.

## Bring a repository to standard

1. **Plan.** Start from a clean working tree (`git status`) on a branch
   (`chore/repo-template-update`), so the final commit holds only standards changes. Run
   `repo-template check <repo>`. Exit 0 means the repository is current: stop here. Otherwise
   read the plan: `+` create, `~` update, `-` remove, `!` preserved.
2. **Apply.** Run `repo-template update --no-input <repo>`.
   - Exit 0: go to step 4.
   - Exit 1: fix what an error line says, then rerun. Errors win over preserved files, so a
     run can exit 1 with `!` lines too: fix the error first.
     - `x` lines: a missing tool (git, uv), a failed `uv lock`, or `skill pack '<name>' is listed
       in the repository's manifest but not defined`. For that last one, pull the standards
       repository (`git -C "$(dirname "$(readlink ~/.agents)")" pull --ff-only`) and run
       `repo-template globals`, or remove the pack from `skill_packs` if it was renamed or
       dropped.
     - A `repo-template: error:` line means the command couldn't run at all: `--pack` named an
       unknown pack, the selection has two packs that exclude each other (ask which to keep,
       then add `--remove-pack` for the other), the manifest doesn't parse, or the manifest was
       written by a newer version (pull the standards repository).
   - Exit 2: go to step 3.
3. **Resolve every preserved file** (each `!` line), by case:
   - **A managed file that differs** (CI workflow, Dependabot config, PR template, one of the
     four Git hooks under `.githooks/`, `scripts/pr`): render a pristine baseline with
     `repo-template new <name> --parent "$(mktemp -d)" --no-git --no-lock` and diff the two.
     In a repository the baseline didn't generate, every differing managed file lands here,
     because no generation hash proves it unedited. Decide each file:
     - the difference is cosmetic, or the baseline is stricter (SHA-pinned actions,
       `permissions`, `--locked`): copy the baseline version over it;
     - the project made a deliberate choice that should hold for good: merge the baseline's
       improvements into the project's file, then add the path to `project_owned` in
       `.repo-template.json`;
     - the project's version should stay, but a later baseline change should still come up:
       that is an accepted difference, and only `k` in a terminal records it. Ask the user to run
       `repo-template update <repo>` in their own terminal for that file;
     - the intent is unclear: ask the user which version wins.
   - **`(invalid JSON)` or `(invalid TOML)`**: the file doesn't parse; VS Code files with comments
     or trailing commas are the usual cause. Rewrite it as strict JSON or TOML with every setting
     kept; Claude Code may ask the user to approve edits under `.vscode/`.
   - **`(couldn't merge the baseline's entries)`**: the file is valid, but its layout defeated the
     merge. Add what the baseline wants by hand (compare with the pristine baseline's
     `pyproject.toml`: missing dev dependencies, tool tables for tools the project doesn't
     configure), then rerun.
   - **`CLAUDE.md (now AGENTS.md …)`**: the agent guide lives in `CLAUDE.md`, so Codex can't
     read it. `git mv CLAUDE.md AGENTS.md`, then write a new `CLAUDE.md` containing only
     `@AGENTS.md`.
   - **`CONTEXT.md (now GLOSSARY.md …)`**: `git mv CONTEXT.md GLOSSARY.md`, move the Purpose and
     Boundaries sections into `AGENTS.md`, and keep only terms in the glossary, in the format the
     `domain-modeling` skill (`planning` or `codebase-design` pack) describes. Then repoint every reference: `git grep -n CONTEXT.md`.
   - **`(Git wouldn't ignore this link; …)`**: the machine's global Git ignore doesn't reach this
     repository. Ask the user to run `repo-template globals` (it writes the ignore block into the
     file Git reads), or add `.claude/`, `.agents/` and `.codex/` to the repository's `.gitignore`.
   - **`(not a link …)`, `(a link this tool didn't make …)`, `(edited in this repository; kept)`**:
     something of the project's sits where repo-template would write. Ask the user before
     removing or replacing it.

   Rerun `repo-template update --no-input <repo>`; this step is done when it exits 0. An exit 1
   goes back to step 2's exit-1 handling.
4. **Verify and commit, by profile.** `repo-template check <repo>` must print "Standards are
   current." Then:
   - `python-uv`: `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .` and
     `uv run mypy src` pass; commit everything in one commit, including `.repo-template.json`
     and `uv.lock`.
   - `packs-only`: commit `.repo-template.json`, and `.mcp.json` when a pack has servers.

Keep the default hook and lockfile steps. `--no-hooks` and `--no-lock` exist for repositories
where another system owns the Git hooks or the lockfile. When the repository already fills in
pull request descriptions itself (a workflow such as `.github/workflows/pr-template.yml`, or a
post-commit hook that drafts one), it races the baseline's pre-push hook for a blank
description: ask the user which to keep. To keep theirs, delete `.githooks/pre-push` and add it
to `project_owned`.

On GitHub hosting the baseline also checks commit messages. `.githooks/commit-msg` stops a commit
whose subject is a single word, or only words such as "update" and "wip": write a subject that says
what changed instead of skipping the hook (`git commit --no-verify`). `.githooks/prepare-commit-msg`
drafts a message with `claude -p` only when an editor is about to open on an empty one, so a commit
made with `-m` is never drafted. `scripts/pr` pushes the branch, opens its pull request and fills in
the description at once: it is the user's to run, like any push.

## Every repository on this machine

1. **Find them.** Ask which folders hold the user's repositories, unless they said. Resolve
   each folder's links first (`cd <folder> && pwd -P`), then list the adopted repositories in
   the resolved folders:
   `find <resolved>... -maxdepth 6 \( -name node_modules -o -name .venv \) -prune -o -name .git -type d -prune -exec sh -c 'test -f "$1/repo-template.json"' sh {} \; -print -o -name .repo-template.json -print 2>/dev/null`.
   Each repository is the folder above a printed path (a `.git` folder is a personal
   repository's). Leave out the standards checkout, `dirname "$(readlink ~/.agents)"`:
   `setup-machine.sh` keeps it current on `main`. A repository with no manifest isn't adopted:
   leave it out unless the user asks to adopt it.
2. **Plan.** `repo-template check <repo> <repo> ...` prints one line each: `current`, or what
   `update` would do there. Show the user the lines that aren't current; this step is done when
   they have said which to update (all of them, unless they say otherwise).
3. **Update them one at a time**, each by the path its profile picks (**Choose the path
   first**): a personal repository in place; the others on a branch started from an up-to-date
   default branch (`git switch main && git pull --ff-only`), verified and committed as step 4 of
   **Bring a repository to standard** says. A repository that can't switch branches, or stops on
   something only the user can decide, waits for the end; go on with the next.
4. **Report** one row per repository: its profile, and the outcome (current; updated, with the
   branch and commit; or waiting, with the decision it needs). Pushing and opening pull requests
   stay with the user: offer them one repository at a time.

## A team's repository

Keep every change on this machine: nothing is committed, and teammates never see a file of it.

1. Save `git -C <repo> status --short` to compare with later.
2. Preview with `repo-template check <repo> --personal --pack <name>`, then run
   `repo-template update --no-input <repo> --personal --pack <name>` (later runs need neither
   flag). The manifest goes to `.git/repo-template.json`, the links into `.git/info/exclude`,
   and the MCP servers to Claude Code's local scope.
3. The step is done when `git -C <repo> status --short` matches what you saved and
   `repo-template check <repo>` prints "Standards are current."

If it refuses: in a subfolder, rerun at the top of the checkout; in a linked worktree, run it in
the main checkout; in a sparse checkout, tell the user personal adoption isn't supported there;
when the repository has its own `.repo-template.json`, it is adopted for everyone: follow
**Bring a repository to standard**. To drop a pack, use `update --remove-pack <name>`; to undo it, set both
`skill_packs` and `individual_skills` to `[]` in `.git/repo-template.json`, rerun `update`,
then delete that file.

## Copilot-only machines using Azure DevOps

Run `bash setup-machine.sh` and choose `copilot-azure-devops`. Use an organization-distributed
standards folder or set `REPO_TEMPLATE_URL` to the internal mirror. Preview machine changes with
`repo-template globals --machine-profile copilot-azure-devops --check`. Setup installs the
azure-devops pack, repo-template, review, debugging and TDD skills in Copilot's personal skills directory
and the read-only Azure DevOps and Microsoft Learn servers. Open the Azure Repos checkout
directly. Supply the organization when reading a work item and complete Entra sign-in in Copilot.

## GitHub Copilot in VS Code

When a maintainer requests Copilot for a full Python/uv repository, preview
`repo-template check <repo> --add-copilot`, apply `repo-template update <repo> --add-copilot`,
and verify with `repo-template check <repo>`. For a new repository use
`repo-template new <name> --add-copilot`. Commit the manifest, VS Code recommendation,
guide and tracked team skills. Developers use their organization's Copilot session
and follow `docs/agents/copilot.md` from a clean clone.

When explicitly requested, add `--copilot-mcp azure-devops`, `--copilot-mcp microsoft-learn` or `--copilot-mcp github`
to the preview and update. Withdraw a selection with `--remove-copilot-mcp NAME`.
Check the shared root `.mcp.json` and preserve project-owned definitions. Pack selection,
machine setup and organization-managed Copilot servers have separate scopes.

## Skill packs

Before substantial implementation, or when the stack or task needs a missing capability,
review the project's dependencies and existing selections with `globals --list --repo <repo>`.
Reuse installed skills and add only useful missing packs or individuals within the user's
authorized scope. Preserve existing selections and the recorded profile. Inspect the full
`check` preview, apply matching flags with `update --no-input`, then verify with `check` and
review the Git diff (personal adoption must leave status unchanged). Read the selected
`SKILL.md` files before use; a fresh agent session may be needed for skill discovery.

Generated AGENTS files direct agents to `docs/agents/workflow.md` for this workflow. Existing
AGENTS and workflow seeds keep their contents, including older generated text. When updating
a project's guidance, merge the discovery instruction and the guide's **Equip the project with
relevant skills** section while preserving its conventions. Packs-only and personal adoption
leave project documentation alone.

Browse with `repo-template globals --list packs` or `--list skills`; add `--repo <repo>`
to mark explicit selections, or `--json` for scripts. Listing is read-only. In a terminal,
`repo-template update <repo> --select` starts with existing choices: toggle numbers or
`pack:NAME` / `skill:NAME`, filter with `/search`, and use `done` to preview before confirming.
Cancel with `q`, EOF or Ctrl-C. A full-profile preview includes baseline changes as well.
For agents and scripts, use `check` then `update --no-input` with repeatable `--pack`, `--skill`,
`--remove-pack` and `--remove-skill`; the picker requires a terminal. First adoption still
needs the appropriate profile flag. Global skills are handled by `globals`.

Five skills are global: `repo-template`, `code-review`, `diagnosing-bugs`, `tdd` and
`github-workflow`. Every other skill, including the ones that were global before, is a pack
skill: a session has it only where the repository selected it. Match the work to a pack:

- `python`: `uv` and `ruff`, for a Python repository.
- `planning`: grilling, `research`, `to-spec`, `to-tickets`, `triage`, `wayfinder`,
  `domain-modeling` and `setup-matt-pocock-skills`.
- `implementation`: `implement`, `implement-spec`, `prototype`, `property-based-testing`.
- `codebase-design`: `codebase-design`, `domain-modeling`, `improve-codebase-architecture`,
  `legacy-modernizer`, `spec-miner`.
- `docker`: Dockerfiles, Compose, GPU serving, and guardrails for destructive commands.
- `github`: `github-issues`, `pr`, `github-actions-hardening`, `git-guardrails-claude-code`.
- `productivity`: `handoff`, `claude-handoff`, `retro`, `teach`, `loop-me`, `wizard`.
- `writing`: `writing-for-agents`, `code-documenter` and the shape, beats and fragments skills.
- `skill-authoring`: `skill-scanner`, `find-skills`, `writing-for-agents`.

`fastapi` now includes the `fastapi` skill, and `security` the `supply-chain-risk-auditor`.
When the task needs one skill, select it alone (`--skill research`). When the user asks for a
skill the session doesn't have, find it with `globals --list skills --repo <repo>` and offer
to add it. In Claude Code, three plugins are on by default (`pyright-lsp`, `typescript-lsp`,
`remember`); the user turns any other on with `/plugin`, and `globals` keeps that choice.

Individual selections live in `individual_skills` alongside `skill_packs`. They bring a
skill's resources, but not siblings or pack MCP servers; choose the pack if those are needed.
Removing one selection preserves skills still supplied by another selection. Version 0.6.0
protects these manifests from older CLIs. New repositories also accept `--skill`.

Domain skills (LangChain, Gradio, knowledge graphs, TypeScript) load in repositories selecting
the skill or its pack; `~/.agents/skill-packs.json` defines the packs. Add one when the repository uses
that framework: `repo-template update <repo> --pack <name>` records it under `skill_packs` and
links its skills into the repository's `.claude/skills/` (Claude Code) and `.agents/skills/`
(Codex), where Git ignores them. To remove a pack, run `update --remove-pack <name>`. Add
`dev-workflows` only when the user asks for it: its review, debugging and testing skills
overlap the global ones. The pack also includes standalone
Ponytail, invoked explicitly with `/ponytail full` for the smallest complete implementation
(`lite` presents the smaller option; `ultra` challenges scope). Say "stop ponytail" to end its
session mode. Its plugin hooks and dashboard are not installed. `atlassian` needs an Atlassian
MCP server the user connects and signs in to; the pack ships none. Browser automation with
Playwright comes only from the `playwright` pack: its MCP server (every optional capability;
`browser_run_code_unsafe` denied) and the `playwright-cli` skill are no longer global, so add the
pack to a repository that needs a browser.

Eight Addy-derived skills complement the core Pocock workflow. Choose `delivery` for quality
constraints, version-verified implementation and release readiness; `performance` for measured
optimization and source-only web audits; `api` for compatibility and retry/idempotency contracts;
`sre` for feature instrumentation; `dev-workflows` for simplification and deprecation/migration.
Add only relevant packs. They install skills by name, not Addy's plugin commands or hooks.
Release readiness assesses evidence and recovery; it does not authorize deployment.

`globals --upstream` checks derived source paths, companion inputs and licenses. Changed derived
inputs require a manual merge preserving local corrections; `--upgrade` does not replace them.
Use `docs/skill-evaluation.md` in the standards repository for the complete selection rationale.

The `security` pack includes Cloudflare's explicitly invoked `/security-audit` alongside the
routine `security-reviewer`. For an audit, state scope, profile (`quick`, `standard`, `deep`),
and an agent-invocation budget. Full audits need Node.js and subagents. Target execution needs
the skill's OS-enforced sandbox and artifact-promotion controls; the pack does not install them.
Missing controls leave affected findings as `needs_validation`. Reports default outside the
target at `~/security-audit-skill/<repo-name>/run-<N>`.

`playwright` and `stagehand` exclude each other, so a repository has one browser stack: choose
`playwright` for Playwright tests and the Playwright MCP, `stagehand` for Stagehand code or
plain-language browser automation. Stagehand is self-hosted, with no Browserbase account; its
MCP server's model tools need `STAGEHAND_MODEL_BASE_URL` and `STAGEHAND_MODEL` set on the
machine, and say so when they're missing.

The `figma` pack is for repositories that build from Figma designs. Its `figma` server is
Figma's remote server, read-only; each person signs in once per client (`/mcp` in Claude Code,
`codex mcp login figma`), and `FIGMA_TOKEN` can't sign it in. Its skills describe Moore's
Figma space (Sandbox, Dev, Prod) and design-to-code with Code Connect.

`retrieval` is for search over documents or records (BM25, vectors, hybrid fusion, reranking,
index choice, evaluation); add `databases` too when it's Postgres with pgvector. `mongodb`
brings MongoDB's skills and its official server in read-only mode, which reads
`MDB_MCP_CONNECTION_STRING` from the machine. `librechat` is for a LibreChat deployment or
code on `@librechat/agents`, as `openwebui` is for Open WebUI. `pi` is for running pi
(`earendil-works/pi`) or building a harness, extension or MCP setup on it; pi reads
`.agents/skills/` itself, but not `.mcp.json`. `prompt-optimization` is for
measuring or optimizing prompts (promptfoo, DSPy, GEPA) and choosing instant versus
reasoning models; `agent-patterns` for designing or auditing an agent's architecture;
`algorithms` for complexity analysis and data-structure choice. `local-inference` now covers
llama.cpp operation and the Llama desktop app.
`pragmatic-design` is for the start of a project or feature that should be solid for one use
case without day-0 enterprise architecture: `seventy-two-percent-plan` writes the one-page plan
(appetite, one-way doors, boring technology, disposable data, deliberately skipped, hardening
path) and `the-fool` stress-tests it.
`knowledge-graph` is for building a graph from documents and retrieving over it (schema,
extraction, entity resolution, `graph-rag` for retrieval design and its equal-budget
evaluation); `taxonomy` for designing a controlled vocabulary or classifying content against
one; `neo4j` when the graph lives in Neo4j. To verify a selected `taxonomy-design` skill, run
`uv run scripts/skos_check.py references/document-types.ttl` from its directory.
The bundled example should report three concepts and zero issues.

## Professional role recipes

Browse the eight recipes with `repo-template globals --list roles`. Preview overlapping
role skills and their origins with `repo-template globals --list roles --role ai-solutions-architect --role researcher`.
Add `--repo .` to include the checkout's explicit packs and skills. For an empty role, use the
supplied-input exercise from the role guide. This preview is read-only.

Select the `enterprise-architecture` pack for architecture decisions and version-sensitive SDK
checks. It groups the existing `architecture-designer` and `source-driven-development` skills.
For a workload decision alone, use `--skill architecture-designer`. Add `--skill hybrid-search`
when retrieval design is in scope. Preview with `check`, apply the same selectors with `update`,
then check again. Use personal adoption for private choices in a team checkout. The standards
repository's `docs/professional-roles.md` contains the Azure review worksheet and client mapping.

## New repositories

`repo-template new <name> --parent <dir> --description "<one line>"`, plus `--pack <name>` for
each pack the project needs. It refuses a non-empty directory. Then fill in the Purpose and
Boundaries sections of the new `AGENTS.md`, and run `uv run pytest` to confirm the baseline works.

Full-baseline repositories receive `docs/agents/workflow.md` as a seed. New AGENTS files point
to it; existing AGENTS and edited guides stay untouched. Offer the pointer for an existing guide
only when relevant. Packs-only/personal adoption writes no project guidance. The setup skill
configures missing tracker/triage/domain choices for installed workflows, not the skills themselves.
Use `setup-matt-pocock-skills` (`planning` pack) only when those conventions are needed; local specs, ordinary tests
and debugging need no tracker setup. Keep CLAUDE import stubs and shared AGENTS authority intact.

## MCP development baseline

The `mcp` pack covers Python and TypeScript clients/servers. `mcp-developer` routes the work;
`mcp-servers` covers Python integration, `fastmcp-server` upstream authoring,
`python-mcp-server-generator` official-SDK scaffolding, and `mcp-typescript-sdk-upgrade-to-v2`
a requested migration. Inspect application lockfiles first; skill updates do not migrate them.

The standards checkout's `.agents/mcp-development.json` and `examples/mcp/` define validated
pins and locked compatibility fixtures. `globals --upstream` reports development drift immediately.
Update fixtures and verify them before accepting a new baseline. Preserve
personal profiles and individual selections during rollout. Use clean worktrees for shared
updates when active repositories contain user work. Format project-owned files only, avoiding
installed skill symlinks that point into the machine catalog.

## Selective Superpowers additions

`review-feedback` is available individually or through `dev-workflows`; `skill-evaluation`
is available individually or through `agent-evals`. Existing global implementation, debugging
and TDD names are retained. Substantial tasks can use execution records; completion claims
track actual tested contents, and established authorization/test seams carry forward.

Reconcile existing pack users to add new members, preserving individual selections and profiles.
Existing workflow seeds stay project-owned: merge the completion/recovery guidance deliberately.
No upstream router, session hook, companion server or transcript collector is installed.
Local adaptations record every attributed input through `derivedFrom` and `additionalSources`;
upstream changes to any of them require a manual reviewed merge. See the standards repository's
`docs/evaluations/superpowers.md` for the complete decision matrix.

## Optional machine MCP servers

`globals` installs no MCP server by default. Three read-only servers are activated per machine,
on the user's request: `repo-template globals --allow-mcp github` (also `huggingface`, and
`microsoft-learn` for Codex); `--revoke-mcp NAME` removes one. Preview with `--check`, and
restart the client afterwards. A machine that had them from an earlier release loses them at
its next `globals`. When a task needs GitHub reads and the server isn't connected, use `gh`.

The GitHub server is GitHub's hosted read-only endpoint for Claude Code and Codex. Authentication
references `GITHUB_PERSONAL_ACCESS_TOKEN` from the client process environment; repo-template never
reads or stores its value. Choose the intended personal or work GitHub account and least-privilege
read access on the machine, then restart the clients. `gh auth` and MCP authentication are separate.
The managed Claude GitHub plugin is disabled to avoid duplicate tools; machine-owned overrides
remain preserved. A current catalog confirms configuration, not an authenticated connection.

## The manifest

`.repo-template.json` records the template version, the project variables, each managed file's
hash as generated, and the lists that belong to the project. Edit only `skill_packs`, `individual_skills`,
`project_owned`, and names in `mcp_kept` (delete one to have repo-template manage that MCP
entry again); `update` maintains the rest.

## Output from `globals`

- **`~/.claude/settings.json … (changed on this machine; kept)`**, **`(removed on this
  machine)`** or **`… (configured by hand; kept)`**: a portable setting or MCP entry differs on
  this machine. It is reported once. Ask the user whether to keep the local choice (nothing to
  do) or take the standard's value (set the entry to the value in
  `.agents/claude-settings.json` or `.agents/mcp-servers.json`, or re-add the rule).
- **`~/.claude/settings.json (a link to …, which repo-template didn't create …)`**: the user
  manages that file elsewhere (dotfiles). Leave it unless they ask.
- **`~/.claude/settings.json` is a link into a standards checkout** (a machine set up before
  0.4.2): follow Appendix A, step 1, of `HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md`.
- Before changing a machine, run `repo-template globals --check`, and `globals` only once the
  user agrees.

## Maintain the catalog or select a native provider

Open `SKILL_CATALOG.md` in the standards checkout to look up a pack, skill, source or MCP server.
See `docs/contributing.md` when updating catalog records.

For upstream freshness, automatic admission, plugin selection/removal, optional write-capable
MCP activation, or manual maintenance workflow activation, read the standards repository's
`docs/maintenance.md`. Updates are ad hoc; start inspection or application only when requested.
Use `globals --upstream` for inspection and `globals --upgrade` for application. Default freshness
is 24 hours; stale evidence warns without blocking offline repository operations. Preview
automatic application with `--upgrade --auto --dry-run --catalog-only`.

Vendored skills remain the default. Preview a client-qualified `--plugin CLIENT:ID` with
`globals --check`; explicit write-capable integrations also need `--allow-mcp` on this
machine. Reconcile affected repositories through normal `check`/`update` after provider changes.
`playwright-unsafe` is such a grant for the playwright pack: grant it only on the user's explicit
request, since its `browser_run_code_unsafe` runs code in the server's process; `update` then
adds it to that machine's local client config only, never to `.mcp.json`. `figma-write` is the
figma pack's grant, for Figma's write tools; grant it only on the user's explicit request too.
Keep customized assets and treat unverifiable plugin components as review-required. Use temporary
homes for fixture validation; native installation on the real machine needs user authorization.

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

## Catalog integrity errors

When globals reports vendored files as untracked, check the installed path with
`repo-template --version` and inspect Git status in that standards checkout. Retry
`repo-template globals --check --standards-root "$PWD"` in a fresh terminal. Older versions
could inherit another repository's Git index from a hook or agent. Current validation clears
that context. If errors persist, compare tracked files and the supplied distribution's Git
metadata before changing the catalog. Preserve local additions for review and use the
machine guide's vendored-skill troubleshooting steps.
