# Professional workbench implementation plan

## Outcome and scope

An architect reviewing an Azure workload needs a defensible decision about cost, recovery and
access. Today the catalog offers general architecture design and Azure implementation workflows.
A professional role should let a person combine those capabilities for the work in front of them
on either supported machine. The first release vehicle is a documented recipe using existing
repository selectors. The maintainer reviews an ADR before any role schema or command is built.

## Backlog in dependency order

| Task | Depends on | Deliverable and acceptance |
| --- | --- | --- |
| 0. Triage | Current checkout | Reconcile pack, skill, server and license manifests. Record baseline and dated primary-source evidence in the [inventory](professional-workbench-inventory.md). Defer unverifiable material. |
| 1. Azure design review | 0, verified Microsoft source A1 | Evaluate one offline adaptation against the incumbent. Keep a separate skill only for a demonstrated gap, otherwise compose the existing procedures and keep the Azure prompts in the role guide. An architect can compare a simpler option, trace assumptions and name a test that changes the decision while offline. Exercise actual catalog selection on both machines, with no new MCP, and compare an incumbent and candidate on matched work. |
| 1b. Evidence mapping | 0, 1 findings, R1 | Test a bounded claim/counterevidence map on supplied conflicting sources versus incumbent research. Keep a second executable validator or format only if the output needs its contract. |
| 2. Discovery and communication | 0, 1 results | Start with one sanitized interview or process brief. Compare incumbent requirements and research skills against the process discovery or stakeholder-update candidates. Advance only if the decision, owner and evidence are easier to recover without invented commitments. |
| 3. Governance, learning and artifacts | 0 and a named unmet task | Run one synthetic release assessment, learning lab or editable diagram through existing skills. Verify source versions, accessibility/rendering or a demonstrated competency. Require per-asset redistribution evidence before importing material. |
| 4. Tool assessment | Documented gap after 1–3 | Compare at most one additional provider to existing docs on public inputs. Review auth, data destinations, cost, retention, read/write scope and failure behavior. Use local fixtures. Live service use, paid calls, enterprise access or activation need separate approval. |
| 5. Context-layer architecture | 1 and a representative retrieval workload | Compare lexical, structured, direct-context, hybrid and graph options under matched ACL, relevance, freshness, latency and cost constraints. Reuse retrieval and graph evaluations. |
| 6. Role resolution | Recipes tried on both machines and maintainer review of a proposed ADR | Specify scope, persistence, conflicts and removal. Implement only after approval and run no-role/multi-role, legacy migration, missing-tool and grant-revocation tests in temporary homes. |

The next role design discussion can proceed alongside the capability backlog. Task numbers convey
dependencies, not authority to install or activate a service.

## Execution record

Base `0a02d0fa24094e584a38d3faf27d84bf6224f741`, branch
`feat/ai-solutions-architect-capabilities`. Input handoff Git blob
`73adab74e6173bd720ceeb345edcbeefdd1a5960`. The original handoff and its metadata were
untracked on entry. Local research, implementation and isolated testing are authorized.
The development checkout and installed standards distribution have separate lifecycles.

The catalog at base contained 39 packs, 159 pack skills, 51 global skills and 19 server
definitions. The machine profile selects the client/host defaults. The recorded repository host
takes precedence on later runs. Both profiles already support individual pack skills, letting
a recipe avoid the MCPs attached to an entire pack. Copilot's personal global skill set is smaller.

### Baseline

Ran from the development checkout with a temporary HOME and catalog/uv/XDG caches, using the
checkout's CLI and locked environment. `uv sync --dev` checked 18 installed packages.
`uv run pytest -ra` passed 1,249 tests and skipped the optional rdflib test.
`uv run ruff check .` passed. `uv run mypy src` passed on 31 files.
`uv run ruff format --check .` reported 126 formatted files and exited 2 on the pre-existing
binary metadata file with a Markdown extension. `uv run repo-template check .` proposed only
the local Git hooks path (exit 1). These predate the slice. The catalog JSON listing succeeded.
`uv run repo-template globals --check --standards-root .` proposed 55 creates and 116 updates
in the empty home (exit 1). No machine drift conclusion follows from this preview.

### Implemented checkpoint

- **Catalog** — Reviewed and trialed the MIT A1 adaptation. Four independent task runs across two
  fixtures gave both procedures 6/6 on each. Withdrew the experimental directory and its local
  source record. The `enterprise-architecture` pack instead selects two canonical procedures.
  `architecture-designer` supplies alternatives and decisions. `source-driven-development`
  supplies primary-source checks for an installed SDK. Together their original packs select 14
  distinct skills. This pack selects two. Individual selection remains available.
- **Provenance** — Both members already have source, license and maintenance records. See the
  [catalog](../../.agents/skill-sources.json), [lock](../../.agents/.skill-lock.json) and
  [notices](../../THIRD_PARTY_NOTICES.md). Regeneration added the pack and both placements
  to the README. No newly distributed skill or license required a lock or notice change.
  The [evaluation](../evaluations/azure-architecture-review.md) retains the withdrawn candidate
  text and its upstream attribution for replay.
- **Composition** — The [role guide](../professional-roles.md) maps eight roles to both machine
  profiles and includes a private/shared recipe, an Azure review worksheet and the ADR contract.
  Current selections use existing manifests and flags. Runtime source, setup and MCP definitions
  have no changes.
- **Research** — The [inventory](professional-workbench-inventory.md) covers 23 pinned source
  repositories, dated license evidence, SDK and integration gaps, prior art and admission gates.
- **Next action at the P0 checkpoint** — Compare R1 on one contested SDK decision using supplied, contradictory,
  versioned public excerpts. Score claim-level support, counterevidence and gaps against the
  incumbent research workflow before packaging it. B1/B2 process discovery and stakeholder
  reporting follow if a bounded task demonstrates a gap. Role resolution waits for maintainer
  ADR review. Enterprise access and live integrations remain separate approval decisions.

### Verification and resumption

Final pack registry SHA-256 `b4f81035cbf452bfca9f9d4876fa56888194d8ff153358fbd4b4912bde2c153a`.
The [base pack inventory](https://github.com/bennwitt/repo-template/blob/0a02d0fa24094e584a38d3faf27d84bf6224f741/.agents/skill-packs.json)
and [base server scopes](https://github.com/bennwitt/repo-template/blob/0a02d0fa24094e584a38d3faf27d84bf6224f741/.agents/mcp-servers.json)
are the comparison inputs. Final catalog listings show 40 packs, 210 distinct skills and
the same 19 server definitions. The new pack's `mcp` list is empty on both machines.

Checks used uv 0.11.15, Python 3.11.15, Ruff 0.16.8 and mypy 2.3.1. Machine and repository adoption effects
were confined to temporary homes and throwaway repositories. For catalog regeneration,
`AI_DEV_STANDARDS` identified the development checkout **in the test process only**.
Restricted PATH excluded Claude Code and no Codex configuration directory existed in that
home. Regeneration exercised the actual maintenance entry point and did not start a client.

| Command or exercise | Observed result |
| --- | --- |
| `uv run repo-template globals --standards-root .` then `uv run repo-template globals --check --standards-root .` in the disposable home | Regenerated catalog and notices. Final isolated check printed “Standards are current.” Notices matched HEAD. |
| `uv run repo-template globals --list --json --standards-root .` with each machine profile | Both listed the two expected pack members, unselected, with no MCP. |
| `uv run pytest tests/test_selection.py -k architecture -ra` | Both machine cases initially failed on the unknown pack. Both passed after admission, including after removing pre-existing ignore patterns from the fixture. |
| `uv run repo-template check <tmp-repo> --personal --pack enterprise-architecture --skill hybrid-search`, matching `update --no-input`, plain `check` and repeated `update --no-input` | Verified actual CLI against both saved profiles. Repeated with `--packs-only`. All four cases produced exactly the expected Git status and links. Each final check was current. No project MCP configuration appeared. Shared GitHub packs-only used the normal skill-directory ignore patterns in the temporary repo's private Git excludes. |
| `uv run pytest tests/test_mcp_examples.py tests/test_mcp.py tests/test_optional_mcp.py -ra` | 168 passed across offline MCP fixture metadata, rendering, preservation and grant handling. The standalone transport SDK environments and live clients were outside this catalog-only change. |
| `uv run pytest -ra` | 1,255 passed, one optional rdflib test skipped. After the documentation check list was refined, `uv run pytest tests/test_docs.py tests/test_selection.py -ra` passed all 56. |
| `uv run ruff check .`, `uv run mypy src` | Passed. Type-check covered 31 source files. |
| `uv run ruff format --check .` | Same baseline binary metadata error. Excluding that one input passed on 130 files. A public-tree copy of HEAD plus just the intended changes passed formatting on all 129 files. |
| `uv run repo-template check .` | Same pre-existing local hook setting proposed. `check . --no-hooks` was current. In the public-tree test repository the normal `update --no-input` set only its local hook path and a plain repeat `check` was current. |
| Two matched pairs, then an SDK smoke test and a repeat | No specialist advantage. The final pack identified the synthetic SDK mismatch. Its initial acceptance test missed the caller retry. The amended worksheet yielded all five checks on the repeat. See the evaluation for prompts, outputs and limits. |

The catalog freshness cache for the new revision was empty. Public candidate verification
covered the sources in the inventory. Fleet-wide upstream freshness was not measured.
The working tree is uncommitted. Manifest persistence for role IDs and live Claude/Copilot
model behavior still require a later design review and client evaluation respectively.

### P0 review scope

Independent standards and specification reviewers rechecked the final scope. The holdout and
withdrawal resolved the admission finding. The privacy fixture now starts without any project
ignore rules, the inventory includes the three first-party discovery indexes, and this record
captures post-change checks. Both reviewers reported no remaining material findings.

`git diff --stat HEAD` covers eight tracked files (87 insertions, four deletions).
`git status --short` also identifies four new deliverables listed below and the two original,
untracked handoff inputs, which stay local. For resumption inspect the tracked diff and the four
new documents together.

| Status | Files |
| --- | --- |
| Modified, catalog and usage | `.agents/skill-packs.json`, `.agents/skills/repo-template/SKILL.md`, `README.md`, `HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md`, `GLOSSARY.md`, `CHANGELOG.md` |
| Modified, tests | `tests/test_selection.py`, `tests/test_docs.py` |
| New, role guide and evidence | `docs/professional-roles.md`, `docs/evaluations/azure-architecture-review.md`, `docs/plans/professional-workbench-inventory.md`, `docs/plans/ai-solutions-architect-capability-expansion-plan.md` |

### R1 follow-up

Compared the existing research workflow with a Markdown evidence map on identical synthetic
SDK and service-contract excerpts. Two fresh researchers wrote decision notes. A third evaluator
scored anonymized outputs against six checks fixed in advance. Existing research scored 6/6 and
the map scored 5/6. Only the incumbent named an independent list for verifying complete recovery.
Retain the incumbent and close the first comparison. Reopen the candidate if a more complex
decision exposes a concrete gap. [Worked example and both answers](../evaluations/research-evidence-map.md).

This documentation-only follow-up adds the evaluation and updates this record and the inventory.
The catalog and both machine profiles use the P0 contents. The next backlog task is B1, process
discovery, starting with a description of one recurring task or a fictional workflow.

### B1 process discovery

On 2026-12-11, completed the discovery portion of task 2 on the same development baseline.
Two fresh writers and a third blinded evaluator compared the current requirements discovery
and source-checking workflow with a bounded version of process documentation. The existing
workflow met all six checks. The candidate met five. Retained the business analyst selection
and added a [recurring handoff exercise](../professional-roles.md#investigate-a-recurring-handoff).
The [replay](../evaluations/process-discovery.md) contains the fictional input, method prompts,
two responses, scoring criteria and result. Both machine profiles can use the supplied-input recipe.

- **Next build item, B2.** Use a fictional project update with a changed milestone and an
  unassigned action. Compare the existing drafting workflow with a stakeholder-update
  procedure on whether a decision-maker can recover the decision, evidence and actual commitments.

Verification used the locked checkout environment with a disposable home and caches.
`uv run --offline --frozen pytest -ra` passed 1,256 tests and skipped the optional rdflib
test. The focused documentation run passed 25 tests. Ruff lint and mypy passed. The format
check covered 132 files with the previously recorded binary metadata file excluded.
The local `check . --no-hooks` reported current standards and unknown upstream freshness.

### B2 stakeholder updates

Completed the communication portion of task 2 on 2026-12-11. Two writers tested the existing
recipe and the bounded stakeholder procedure on a fictional pilot delay and a customer notice.
A third context scored anonymized drafts against criteria fixed before the runs. The candidate
put the sponsor’s decision one sentence earlier. Both customer drafts passed all six checks.
Retained the current catalog selection and added the opening decision request to the
[role recipe](../professional-roles.md#draft-a-stakeholder-update). The
[evaluation](../evaluations/stakeholder-updates.md) preserves the methods, cases, drafts, scores and limits. A fourth writer
tried the revised prompt on a fresh returns-desk case and replayed the sponsor case. Both
outputs met every predeclared check for their case.

**Next build item, task 3.** Exercise the existing `shipping-and-launch` and evaluation
guidance on a fictional assistant release. Give the reviewer one passing quality measure,
one failed access-control check and incomplete rollback evidence. Check whether a release
owner can identify the decision, required fixes and evidence for reopening the review.

Verification used the locked checkout and disposable home and caches.
`uv run --offline --frozen pytest -ra` passed 1,257 tests, with one optional rdflib skip.
The final documentation run passed 26 tests. Ruff lint, mypy on 31 source files, and
`git diff --check` passed. Formatting covered 133 files with the known binary metadata file
excluded. The local standards check with `--no-hooks` was current and reported unknown
upstream freshness.

### G1 release readiness and role design review

On 2026-12-11 three independent reviewers exercised the existing release procedure on
fictional packets for the same depot pilot. A fourth evaluator awarded 5/5 to each decision
against the frozen checks. The [worked case](../evaluations/assistant-pilot-readiness.md)
records the packets, decisions, limits and scoring criteria. The [technical leader
recipe](../professional-roles.md#review-an-assistant-before-a-pilot) now includes the review
prompt. Retain the existing catalog and release skill.

Prepared [ADR 0001](../adr/0001-professional-role-selection.md) against the current selection,
repository dispatch, pack exclusions and manifest writers. It proposes repository-scoped
role IDs, skills-only expansion and a read-only first implementation checkpoint. **Next role
action is maintainer review.** The proposal introduces no runtime flags, manifest changes or
new machine defaults. Task 4 still depends on a demonstrated tool gap. The representative
context-retrieval workload in task 5 can proceed separately using synthetic evidence.

Verification on base `0a02d0fa24094e584a38d3faf27d84bf6224f741` plus the working tree used
the locked checkout and disposable home and caches. The full suite with the new release
exercise passed 1,258 tests with one optional rdflib skip. After the ADR joined the link
checks, the focused documentation suite passed all 28 tests. Ruff lint, mypy on 31 source
files and diff whitespace checks passed. Ruff format passed on 135 files with the previously
recorded binary metadata file excluded. Local standards were current with the existing
`--no-hooks` exception. The catalog reported unknown upstream freshness.

### Role catalog and read-only composition

On 2026-12-11, took the maintainer’s instruction to continue after ADR 0001 as approval for
the read-only checkpoint. The [canonical catalog](../../.agents/professional-roles.json)
defines the eight documented roles. The [preview](../professional-roles.md#preview-roles-together)
expands their skills using the selected standards root and the existing exclusion rules.
An explicitly selected pack or individual skill can participate through the existing shared
or personal repository manifest. Productivity and learning have no mandatory project skills.
Optional exercises stay in the role guide. The release has no role writer, saved role state
or integration activation.

Tests first reproduced a missing list mode and a rejected repeated role argument, then
demonstrated catalog validation, overlap and sorted origins, changed definitions, empty roles,
recorded selections and both machine profiles. Two independent reviews found an exclusion
reachable through a third pack and simultaneous team/personal manifests producing an
incomplete preview. Both CLI reproductions failed on the first implementation. Checking
expanded member skills and using the existing adoption preflight resolved them. The
[selection tests](../../tests/test_selection.py) preserve both cases. An integrity test also
keeps skill provenance errors visible when a role definition is invalid.
[Catalog validation test](../../tests/test_provenance.py).

**Next role decision.** Review the proposed persistence semantics in
[ADR 0001](../adr/0001-professional-role-selection.md) before introducing writable role
selection. In particular, explicitly keeping a skill must survive removal of the last role
that also supplies it. Older writers must refuse manifests they cannot safely preserve.

The checkout’s locked CLI listed every shipped role individually on both profiles and
returned both origins for the shared architect/researcher skill. A temporary catalog also
previewed a role referencing the Figma pack with its optional grant absent, present and
revoked. The same two project skills appeared each time and the temporary home retained its
contents. Independent standards and specification reviewers rechecked both fixed cases.

Final checks on the development worktree at base `0a02d0fa24094e584a38d3faf27d84bf6224f741`:
`uv run --offline --frozen pytest -ra` passed 1,276 tests with one optional rdflib skip.
Ruff lint, mypy on 32 source files and diff whitespace checks passed. Ruff formatting passed
on 136 files with the known binary metadata file excluded. An isolated catalog regeneration
and final check reported current standards. The restricted PATH had no Claude binary and
the disposable home had no Codex configuration. The repository self-check with the
previously recorded `--no-hooks` exception was current. Live clients were outside this
read-only checkpoint.
