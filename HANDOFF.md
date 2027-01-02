# Handoff

## Catalog upgrade from upstream: what applied and what is held (2027-01-01)

**Objective.** Bring the catalog current with upstream, as the owner asked. `globals
--upstream` listed 42 vendored skills changed upstream and three MCP servers with newer
releases.

**Git state.** Branch `chore/catalog-upstream` from `main` at `a47b23c`; see its pull request.

**Applied.**

- Skills refreshed by `globals --upgrade ... --catalog-only --no-input` (clean scans, nothing
  to review): `wayfinder`, and `playwright-trace` re-pinned to v1.66.1.
- MCP servers re-pinned: `playwright` and `playwright-unsafe` to `@playwright/mcp` 0.0.88,
  `shadcn` to 4.24.2. `tests/test_mcp.py` expects the new Playwright pin.
- The local `shadcn` skill names 4.24.2 throughout and records upstream commit `9e3d25c`
  (the `shadcn@4.24.2` tag). Upstream's `skills/shadcn` is identical at that tag and at the
  commit the skill was derived from, and its `LICENSE.md` blob is unchanged.

**Held for the owner, in a terminal.** The same run left 38 skills as they are, because each
needs a person to look at it: new or untrusted URLs, files the scanner does not read, an
upstream description that an override replaces, or scan findings (`prompt-engineer`: 3
critical; `azure-diagnostics`: 5 medium). From a clean checkout of `main`:

```bash
uv run repo-template globals --standards-root . --catalog-only --upgrade
```

It shows each changed skill and asks apply, skip or quit. Two are pinned to a release and
need naming: `fastapi/fastapi@fastapi/.agents/skills/fastapi#0.170.9` and
`microsoft/playwright-cli@skills/playwright-cli#v0.1.27`.

**Refused.** `managed-deep-agents`: the upgrade reported "SKILL.md must start with a ---
frontmatter block" for upstream's copy. `eval-engineering`, from the same source
(`langchain-ai/langchain-skills`), was named in the run and appears in neither the refreshed
nor the held list; why was not looked into.

**Checks (2027-01-01).** `uv run pytest` 1353 passed; ruff and format clean;
`repo-template check . --no-hooks` "Standards are current."; `globals --check` with a
temporary HOME reports no catalog error. The re-pinned servers were not started.

## Current pins across the repository (2027-01-01)

**Objective.** The owner asked that nothing stay locked to an old package version and that
Dependabot's pull requests stop failing for version reasons.

**Git state.** Branch `chore/current-pins` from `main` at `83036c1`; see its pull request.

**Changes.**

- The baseline's `.github/dependabot.yml` (and this repository's copy) sets
  `versioning-strategy: increase-if-necessary` for uv. Dependabot then updates the lock and
  leaves a requirement such as `ruff>=0.13` alone, so the pull request no longer trips
  `tests/test_baseline_sync.py`. A `uv_build` minor still changes `pyproject.toml`, because
  the capped range excludes it: that one needs `templates.py` changed with it, by design.
- Stale pins brought current: `uv_build>=0.14.0,<0.15.0` in the two MCP fixtures that build a
  package and in `servers/stagehand-mcp` (they were on 0.12 and 0.9 to 0.11); the Azure
  Pipelines baseline installs uv 0.14.0; FastMCP 4.2.12 in `.agents/mcp-development.json`,
  the fixtures and the bundled server; FastAPI 0.170.9, pytest 9.2.0, pytest-asyncio 1.5.0,
  httpx 0.29.0, tsx 4.23.18, zod 4.6.7. Locks regenerated.
- `maintenance.dependencies` includes `servers/stagehand-mcp`, so `globals --upstream`
  reports its drift; a test names the environments it must cover.
- The changelog line from the earlier dependency update said `update` offers the new
  `uv_build` range to existing repositories. It does not: `update` adds a `[build-system]`
  only where there is none. Corrected.

**Checks (2027-01-01).** `uv run pytest` passed; ruff, format and mypy clean;
`repo-template check . --no-hooks` "Standards are current." Fixtures on the new locks:
`examples/mcp/python` 12 passed, `langchain` 16 passed, `legacy-langchain` 1 passed,
`typescript` build and 7 tests passed (Node 24), `servers/stagehand-mcp` 13 passed and 1
skipped (its live test needs a local inference server).

**Not verified.** An Azure Pipelines run with uv 0.14.0. Dependabot's behavior with the new
setting, which shows at its next weekly run.

**Still behind upstream.** `globals --upstream` on 2027-01-01 listed 42 vendored skills
changed upstream and newer `@playwright/mcp` (0.0.88) and `shadcn` (4.24.2) releases. Those
are a catalog upgrade (`globals --upgrade`), not part of this change. `legacy-langchain` stays
on `mcp` 1.30.0, the last 1.x release, on purpose.

## Development dependencies and the build backend (2027-01-01)

**Objective.** The owner asked for every outstanding pull request to be merged. Three
Dependabot pull requests (#114 `uv_build`, #115 ruff, #116 mypy) could not pass:
`tests/test_baseline_sync.py` requires the generated baseline to carry this repository's
pins, and Dependabot changes `pyproject.toml` alone. This change replaces them.

**Git state.** Branch `chore/dev-dependencies` from `main` at `e4e65e0`; see its pull request.

**Changes.** `uv_build>=0.14.0,<0.15.0` in `pyproject.toml` and in the baseline
(`templates.py`). `uv.lock` moves ruff to 0.17.8 and mypy to 2.5.0; their floors
(`ruff>=0.13`, `mypy>=1.18`) stay as the baseline has them, where Dependabot had raised them.

**Checks (2027-01-01).** `uv run pytest` 1352 passed; ruff 0.17.8 check and format clean;
mypy 2.5.0 clean on `src`; `repo-template check . --no-hooks` "Standards are current."
`uv build` of this package, and of a project generated in a temporary folder, produced a
wheel and an sdist with the new range; the generated project's test passed.

**Not changed.** The Azure Pipelines baseline still installs `uv==0.13.13`; it fetches the
0.14 build backend like any other. `#112` (`actions/create-github-app-token` 2.2.2 to 3.5.0,
a major version in the catalog maintenance workflow) is left open for the owner: CI does not
run that workflow.

## README rewrite (2027-01-01)

**Objective.** The owner asked for the README to be brought fully up to date: it was last
written on 2026-12-12, before the minimal defaults, machine setup script, commit-message
hooks, optional MCP servers and the newer packs.

**Git state.** Branch `docs/readme-refresh` from `main` at `9126781`, in the linked worktree
`.claude/worktrees/ui-packs`; see its pull request for the commit. It changes `README.md`,
`CHANGELOG.md` and this file.

**Changes.** `README.md` is rewritten: badges, a three-command opening, a "What you get"
table, a quick start in three steps, the design-review example with the existing terminal
image, every pack grouped by area, how each assistant gets its skills, and the two guide
tables. The anchors older links point at are kept. It gives no exact catalog counts ("about
50 packs and more than 200 skills"), so a pack added later doesn't make it wrong, but the
pack table names every pack and needs a new pack added to it.

**Checks (2027-01-01).** `uv run pytest` 1352 passed (`tests/test_docs.py` checks the README's
links, anchors and flags); ruff and format clean; `repo-template check . --no-hooks`
"Standards are current." With a temporary HOME: `new document-search` and its first test,
`check .`, `update . --pack react --skill postgres-pro`, `globals --list --repo .`, the role
preview, and the `--personal` and `--packs-only` checks all ran as the README says. The pack
table was compared with `skill-packs.json`: all 49 packs, no other names.

**Not verified.** How the page and its badges render on GitHub was not looked at.

## OpenUI and assistant-ui packs, and sources without a license (2027-01-01)

**Objective.** Add OpenUI and assistant-ui to the catalog from their upstream skill
repositories (`thesysdev/skills`, `assistant-ui/skills`), with assistant-ui's hosted docs MCP
server. `thesysdev/skills` states no license, and the owner directed that the catalog stop
refusing such a source.

**Git state.** Branch `feat/openui-assistant-ui-packs` from `main` at `fe22540`, in the linked
worktree `.claude/worktrees/ui-packs`; see its pull request for the commits.

**Changes.**

- A source record may say `"license": "NONE"` with a `noLicense` reason and no
  `licenseFiles` (`catalog.py`). The catalog and notices show "none stated upstream" with the
  reason. `globals --upstream` reports a license file that appears in such a source, and a
  refresh stops until it is recorded (`upstream.py`). Tests in `tests/test_provenance.py` and
  `tests/test_upstream.py`; `docs/contributing.md`, `AGENTS.md` and the changelog describe it.
- Pack `assistant-ui`: eleven skills vendored from `assistant-ui/skills` at `5ffdbcb`
  (`assistant-ui`, `setup`, `elements`, `primitives`, `markdown`, `runtime`, `thread-list`,
  `tools`, `generative-ui`, `streaming`, `update`). Its license is MIT, stated in its README,
  which is the pinned license text. Its other ten skills (other frameworks, Assistant Cloud,
  memory, copilots, observability, the MCP settings screen) are not vendored.
- Pack server `assistant-ui-docs` at `https://www.assistant-ui.com/mcp`, with
  `preview_template` denied (`mcp__*__preview_template` in the portable settings): it sends a
  configuration to assistant-ui's sandbox and is the one tool the server doesn't mark
  read-only.
- Pack `openui`: the `openui` skill vendored from `thesysdev/skills` at `5e5ff43`, recorded
  with license `NONE` on the owner's decision. OpenUI publishes no MCP server.
- `docs/skill-packs.md`, `docs/mcp-servers.md` and the `repo-template` skill describe the
  packs; the catalog and notices are regenerated.

**Checks (2027-01-01).** See the pull request for the test, lint and type-check results. The
owner ran `globals --upgrade ... --catalog-only` in a terminal and applied all twelve skills;
each had been staged, verified against its upstream tree and scanned with no finding, and
was held only for its new URLs. `tools/list` on the docs server returned the seven tools the
record describes.

**Not verified.** No session used the skills or called the docs server's tools. The
assistant-ui skills are written for its 0.16 line; a project on 0.15 should check a detail
against the docs for its version.

**Next steps.**

- The skill names are upstream's and generic (`setup`, `tools`, `update`, `runtime`): a
  later catalog skill must not reuse them.
- If `thesysdev/skills` adds a license, `globals --upstream` reports it: record the real
  license then and drop `noLicense`.

## Catalog audit: figma, gradio and librechat removed (2027-01-01)

**Objective.** Remove what the owner ticked in the catalog audit of 2027-01-01: the `figma`,
`gradio` and `librechat` packs, with the seven skills and three MCP servers only they listed.

**Git state.** Branch `chore/remove-figma-gradio-librechat` from `main` at `c66b3f2`, in the
linked worktree `.claude/worktrees/catalog-removal`; see its pull request for the commit. The
main working tree still holds the uncommitted `feat/standards-checkout-selection` work,
untouched.

**Changes.**

- Deleted `.agents/packs/` folders `figma-implement-design`, `figma-workspace`, `gradio`,
  `hf-gradio`, `librechat`, `librechat-agents` and `librechat-docs`, with their lock entries,
  `local` and `skills` records, and the three packs in `.agents/skill-packs.json`.
- Deleted the sources `gradio-app/gradio` and `LibreChat-AI/docs` and their licence copies:
  no skill from either remains. `TerminalSkills/skills` stays (`graphrag`, `lightrag`).
- Deleted the servers `figma`, `figma-write` and `gradio-docs` from
  `.agents/mcp-servers.json`, and 49 Figma and Weave permission rules from the portable
  settings (19 denied, 30 ask-first).
- `frontend-design` stays: `react`, `ux` and `openwebui` list it.
- Guides, the `repo-template` skill, the glossary, the generated workflow table
  (`templates.py` and this repository's `docs/agents/workflow.md`) and two skills written
  here (`sam3`, `llama-app`) no longer name the removed packs or skills. Historical changelog
  entries and `docs/plans` are left as written.
- The test of the shipped Figma servers is deleted with them.

**Checks (2027-01-01, this branch).** See the pull request for the test, lint and type-check
results. In a temporary home, a repository created with `--pack librechat --pack figma
--pack fastapi` from the old catalog reported one error per removed pack from `check` and
`update` against this branch, with its links left in place; `update . --remove-pack
librechat --remove-pack figma` removed the ten skill links, `.mcp.json` `mcpServers.figma`
and the Codex entry, and `check` then printed "Standards are current."

**Not verified.** No machine with a signed-in Figma server or a hand-installed Figma plugin
was used, so the effect of dropping the permission rules was not observed in a client.

**Next steps.**

- Two repositories on the development machine select `librechat`: after the installed
  checkout is pulled, run `repo-template update . --remove-pack librechat` in each. Their
  `check` reports an error until then.
- A repository that had the `figma` server is no longer on that machine; a copy elsewhere
  needs `--remove-pack figma`.
- No code is stranded: `playwright-unsafe` still uses the `allow` list that `figma-write`
  shared, and another shipped server still uses the Codex tool allowlist.

## Pi pack (2027-01-01)

**Objective.** Add skills, and any MCP server, for pi (`earendil-works/pi`, formerly
`badlogic/pi-mono`), which is being adopted for building agent harnesses.

**Git state.** Branch `feat/pi-pack` from `main` at `c609632`, made in the linked worktree
`.claude/worktrees/pi-pack` of the development checkout; see its pull request for the commit.
The main working tree still holds the uncommitted `feat/standards-checkout-selection` work,
untouched. That branch also edits `CHANGELOG.md`, `HANDOFF.md`, `docs/skill-packs.md` and the
`repo-template` skill, in different places.

**Changes.**

- `.agents/packs/pi-cli`, `pi-sdk`, `pi-extensions`, `pi-mcp`: four local skills written from
  pi's documentation at `v1.12.0` (`145f6b3`, 2026-12-25). Each tells the agent to read the
  installed version's docs, which ship in the npm package, before relying on an API detail.
- `.agents/skill-packs.json`: the `pi` pack. `.agents/skill-sources.json`: the four `local`
  records, each `derivedFrom` `earendil-works/pi` with the doc pages it was written from, so
  `globals --upstream` names the pages that changed. `.agents/licenses/earendil-works_pi__LICENSE.txt`.
- `.agents/machine-tools.json` pins `pi` (`@earendil-works/pi-coding-agent` 1.12.0) and
  `setup-machine.sh` offers it after the `browse` CLI (asks first, default no);
  `tests/test_setup_machine.py` covers the install and the unanswered default.
- `SKILL_CATALOG.md` and `THIRD_PARTY_NOTICES.md`, regenerated by `globals` under a temporary
  HOME. `CHANGELOG.md`, `docs/skill-packs.md` (the pack, and "Use the catalog from pi") and the
  `repo-template` skill describe it.

**What was found upstream.**

- Pi ships no skills about itself and no MCP server. Since 0.99 it has a built-in MCP
  client, configured in `~/.pi/agent/mcp.json` and `.pi/mcp.json`. `pi.dev` has no docs MCP
  endpoint and no `llms.txt`; its pages are served as Markdown at `pi.dev/docs/latest/<page>.md`.
- Pi reads `~/.agents/skills/` and a repository's `.agents/skills/`, so the catalog already
  reaches pi. It does not read `.mcp.json` or `.codex/config.toml`.
- Not added: `TerminalSkills/skills@earendil-pi` (the scanner reports 2 high findings, a
  `` !`…` `` sequence in its prose that Claude Code would run on load; `--no-input` holds it
  for a terminal review), `K-Dense-AI/scientific-agent-skills@pi-agent` (checked against pi
  0.99.2, and it tells the agent to add a citation to the user's work), and
  `badlogic/pi-skills` (search, browser, Google and transcription tools for pi users, last
  changed 2026-06; nothing about building on pi).

**Checks (2027-01-01, in the worktree).** `uv run pytest`: 1343 passed; `uv run ruff check .`,
`uv run ruff format --check .` and `uv run mypy src` pass; `uv run repo-template check .
--no-hooks` prints "Standards are current."; `skill-scanner` reports no findings for the four
skills; `globals --upstream --source earendil-works/pi --force` reports them current. With a
temporary HOME, `globals` linked the catalog and `new demo --pack pi` linked the four skills
into `.claude/skills/` and `.agents/skills/`, and `check` on it printed "Standards are
current.".

**Not verified.** Pi itself was not installed or run: the skills rest on its documentation,
examples and package metadata at the tag, and the claim that pi loads `.agents/skills/` is its
documentation's.

**Next steps.** Possible follow-ups, each its own change: write pack MCP servers to `.pi/mcp.json` from `update` (pi as a third client);
select `pi` in the repositories
that build on it (`repo-template update . --pack pi`) once this is on `main` and the installed
checkout is pulled.

## Development skills for this repository (2026-12-29)

**Objective.** Give sessions in the standards repository the pack skills that match its own
work; until now they had only the five global ones.

**Git state.** Merged: pull request #119, squashed into `main` as `d9eef21`. The branch
`chore/repository-development-skills` is deleted here and on GitHub, and the installed checkout
`~/aiDevStandards` is fast-forwarded to `d9eef21`. The empty, untracked
`docs/plans/shared-agent-work-ledger.md` from 2026-12-17 is deleted.

**Changes.**

- `.claude/skills/`: fifteen relative links to `../../.agents/packs/NAME`, chosen from what the
  history shows this repository does: `skill-scanner`, `skill-evaluation`, `writing-for-agents`
  (the catalog); `supply-chain-risk-auditor`, `github-actions-hardening`,
  `source-driven-development` (pins, generated workflows, client config formats); `uv`, `ruff`,
  `cli-developer`, `property-based-testing` (the CLI and its tests); `mcp-developer`,
  `mcp-servers`, `fastmcp-server` (`examples/mcp`, `servers/stagehand-mcp`); `domain-modeling`
  (`GLOSSARY.md`, `docs/adr`); `deprecation-and-migration` (retiring a default).
- The links are made by hand: `update --skill` refuses in a standards checkout, because
  `.claude/skills/` is committed and `.agents/skills/` is the catalog. `.repo-template.json`
  records no selection, so `globals --list --repo .` marks none of them.
- `tests/test_catalog.py` names the set (`DEVELOPMENT_SKILLS`) and checks the links;
  `tests/test_standards.py` checks that `globals` keeps such a link and doesn't make it global.
- `AGENTS.md`, `docs/contributing.md`, `docs/skill-packs.md`, `docs/machine-settings.md`,
  `GLOSSARY.md` (Development skill) and `CHANGELOG.md` say so.

**Checks (2026-12-29).** Before the commit: `uv run pytest` (1339 passed),
`uv run ruff check .`, `uv run ruff format --check .` and `uv run mypy src` pass;
`uv run repo-template check . --no-hooks` prints "Standards are current.", and
`globals --check` with a temporary HOME plans no change to the new links. On the pull
request's head `a8b3c11`: CI's `quality` and `tests` pass. After the pull,
`repo-template globals --check` on this machine prints "Standards are current.".

**Not done.** Codex sessions here still get the global skills alone. Left out on purpose:
`find-skills` (its `npx skills add` bypasses admission), `stagehand` (one server, rarely
changed), `pr` and `github-issues` (the hooks write descriptions; no issues are used).

**Next steps.** None required. If selecting through the manifest matters, the CLI needs a
way to link a standards checkout's own selection relatively.

## Immediate release eligibility and local MCP runtimes (2026-12-28)

Supported final releases are eligible when published. Keep publication metadata, integrity
checks, optional write grants, pack selection and maintenance freshness. The scanner date
reproduces trusted code from HEAD. It does not filter candidates. Re-render existing managed
entries on the next normal sync. Review user-owned conflicts instead of overwriting them.

Stagehand 4.5 uses the local model callback and existing browser tools. See the
[fixture runbook](examples/mcp/README.md) for verification with Chrome, llama.cpp and vLLM.
Modern Python projects use FastMCP 4.2.11 and MCP 2.4.1. Keep the adapters fixture on MCP
1.30.0 until its upstream declares v2 support. Preserve the two protocol modes and the
approval/resume and checkpoint tests. The runtime codemod is 2.6.0. Imported migration
guidance still illustrates 2.4.0 and belongs to a separate skill review.

Rollback each runtime with its matching manifest entries, project and lock. For the graph,
stop writers and restore a pre-upgrade SQLite backup if compatibility is uncertain. Retain
the latest database separately. Never replay a write to test rollback. Revert policy and
rendering together only for a policy regression. No dependency repair or deployment is included.

## Upstream refresh: pins, tools, skills and development dependencies (2026-12-17)

**Objective.** Bring the catalog and this repository up to date with upstream after a review
found 90 changed and 92 review-needed items, and fix what had gone stale inside the repository.

**Git state.** Four branches stacked from `main` at `3a501ac`, each with a pull request against
`main`; merge them in this order, and each later one then shows only its own commits.

1. `docs/changelog-releases-and-skill-hooks`
2. `chore/repin-mcp-servers-and-tools`
3. `chore/upgrade-vendored-skills`
4. `chore/dev-dependencies-and-actions` (replaces Dependabot's #93, #94, #95 and #96)

**Changes.**

- `CHANGELOG.md`: headings for 0.6.0, 0.6.1, 0.7.0, 0.8.0 and 0.9.0, each entry placed by the
  changelog at that version's bump commit. The `repo-template` skill names the four Git hooks
  and `scripts/pr`.
- MCP servers re-pinned with `globals --upgrade mcp:NAME --catalog-only --no-input`:
  `azure` and `azure-write` 3.0.3, `mongodb` 3.6.0, `shadcn` 4.24.1. Machine tools: `azd`
  1.40.2 (four archives downloaded and hashed; they match GitHub's digests), `codex` 0.178.0,
  `browse` 0.12.0.
- Vendored skills upgraded with a clean scan: `playwright-trace` v1.66.0, `hf-mem`, `grilling`,
  `handoff`, `prototype`, `retro`, `to-tickets`, `wayfinder`; ten jeffallan skills follow their
  move to `plugin/skills/` (same files).
- Licenses: Astral's two texts add "2025-2026" and a second holder, OpenAI; Vercel's README
  changed only a skill description; `hf-mem` records its own MIT.
- Locally adapted skills: 21 reviewed against their upstream diff and their commits recorded.
  Ported: `shadcn` (three-way merge to 4.24.1), `code-review`, `tdd`, `implement`,
  `implement-spec`, `constraint-driven-development`, `knowledge-graph-extraction` (model ids),
  `mcp-developer`, `monitoring-expert`, `mcp-typescript-sdk-upgrade-to-v2`,
  `setup-matt-pocock-skills` (tracker templates). Ten needed no change. The packaged Copilot
  copies of `code-review` and `tdd` match.
- Development tools: mypy 2.4.1, pytest 9.2.0, ruff 0.17.7, hypothesis 6.176.1, shellcheck-py
  0.12.0.1. Baseline and this repository: `setup-uv` v10.4.2, `uv_build>=0.13.13,<0.14.0`;
  this repository's fixture workflow: `setup-node` v7.2.0. The newer shellcheck found a
  pipefail race in `setup-machine.sh --check`, now fixed.
- Local only: seven merged branches deleted and one missing worktree pruned.

**Checks (current, 2026-12-17, on the last branch).** `uv run pytest`, `ruff check`,
`ruff format --check` and `mypy src` pass. `repo-template check .` reports only
`git config core.hooksPath .githooks`, left unset as before (`update` ran with `--no-hooks`).
`globals --upstream` now reports 70 changed and 56 for review, down from 90 and 92.

**Not checked.** The re-pinned MCP servers were not started: an automated check on this
machine stopped the run that would have downloaded and executed them. Registry metadata (same
maintainers, `bin` and file counts, no install scripts) and release notes were read instead.

**Blockers and next steps.**

- 73 vendored skills are held by `globals --upgrade` for a person at a terminal: new or
  untrusted URLs, files the scanner doesn't read, scan findings, or an upstream description
  that an override replaces. Run `repo-template globals --upgrade --catalog-only
  --standards-root .` in a terminal and decide each. `@playwright/cli` 0.1.26 in
  `machine-tools.json` moves with the `playwright-cli` skill. Nine jeffallan skills now carry a
  link to `synergetic.solutions` near the top of `SKILL.md`: look at it before accepting.
- LangChain restructured: 18 vendored skills moved to `skills/.legacy/`, `eval-engineering` and
  `managed-deep-agents` became redirects to `langchain-eval-engineering` and
  `langchain-managed-deep-agents`, and the five `langsmith-*` sources became redirects too.
  Six new `langchain-*` skills replace them. Decide whether the `langchain` and `agent-evals`
  packs follow; the five local `langsmith-*` adaptations were left at their recorded commit so
  `--upstream` keeps reporting them.
- `huggingface-local-models` is gone upstream: keep or remove.
- No version bump. `Unreleased` holds everything since 0.9.0; cut the release after the
  terminal review.

## Commit-message hooks and `scripts/pr` (2026-12-16)

**Objective.** Have the GitHub baseline write commit messages and pull request descriptions
from the change, and stop commit subjects that say nothing.

**Git state.** Branch `feat/commit-message-hooks`, from `main` at `dce61c5`, in the main
checkout, with its own pull request.

**Changes.**

- `src/repo_template/templates.py`: three managed, executable files after the pre-push hook,
  for GitHub hosting only. `.githooks/prepare-commit-msg` has `claude -p` (no tools) draft the
  message from the staged diff when an editor is about to open on an empty one; it always
  exits 0. `.githooks/commit-msg` stops a subject that is a single word or only words such as
  "update" and "wip". `scripts/pr` pushes, runs `gh pr create --fill` unless a pull request
  is open, and runs the pre-push hook's fill in the foreground.
- `tests/test_commit_message.py` (new) and four `scripts/pr` tests in
  `tests/test_pr_description.py`. `tests/test_scaffold.py`: one test committed with the
  subject "y", which the new hook stops; it now says "Add a file".
- This repository's own copies, from `repo-template update .`, and its manifest.
- `CHANGELOG.md` (Unreleased), `docs/project-baseline.md`,
  `HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md` and `AGENTS.md` (boundaries, test rule, invariant).

**Checks (current, 2026-12-16).** `uv run pytest` passes; `ruff check`, `ruff format --check`
and `mypy src` clean; shellcheck clean on the three scripts. `repo-template check .` reports
the same single pending item as before (`git config core.hooksPath .githooks`): `update` set
it here and it was unset again, so this checkout's hooks stay inactive as they were. The
drafting hook ran once with the real `claude` in a temporary repository (a draft in about 6
seconds). `scripts/pr` ran only against stand-ins.

**Not done.** The `repo-template` skill still lists only the pre-commit and pre-push hooks as
examples of managed files; changing it means running `globals`, which changes this machine.
Azure DevOps repositories get none of the three. No version bump.

**Next steps.** After the merge, pull
`~/aiDevStandards` and run `repo-template update .` in each adopted repository. The parent
workspace already has the files, written from this branch.

## Playwright MCP re-pinned to 0.0.87 (2026-12-12)

**Objective.** Give repositories with the `playwright` pack the newest `@playwright/mcp`.

**Git state.** Branch `chore/repin-playwright-mcp`, from `main` at `7069c63`, with its own
pull request. Made in a separate worktree; the main checkout was not touched.

**Changes.** `repo-template globals --upgrade mcp:playwright mcp:playwright-unsafe
--catalog-only --no-input` moved both servers from `0.0.83` to `0.0.87` (published
2026-12-10T23:05:19Z) in `.agents/mcp-servers.json`, and
regenerated the catalog table and the Unreleased changelog line. A repository's rendered
`npm_config_before` becomes `2026-12-11T00:00:00Z`. `tests/test_mcp.py` names the new version.

**Review of the release.** npm metadata for `0.0.83` and `0.0.87`: same five maintainers, same
`bin`, seven files, no install scripts; dependencies move from `playwright` and
`playwright-core` `1.64.0-alpha-1790635538000` to `1.66.0-alpha-2026-12-10`. Started with the
catalog's arguments and the new cutoff, `0.0.87` answered `initialize` over stdio and listed 72
tools; `--isolated`, `--headless`, `--no-webmcp`, `--caps` and `--output-dir` are still
accepted. The package source was not read line by line.

**Checks (current, 2026-12-12).** `uv run pytest` passes; `ruff check`, `ruff format --check`
and `mypy src` clean; `globals --check` against a temporary home reports no catalog errors.
`repo-template check .` reports the same single pending item as below
(`git config core.hooksPath .githooks`).

**Next steps.** Run `repo-template update .` in each repository with the `playwright` pack to
pick up the pin. One whose `.mcp.json` entry was changed by hand keeps that entry and is
reported once; delete its name under `mcp_kept` in `.repo-template.json` to have it managed
again. `@playwright/cli` stays at `0.1.22`; it is a separate pin.

## Minimal global defaults (2026-12-12)

**Objective.** Cut what every session loads by default: global skills and default-on plugins.

**Git state.** Merged to `main` as pull request 103 (`9342c14`). The follow-up below is on
branch `feat/no-default-mcp-servers`, from that merge, with its own pull request. The untracked
`docs/plans/ai-solutions-architect-handoff.md` predates this work and is left alone.

**Changes.**

- Global skills: 51 to 5 (`repo-template`, `code-review`, `diagnosing-bugs`, `tdd`,
  `github-workflow`). The other 46 moved to `.agents/packs/` unchanged: nine new packs
  (`planning`, `implementation`, `codebase-design`, `python`, `docker`, `github`,
  `productivity`, `writing`, `skill-authoring`), plus `fastapi` and `security`.
- Portable plugins: `pyright-lsp`, `typescript-lsp` and `remember` on; seven others off.
- `HeadScanner` finds `skill-scanner` under `.agents/packs` or `.agents/skills`.
- Two tests in `tests/test_catalog.py` fix both default sets.
- Workflow guide template, guides, glossary, changelog and the `repo-template` and
  `github-workflow` skills name the packs. Measurements:
  `docs/evaluations/minimal-global-defaults.md`.

**Follow-up: no MCP server by default.** `github`, `huggingface` and `microsoft-learn` are
`"optIn": true`, so a Claude/Codex machine installs none until `globals --allow-mcp NAME`
(`--revoke-mcp` removes; the `-write-` flag names still work). Copilot machines keep Azure
DevOps and Microsoft Learn: `sync_copilot_mcp` no longer skips an opt-in server. The catalog
table labels these servers "optional, per machine". `setup-machine.sh` messages, the guides
and both global skills are updated.

**Checks (current, 2026-12-12).** 1,295 tests pass with the follow-up (1,293 before it); `ruff check`, `ruff format --check` and
`mypy src` clean; `globals --check` against a temporary home reports no catalog errors.
`repo-template check .` here reports one pending item, `git config core.hooksPath .githooks`:
this checkout's local Git config, unset before this work and not changed by it.

**Machine state (tawagoto).** `~/aiDevStandards` is a fresh clone on the feature branch, with
the command installed from it and `globals` applied: "Standards are current.". Measured
session start: 33,638 tokens with the old defaults reproduced, about 27,300 with the new.

**Next steps.**

1. Done: pull request 103 merged, and `~/aiDevStandards` is on `main` at the merge.
2. Start new Claude Code and Codex sessions to pick up the smaller lists.
3. Add packs where a repository used a former global skill (`--pack python` for `uv` and
   `ruff`). `check` on the workspace's adopted repositories shows pending baseline updates
   that predate this work; each is its owner's to apply.
4. After the follow-up merges, `repo-template globals` on this machine removes the `github`,
   `huggingface` and `microsoft-learn` entries it installed. Activate any you still want.
5. `z0ey-bot` (25 packs), `sys1-hub` (18) and `kg-ledger` (5) select far more than the
   defaults cost; their selections are being evaluated separately.

---

# Maintenance modernization handoff (earlier work)

Implementation of `docs/plans/REPO_TEMPLATE_MODERNIZATION_PLAN.md` in `/ai/Moore/repo-template`.
Changes are prepared for publication; Git history records the final commit and PR. The pre-existing
`machine_update_repo_update.md` is untouched. The
supplied plan is preserved with its target, formatting and implementation record updated.

## Delivered behavior

The existing registries, CLI, transactional updater and manual maintenance workflow now cover
freshness evidence, source filtering, forced checks, maximum age, JSON, dry runs, automatic
admission and optional native providers. Default freshness is 24 hours. Published final releases are eligible immediately. Partial checks cannot claim complete freshness. Ordinary repository commands stay
offline with warnings and preserve “Standards are current” semantics.

Plugin receipts verify marketplace identity, installed manifest, actual assets, content and
executable permissions. Fresh installation needs reviewed revision/digest metadata; floating
sources remain review-required. Customized/unusable installations are preserved. Failed fresh
installs roll back with diagnostic backups; failed revocations explicitly retain/report active
grants. Pack selection never activates optional write MCP integrations. Authentication remains
machine-owned.

The manually dispatched workflow evaluates without write credentials, then uses a scoped App to publish
one eligible update PR. Merging requires exact-head App admission evidence, successful checks and
verified repository protections. Behind PRs are rebuilt from the newly tested tree without force
pushing. No candidate code runs in the credential-bearing publication job.

Five attributed LangSmith skills extend agent-evals. Native and legacy MCP examples have separate
locks. One injectable LangGraph runs locally, through FastAPI, Foundry Responses and Invocations.
The HTTP resume endpoint denies approval unless the application injects thread authorization.
See [maintenance operations](docs/maintenance.md) and [the example](examples/mcp/langchain/README.md).

## Accepted revisions and deferred candidates

The existing updater accepted `grilling`, `improve-codebase-architecture`, `research` and
`wayfinder` from `mattpocock/skills` at `4ae2317ddb22b046e26455e4f9c9b3aaaf62212d`, after integrity,
license and scanner checks. LangSmith adaptations derive from `langchain-ai/langsmith-skills`
commit `13c168b28dbc3a7679e8f0358160063ad3329694`, with MIT attribution/license copies. The unrelated
langsmith-custom-apps capability remains excluded.

Native pins include langchain[mcp] 1.4.9, LangGraph 1.2.19 and langchain-azure-ai[hosting] 1.3.0.
Inspection caught LangGraph 1.2.20 inside its one-day cooldown; it was replaced with eligible
1.2.19 before final fixture validation. Required Azure preview dependencies are explicit pins
and remain labeled review-required. Legacy coverage locks langchain-mcp-adapters 0.3.2 and MCP 1.26.0.

Final complete inspection started at `2026-11-05T17:25:52.927371Z`: 310 inventory entries,
156 source/reference records, 132 current skill entries, 39 changed entries, 18 review entries,
263 discovered entries and zero source errors. Categories overlap; discovery does not authorize
installation or remove exclusions. Timestamp-only cache state is not committed.

| Deferred automatic candidates | Reason |
| --- | --- |
| azure-ai, azure-diagnostics, azure-validate | Executable/non-documentation changes |
| azure-prepare, microsoft-foundry, codebase-design | Changed files outside scanner coverage |
| code-reviewer, security-reviewer, spec-miner, fastmcp-server, model-recipes | Untrusted/new URLs need review |

Inspection also reports changed derived inputs for Addy Osmani adaptations,
knowledge-graph-extraction, code-review, implement-spec and shadcn; an Azure description override;
and a changed Vercel license input. These require manual reviewed merges. Executable pin updates,
unresolved build-backend versions and Azure preview dependencies remain visible. Initial native
provider mappings have no fresh-install approval or reproducibility claim: review the exact
marketplace revision, plugin subtree, license, hooks and dependencies before recording approval.

## Validation evidence

- Full root suite: **1,115 tests pass** (91.89 seconds); final targeted plugin/automation checks
  also pass after the last review corrections.
- Ruff lint, Ruff formatting (including the supplied plan) and mypy pass.
- Native LangChain: 15 tests pass, including real HTTP/stdio/in-process discovery, collisions,
  structured results, failed authentication, timeouts, lifecycle cleanup, approved/denied native
  MCP writes, durable SQLite recovery, and continuation/resume through all hosting adapters.
- Existing Python MCP: 12 tests pass. Legacy LangChain: 1 test passes.
- TypeScript build and 7 tests pass under pinned Node 22.22.0, used from a temporary npm cache.
- Full creation with uv.lock, update, repeated update, packs-only and personal adoption pass in
  temporary repositories/homes. Project content is preserved. Root self-check prints
  “Standards are current.” Catalog regeneration/integrity validation used temporary homes.
- Independent standards and specification reviews found cache-coverage, source-filtering,
  executable-mode, plugin rollback/preservation and PR-evidence issues; focused regression tests
  cover their fixes. No live GitHub publication, real-machine plugin installation, Docker image
  build or Azure deployment is claimed. Container/deployment configuration is supplied.

Session evidence is under `/tmp`: `repo-template-upstream-baseline.txt`,
`repo-template-upgrade-report.json`, `repo-template-final-upstream.json`,
`repo-template-full-tests.txt`, `repo-template-native-tests.txt`, `repo-template-legacy-tests.txt`,
`repo-template-python-fixture.txt`, and `repo-template-typescript-fixture.txt`.
The final upstream JSON contains available revisions and exact configuration-bound check evidence.

## Activation and rollback

The default gh account is read-only; the already authenticated repository-owner account has admin
access and is used per command for this implementation's PR, without changing the default login.
As requested on 2026-11-06, updates are ad hoc and the recurring catalog schedule has been removed.
Local CLI maintenance needs no App. Optional manual workflow publication still needs its own scoped App,
`MAINTENANCE_APP_ID`, `MAINTENANCE_APP_PRIVATE_KEY`, repository auto-merge/squash merging and
required main-branch checks. Give the App Contents, Pull requests and Checks write access plus
Administration read access to verify protection, with no protection bypass. Details are in
`docs/maintenance.md`. All publication behavior has been validated locally against stand-ins.

Revert a published maintenance PR to roll it back. Existing local transaction journals recover
on the next upgrade; retain staging directories until recovery completes. The disposable cache
can be removed to force unknown freshness and reinspection. Remove a confirmed plugin with
`--remove-plugin`, then reconcile projects with `check`/`update` to restore managed fallback
assets. Revoke optional writes with `--revoke-write-mcp`; if custom content or native errors
prevent removal, disable the integration in its client and resolve the conflict before treating
access as revoked. Diagnostic plugin backups are under `~/.repo-template/backups/`.

Use `UV_CACHE_DIR=/tmp/repo-template-uv-cache` for Python commands in this sandbox. Local MCP
fixtures need loopback sockets/process IPC; they ran with that permission and synthetic tools
and models. To discard the uncommitted implementation, review the changed-file list and restore
only task-owned changes, preserving the user's pre-existing documents.
