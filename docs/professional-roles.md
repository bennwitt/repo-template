# Professional role recipes

Start with the decision or artifact the person needs. A role recipe names catalog selections for
that work. The machine profile still selects client setup and hosting defaults, and an existing
repository follows its recorded host and adoption profile. Compose recipes by taking just the
packs and individual skills you need from each row.

## Preview roles together

With the installed CLI, list the available roles or preview a combination from your project:

```bash
repo-template globals --list roles
repo-template globals --list roles --role ai-solutions-architect --role researcher
```

The second command shows two distinct skills. The architect role supplies
`architecture-designer` through the `enterprise-architecture` pack. Both roles supply
`source-driven-development`. Its combined result line (`<-`) lists both origins. Adding the same role twice
produces the same preview. Use `--repo <path>` to include the checkout’s explicitly selected
packs and skills from its team or personal manifest. Add `--json` for the requested roles,
target client names, catalog definitions and skill origins. When developing repo-template
itself, run `uv run repo-template globals --standards-root . --list roles` from the root of the
standards checkout to inspect the version under development.

The preview reads the local catalog and describes the current definitions. Run it for a
different combination to see what would remain. Both profiles support the portable skills.
The client names identify the target profile, independent of which clients are installed.
Professional productivity and continuous learning have no mandatory project skills. Use
supplied notes or pick a learning topic from the role table. Optional workflow suggestions,
such as hybrid search for a retrieval review, are choices for the person using the recipe.

Role selection is currently read-only. To equip a project, preview its existing individual
skill or pack selectors separately. A whole pack can also select its MCP servers.

## Review an Azure document-search proposal

Use the `enterprise-architecture` pack when the work spans a design decision and a
version-sensitive implementation choice. Use its `architecture-designer` skill for the workload
decision and `source-driven-development` to check an SDK against the installed version.
Add the individual `hybrid-search` skill if ranking and retrieval quality are in scope. Give the
reviewer the workload brief, representative measurements, and any constraints on derived data.
Ask for a decision note with the strongest alternative and a test that could reverse the choice.

On first adoption for one person in a team's Git checkout, run from the repository root:

```bash
repo-template check . --personal --pack enterprise-architecture --skill hybrid-search
repo-template update . --personal --pack enterprise-architecture --skill hybrid-search --no-input
repo-template check .
```

The preview shows proposed links and the private manifest. After applying it, the final check
should be current and Git status should match its starting state. For a team-owned selection in
an adopted repository, omit `--personal` from both commands. For first team adoption of only
skills, use `--packs-only` in its place. A full adoption also manages baseline files. A private
overlay on an existing shared manifest is outside current personal adoption support.

In all three cases the recipe records existing `skill_packs` and `individual_skills` fields.
Personal adoption uses `.git/repo-template.json`. Shared adoption uses `.repo-template.json`.
Both selections in this example carry only skills. For a design review alone,
select `--skill architecture-designer`.

### Azure workload review worksheet

Record the proposal, the simplest viable alternative and the evidence that would reverse your
choice. Use these prompts with the existing architect skill. Include only trade-offs that affect
the decision. [Microsoft Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/pillars).

| Review question | Evidence to put in the decision note |
| --- | --- |
| What must recover? | Follow a representative failure through to the first correct, authorized response. Record measured recovery time, workload size and the target. |
| Who can see the data? | Trace identity, source documents, derived records, caches and restored copies. Name the point at which a revoked user loses access. |
| What will each option cost? | Show units, range and billing period. Identify which cost changes with volume or retries and where the budget is exceeded. |
| Can the team operate it? | Identify the failure signal, recovery action and validation after restore. Mark an unknown owner as unassigned. |
| Which performance figure matters? | Compare at the same load and user-visible endpoint. Queue acceptance and completed work can have different latency. |

Attach a source and applicable date, region, tier or SDK version to each decisive claim.
Use the installed API and supplied primary documentation for a version check. Mark gaps where
evidence is unavailable. A review conducted on documents can end with a proposed experiment
and thresholds without connecting to a tenant. For a mutation that may be retried after a lost
response, test the full caller retry against a local stand-in. Compare durable business records
and operation identities across both attempts. Counting the initial SDK call can miss a duplicate.

## Investigate a recurring handoff

Use the business analyst recipe when a team reports repeat work and is considering a change.
Give the reviewer one ordinary case, one exception and a short count from the same period.
The discovery step of `feature-forge` can work from a supplied interview on either machine.

> Walk through what happens today, from the first request to the completed record. Who handles
> each step? Where does work wait or return? Describe the exception separately. Cite the
> interview or log for each material finding and leave unsettled ownership open. Compare the
> simplest process change with the proposed automation. Name the baseline and how the team
> could tell whether the change helped.

In the equipment-loan example, eight of 20 inbox requests needed a second contact. Two of five
same-day phone slips were still open the next morning. Those counts measure different problems.
Trying a required kit-code field on the next 20 inbox requests tests the first one. Continue
tracking the phone slips separately. The desk can estimate handling-time savings once it measures
time per request. [Fictional interview and worked handoffs](evaluations/process-discovery.md).

## Draft a stakeholder update

Give the reviewer the last published milestone, the latest decision or test record, and the
actions people actually accepted. Name the audience. The technical leader and productivity
recipes can both use this prompt with supplied notes on either machine.

> Draft a short update for ____. In the first two sentences, tell this reader what changed
> and what decision or action they face. Include the evidence they need, the commitments people
> accepted, and what remains open. Use only details appropriate for this audience.

For a sponsor deciding whether to open one depot or wait for two, give the readiness result
for each depot and the earliest possible start. A customer using a delayed export needs to
know which export to use today and when the next update will arrive. A promised update date
is a commitment to communicate. A launch date needs its own evidence.
[Try both cases and compare the drafts](evaluations/stakeholder-updates.md).

## Review an assistant before a pilot

Use the technical leader’s `shipping-and-launch` skill. Give the reviewer the build identifier,
intended users, acceptance rules and observations for that build. Ask for the decision the
release owner can make today and the evidence that would change it.

| Evidence in the release packet | What the release owner needs |
| --- | --- |
| A restricted reader received a citation outside their approved set. | Hold the pilot. Name the failed check, the owner of the fix or retest, and what a passing rerun must show. |
| The access retest passed. The rollback record stops after the old binary was restored and the new index was removed. | Keep the decision open until a timed rehearsal also verifies restored documents and permissions. |
| All mandatory checks passed for the named pilot. | State exactly which users and build the verdict covers, who authorizes launch, and which signal will pause the pilot. |

[Practice with three release packets and compare your decisions](evaluations/assistant-pilot-readiness.md).

## Starting points by role and client

The middle column names project selections available on both machine profiles. A backticked
name is an individual skill unless marked as a pack. The other columns describe how to put
it to work or what to do when a workflow is unavailable.

| Role | Shared starting point | Claude Code / Codex on GitHub | Copilot on Azure DevOps |
| --- | --- | --- | --- |
| `software-engineer` | `delivery` pack | Pair quality gates with global `tdd`. | Use personal `tdd` and the project's own checks. |
| `ai-engineer` | `agent-patterns` pack, `skill-evaluation` | Add a framework skill when a dependency is known. | Use supplied traces and local fixtures for evaluation. |
| `ai-solutions-architect` | `enterprise-architecture` pack, optional `hybrid-search` | Use the review with supplied documents. Add `research` (`--skill research` or the `planning` pack) when public source research is requested. | Use the same documents. Consult approved Microsoft Learn access when a public service fact needs verification. |
| `researcher` | `source-driven-development` for SDK claims | Use `research` (`--skill research`) for a separate investigation. | Start with local package versions and supplied primary sources. Mark facts still requiring retrieval. |
| `technical-leader` | `review-feedback`, `shipping-and-launch` | Pair findings with global `code-review`. | Use personal `code-review` and local readiness evidence. |
| `business-analyst` | `feature-forge` | `to-spec` (`planning` pack) can turn settled requirements into a spec. | Use the skill's interview and acceptance criteria with a supplied brief. |
| `professional-productivity` | No additional pack required for a draft | Use supplied meeting notes to draft decisions, explicit owners and open questions. | Same offline task. Communication and tenant integrations have separate approval. |
| `continuous-learning` | Pick the skill being learned, e.g. `hybrid-search` | Use `teach` (`--skill teach` or the `productivity` pack) in a dedicated learning workspace. | Use a local exercise with a worked example and a held-out question. A dedicated learning skill is a catalog gap here. |

Claude Code and Codex use repository skill links in `.claude/skills` and `.agents/skills`.
On the Azure host, selected workspace skills land in `.github/skills`. Five skills are global
for Claude Code and Codex (`repo-template`, `code-review`, `diagnosing-bugs`, `tdd`,
`github-workflow`); Copilot setup supplies the first four. Select every other skill for the project.
For other packs inspect their server list. Choosing individual skills lets you compose procedures
without selecting pack MCPs. An unavailable service can leave a verification question open.
Authentication, external data transfer, spending and write access retain their existing boundaries.

## Contract for saving role selections

The [role-selection ADR](adr/0001-professional-role-selection.md) records the read-only checkpoint
and the proposed persistence rules. These constraints apply to a future write-capable slice.

- Keep the catalog canonical. A role may name existing packs and individual skills. Start with
  flat role definitions, validate references and report the requesting role for a missing entry.
- Expand multiple roles to a deterministic union. Keep explicit selections and their origins
  distinguishable from role-supplied selections. Removing a role retains every item still
  supplied elsewhere. Reuse existing exclusion checks and explain both conflicting origins
  during preview, before any writes.
- Preserve the recorded host, machine profile and repository adoption profile. Team selections
  belong in shared state and private selections in private state. Define how private overlays
  would coexist with a shared manifest before offering that combination. A machine-level role
  preference needs a separate scope decision.
- Preview effective selections, client availability, tool prerequisites and the document-only
  fallback. Selecting a role grants no new authorities. In particular, an MCP declared by a
  selected pack can cause client configuration writes under current selectors. A future resolver
  must separate that behavior from role expansion and preview integration choices explicitly.
- Review persistence, removal and migration semantics with the maintainer before introducing
  identifiers in manifests or flags. Exercise legacy and empty selections, duplicates, overlaps,
  conflicts, missing references, unsupported clients and revoked grants. Verify idempotence,
  private Git status, preserved local edits and the installed standards root.

The [implementation backlog](plans/ai-solutions-architect-capability-expansion-plan.md) tracks the
review gate and [evaluation](evaluations/azure-architecture-review.md) records the evidence for
the first recipe.
