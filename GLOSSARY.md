# repo-template

The single maintained source for repository engineering defaults and portable AI-development
configuration across machines.

## Language

### Repositories and files

**Machine profile**:
The client and hosting combination selected by machine setup. `claude-codex-github` installs
Claude Code and Codex globals. `copilot-azure-devops` installs personal Copilot skills and
MCP servers for Azure DevOps work. Repository adoption profiles govern project files.

**Professional role profile**:
An optional combination of catalog packs and individual skills for a professional outcome.
The read-only role preview expands those references into project skills and reports every
origin. A professional role grants no permission to access a service.

**Repository host**:
The service that hosts the project's Git repository. For full Python/uv adoption,
`--hosting github` selects the GitHub baseline (manifest profile `python-uv`).
`--hosting azure-devops` selects Azure Repos, Azure Pipelines and Copilot
(manifest profile `azure-devops`). The recorded selection follows the repository to each machine.

**Standards repository**:
This Git repository: the CLI, the project baseline, and the portable globals it links into each
machine.
_Avoid_: template repo, dotfiles

**Project baseline**:
The full set of files rendered into a new or existing application repository.
_Avoid_: template, scaffold, skeleton

**Managed file**:
A baseline file that `update` may upgrade only while it is unchanged since generation.
_Avoid_: generated file, owned file

**Seed file**:
A baseline file created whenever it is missing, which then belongs to the project: `update`
never changes one that exists.
_Avoid_: starter file

**Merged file**:
A baseline file that `update` extends with missing entries and never removes from:
`pyproject.toml`, `.gitignore`, and the VS Code JSON files.
_Avoid_: patched file

**Manifest**:
`.repo-template.json` in a repository repo-template manages: its profile, template version, skill
packs, individual skill selections and pack MCP records; for the Python/uv profile also the project variables and the hash of
each file as generated. A personal repository's is `.git/repo-template.json`, with no MCP
records (those are in `~/.repo-template/globals-state.json`).
_Avoid_: lock, state file

**Profile**:
What a manifest says repo-template manages: `python-uv` (full GitHub baseline), `azure-devops` (full Azure Repos baseline),
`packs-only` (selected packs, individual skills and pack MCP servers) or `personal` (the same, for one person). It is
recorded on adoption, and later runs follow it.

**Adoption**:
The first `update` of a repository the baseline didn't create; it records the profile.
_Avoid_: onboarding, migration

**Preserved file**:
A file `update` (or `globals`) leaves for a decision instead of changing it: a `!` line under
"Preserved for manual review", and exit 2.
_Avoid_: conflict, kept file

**Project-owned file**:
A path in the manifest's `project_owned`: `update` never changes or recreates it. A seed file
belongs to the project too, but isn't project-owned until listed.
_Avoid_: owned file

**Accepted difference**:
A managed file the project keeps in its own form, recorded in the manifest with its hash and the
baseline's hash, so `update` stays quiet until either one changes.
_Avoid_: exception, waiver

### Machines and skills

**Portable global**:
A skill, hook, or setting that is safe to version and use on every machine.
_Avoid_: dotfile

**Portable settings**:
The `portable` part of `.agents/claude-settings.json`: plugin switches, environment variables,
marketplaces, permission rules and hooks (each inside its event and matcher) that `globals`
merges into every machine's `~/.claude/settings.json`, keeping entries changed on that machine.
_Avoid_: shared settings, settings link

**Machine default**:
A setting in the `defaults` part of `.agents/claude-settings.json` (model, effort, theme,
notifications): written once, when a machine doesn't have it, then left to that machine.

**Machine state**:
Credentials, sessions, caches, and local preferences that must stay on one machine.
_Avoid_: local config

**Skill catalog**:
The skills in `.agents/skills/` (global, linked into every machine by `globals`) and
`.agents/packs/` (pack skills, linked into repositories selecting the skill or its pack).
_Avoid_: skill library

**Global skill**:
A catalog skill no pack lists, so `globals` links it on every machine and both clients list its
name and description in every session. There are five: `repo-template`, `code-review`,
`diagnosing-bugs`, `tdd` and `github-workflow`.
_Avoid_: default skill, core skill

**Skill pack**:
A named group of catalog skills, defined in `.agents/skill-packs.json` and kept in
`.agents/packs/`. Selecting a pack supplies all its members in the repository
(`.claude/skills/` for Claude Code and `.agents/skills/` for Codex); members can also be
selected individually. Pack skills are not installed globally.
_Avoid_: skill bundle, plugin

**Exclusive packs**:
Two packs that exclude each other (`"excludes"` on either one in `.agents/skill-packs.json`):
no repository may have both, through the packs or an individual skill from either.
`playwright` and `stagehand` are exclusive, so a repository has one browser stack.
_Avoid_: conflicting packs

**72% plan**:
The one-page plan the `pragmatic-design` pack's `seventy-two-percent-plan` skill writes: the
one-way doors settled with boring choices, the two-way doors left to the build, data declared
disposable, a fixed appetite, a deliberately-skipped list and a hardening path. Enough for one
use case to be solid; neither day-0 enterprise architecture nor a throwaway.
_Avoid_: MVP, prototype (the `prototype` skill is throwaway code), full design

**Individual selection**:
A repository skill chosen with `--skill`, recorded in the manifest's `individual_skills`.
It supplies that skill and its supporting files, without sibling skills or pack MCP servers.
Effective repository skills are the union of individual selections and selected pack members.

**Packs-only repository**:
A repository adopted with `update --packs-only`: its manifest's profile is `packs-only`, and
repo-template manages only selected packs, individual skills and pack MCP servers, never baseline files.
_Avoid_: partial adoption

**Personal repository**:
A repository someone else manages, adopted with `update --personal` for one person's skill packs:
nothing anyone else sees changes. Its manifest, ignore entries and MCP servers stay on that
person's machine (`.git/`, Claude Code's local scope).
_Avoid_: private adoption, local adoption

**Release eligibility**:
Published, supported final releases are eligible immediately. A successful maintenance check
stays fresh for 24 hours independently of publication dates.

**MCP catalog**:
`.agents/mcp-servers.json`: each MCP server once, with what it runs, its pin, its denied tools
and why. A global server is installed by `globals`: on every Copilot machine that lists it,
and on a Claude Code or Codex machine only once activated there (`globals --allow-mcp NAME`).
A pack server comes with a pack.

**Repository server**:
An MCP server this repository holds in `servers/NAME`, a uv project pinned by its own lockfile,
and run as `repo-template-mcp NAME` from the standards checkout `~/.agents` links to.
_Avoid_: local server, custom server

**Tool pins**:
`.agents/machine-tools.json`: the CLIs the skills and plugins drive on each machine, each pinned
once (npm by version, a GitHub release by version and each platform's asset SHA-256).
`setup-machine.sh` installs from it; `globals --upstream` reports newer releases.
_Avoid_: machine tools list, tool versions file

**Re-pin**:
`globals --upgrade mcp:<name>`: moving an MCP server's pin to its newest final release with
its args, version and `publishedAt` together.

**Kept entry**:
An MCP entry repo-template would manage but leaves alone, because it was changed or removed by
hand: reported once, then recorded (in `globals-state.json`, or a repository's `mcp_kept`).

**Skill sources**:
`.agents/skill-sources.json`: each source repository's license, copyright and pinned license
texts, the upstream commit of each vendored skill, the local skills and what they derive from,
skills deliberately not vendored, and skills allowed to run commands when they load. With the
lock, it is the catalog's provenance.

**Catalog integrity**:
Every vendored skill hashes to its lock entry, with nothing untracked in it (an override may
change only its own frontmatter fields, to exactly what it writes), and every skill is recorded
and licensed. `globals --check` and the tests verify it offline; a skill that fails isn't
linked.

**Catalog upgrade**:
`globals --upgrade`: vendoring a skill from upstream, refreshed or added. Each one is staged,
verified against the upstream tree SHA, scanned by the committed `skill-scanner`, shown as a diff,
and swapped in only when you apply it. `globals --upstream` reports what an upgrade would bring.

**Skill override**:
A frontmatter edit to a vendored skill, kept in `.agents/skill-overrides.json` with the upstream
text of each field it replaces and the upstream SKILL.md's blob SHA, marked in the SKILL.md, and
re-applied by `globals` after the skill is vendored again.

**Derived skill**:
A locally maintained adaptation of an upstream skill, with its source, reviewed revision and
license recorded. `derivedFrom` identifies its primary source; `additionalSources` records
other attributed inputs with their own revisions, paths and licenses. Its body can differ from
upstream; changes to any recorded source require a reviewed merge.
_Avoid_: vendored skill, override

**Workflow guide**:
A project's choices about which skills to use, what their review scope includes and when
repository-specific configuration is needed. It belongs to the project after creation.
_Avoid_: universal router, installer

**Skill mirror**:
`.claude/skills/` in the standards repository: one relative link per global skill and per
development skill. Other pack skills aren't mirrored.

**Development skill**:
A pack skill the standards repository uses for its own work, such as vetting a skill or
auditing a pin. It stays a pack skill everywhere else.
_Avoid_: global skill, selected skill

**Receipt policy**:
`.ai/receipt-policy.json`: whether a repository records skill receipts, and where.

**Skill receipt**:
One recorded use of a skill in a repository, appended by the receipt hook.
_Avoid_: skill log entry, audit event

**Execution record**:
A task-specific progress file for substantial or interrupted implementation: plan identity,
completed outputs, decisions, verification evidence and unresolved work. It is reconciled with
current contents before resuming and does not itself authorize actions or prove completion.
_Avoid_: session transcript, task authority

**MCP credential reference**:
A variable name, not its secret value. The catalog permits `bearerTokenEnv` only for the global
GitHub read-only endpoint and only as `GITHUB_PERSONAL_ACCESS_TOKEN`. Each client resolves that
variable from its own process environment at connection time.

**Freshness evidence**:
Disposable local records of attempted and successful upstream checks, keyed by source and
configuration. A complete successful inspection is fresh for 24 hours; missing evidence is unknown.
Freshness is advisory between ad hoc runs and does not schedule background maintenance.

**Automatic admission**:
Accepting a compatible established-source candidate after integrity, license and security checks.
Executable changes, removals, permissions and local adaptations require review. CI tests the
resulting catalog before an App publishes it, and merges only its admitted, tested PR revision.

**Native provider**:
A client plugin optionally selected instead of overlapping managed skills or MCP definitions.
Only verified installed capabilities suppress defaults; a receipt is not a reproducibility claim
for floating executable dependencies.

**Machine capability grant**:
Explicit machine-local authorization to configure an optional write-capable MCP integration.
It stores integration names and evidence, never credentials or client approval/trust settings.
For an optional pack server (`playwright-unsafe`, `figma-write`), the grant lets `update` add
it to that machine's own client config in repositories with the pack, never to committed files.
