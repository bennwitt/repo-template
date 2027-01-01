# Choose skills for a project

Start with a role to explore a suggested combination, or select a pack or individual skill yourself. For every pack's members, source and license, open the [skill catalog](../SKILL_CATALOG.md).

## Minimal global defaults

Every skill a machine installs globally adds its name and description to the start of every
session, in every repository. So `globals` installs five: `repo-template`, `code-review`,
`diagnosing-bugs`, `tdd` and `github-workflow`. `repo-template` is the route to everything
else: every other catalog skill is a pack skill that a repository selects.

Skills that were global before are in these packs:

| Pack | Skills |
| --- | --- |
| `planning` | `grilling`, `/grill-me`, `/grill-with-docs`, `research`, `/to-spec`, `/to-tickets`, `/to-questionnaire`, `/triage`, `/wayfinder`, `/wait-what`, `/ask-matt`, `domain-modeling`, `setup-matt-pocock-skills` |
| `implementation` | `/implement`, `/implement-spec`, `prototype`, `property-based-testing` |
| `codebase-design` | `codebase-design`, `domain-modeling`, `/improve-codebase-architecture`, `legacy-modernizer`, `spec-miner` |
| `python` | `uv`, `ruff` |
| `docker` | `docker-build-strategies`, `docker-compose-patterns`, `compose-gpu-serving`, `docker-destructive-guardrails` |
| `github` | `github-issues`, `pr`, `github-actions-hardening`, `git-guardrails-claude-code` |
| `productivity` | `/handoff`, `/claude-handoff`, `/retro`, `/teach`, `/loop-me`, `wizard` |
| `writing` | `writing-for-agents`, `code-documenter`, `/writing-shape`, `/writing-beats`, `/writing-fragments` |
| `skill-authoring` | `skill-scanner`, `find-skills`, `writing-for-agents` |
| `fastapi` (existing) | now also `fastapi` |
| `security` (existing) | now also `supply-chain-risk-auditor` |

Select what a repository uses, a whole pack or one skill:

```bash
repo-template check . --pack python --skill research
repo-template update . --pack python --skill research --no-input
repo-template check .
```

To move a machine to the minimal defaults, pull the standards repository, preview with
`repo-template globals --check`, apply with `repo-template globals`, and start a new agent
session. It removes the 46 former global links and keeps the skills in the catalog. Selections
a repository already recorded stay as they are.

The portable Claude Code settings follow the same rule. Three plugins are on by default:
`pyright-lsp` and `typescript-lsp`, which list nothing, and `remember`. The others stay
installed and off; turn one on with `/plugin` on a machine that uses it, and `globals` keeps
that choice. The [evaluation](evaluations/minimal-global-defaults.md) has the measurements
behind both changes.

## Browse and select packs or individual skills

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

## Professional role recipes

Browse the professional roles with `repo-template globals --list roles`. Combine them in one
read-only preview with `repo-template globals --list roles --role ai-solutions-architect --role researcher`.
The combined line beginning `skill:source-driven-development <-` shows that both roles
supply that skill. Add `--repo .` from your project root to include its explicit selections.
Saving a project choice uses the existing `--pack` or `--skill` flags. See the
[worked walkthrough](../HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#apply-a-professional-role-recipe).

The opt-in `enterprise-architecture` pack groups `architecture-designer` and
`source-driven-development` for workload decisions and SDK compatibility checks.
The [professional role guide](professional-roles.md) includes an Azure review worksheet,
exercises for process discovery, stakeholder updates and pilot release decisions, private and
shared adoption examples, and eight recipes for the two machine profiles.

## The skill catalog

The five global skills live in `.agents/skills/<name>/SKILL.md`, pack skills in
`.agents/packs/<name>/SKILL.md` (see the [catalog](../SKILL_CATALOG.md)). `.claude/skills/` in
this repository is a mirror of symlinks to the global ones, so they appear when you open this
repository in Claude Code. The standards repository can't select packs for itself, so the
mirror also holds committed links to the fifteen pack skills it develops with, such as
`skill-scanner` and `supply-chain-risk-auditor`; [contributing](contributing.md#developing-this-repository)
says how to change them. Read any other pack skill from `.agents/packs/<name>/SKILL.md`.

A skill with `disable-model-invocation: true` runs only when you type `/name`, so it costs no
context until you use it. The others are listed in every session so the agent can pick them up
on its own. Claude Code's `/skill-doctor` shows each skill's per-turn context cost and how often
it is used; run it occasionally and prune what you never use.

## Skill packs: domain skills only where they apply

A skill's description is listed in every session, so a LangChain skill costs context in a repository
that has nothing to do with LangChain, and its broad triggers can fire there. Skills that only make
sense in some repositories are grouped into packs in `.agents/skill-packs.json`, and live in
`.agents/packs/` rather than `.agents/skills/`. `globals` doesn't link them into `~/.claude/skills`,
and Codex, which reads `~/.agents/skills` on its own, never sees them there; a repository opts in
instead:

```bash
repo-template new my-agent --pack langchain        # start with a pack
repo-template update /path/to/repo --pack fastapi  # add one later (also applies the baseline)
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
`algorithms` holds Big-O analysis and data-structure choice.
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
`pi` is for building on pi, the minimal agent harness (`earendil-works/pi`): `pi-cli` to
install, configure and script the `pi` command, `pi-sdk` to build a harness on its SDK, RPC
mode or agent core, `pi-extensions` for tools, permission gates and packages, and `pi-mcp` for
MCP servers in pi. The four are written here from pi's documentation and name the release they
were checked against.
`assistant-ui` is for chat interfaces built with assistant-ui in React. Its eleven skills come
from `assistant-ui/skills` as published: `assistant-ui` (how the parts fit), `setup`,
`elements`, `primitives`, `markdown`, `runtime`, `thread-list`, `tools`, `generative-ui`,
`streaming` and `update`. The names are upstream's and generic, so in a repository with the
pack `/setup` and `/update` mean assistant-ui's. They are written for its 0.16 line; its
skills for other frameworks, Assistant Cloud and memory are not vendored. The pack's
`assistant-ui-docs` server searches and reads assistant-ui's docs and templates.
`openui` is for generative UI with OpenUI: one skill, `openui`, from `thesysdev/skills`, for
OpenUI Lang, component libraries, the `@openuidev` packages and CLI, Gateway and dashboards.
That repository states no license, and the catalog records it so. OpenUI publishes no MCP
server.

## Use the catalog from pi

Pi reads the Agent Skills folders itself: `~/.agents/skills/` (the global skills) and a
repository's `.agents/skills/` (its selected pack skills), so both appear in pi with no step
beyond `globals` and `update`. Pi loads a repository's skills only once the project is
trusted, and a scripted run (print, JSON or RPC mode) needs `pi --approve` or a saved trust
decision. MCP servers are separate: `update` writes a pack's servers for Claude Code and Codex,
and pi reads neither file. Add the ones you want to pi with `pi mcp add`, or copy the entry
from `.mcp.json` into `.pi/mcp.json` (the `pi-mcp` skill has the conversion and how to hide
the tools the other clients deny).

## Try the taxonomy checker

From the root of this standards checkout, run the bundled example with the locked RDFLib dependency:

```bash
uv run --locked python .agents/packs/taxonomy-design/scripts/skos_check.py .agents/packs/taxonomy-design/references/document-types.ttl
```

Expect `3 concepts, 0 errors, 0 warnings`. Replace the final path with your own taxonomy
in Turtle format (`.ttl`) and add `--json` for a machine-readable report.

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
assuming a Claude plugin root. See the [UX evaluation](evaluations/ux.md) for pinned
sources, admission findings, runtime details and verification limits. Restart the agent session
if the newly selected skills do not appear.

## Skill receipts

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

[Back to the documentation overview](../README.md)
