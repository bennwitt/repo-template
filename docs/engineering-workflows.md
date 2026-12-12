# Engineering workflows

Use the table to find a skill for the work in front of you. For instructions that belong in an adopted project, see the [agent workflow guide](agents/workflow.md).

A typical feature moves through these skills, from the `planning` and `implementation` packs
and the global `code-review`:

```mermaid
flowchart LR
  G["/grill-with-docs<br/>stress-test the idea"] --> S["/to-spec"] --> T["/to-tickets"] --> I["/implement"] --> R["code-review"]
```

| When you want to… | Use | Comes from |
| --- | --- | --- |
| Bring a repository to this standard | `repo-template` (this repository's own skill: check, update, resolve preserved files, packs) | global |
| Fix a hard bug or regression | `diagnosing-bugs` | global |
| Build test-first | `tdd` | global |
| Review changes | `code-review` (against repository standards and against the spec) | global |
| Work with GitHub repositories, PRs and CI | `github-workflow` | global |
| Find the right skill or flow | `/ask-matt` | `planning` pack |
| Stress-test a plan | `grilling`, `/grill-me`, `/grill-with-docs` (also writes ADRs and glossary terms) | `planning` pack |
| Turn a discussion into work | `/to-spec`, `/to-tickets`, `/wayfinder` (work larger than one session) | `planning` pack |
| Manage issues | `/triage`, `/to-questionnaire` | `planning` pack |
| Research a question | `research` | `planning` pack |
| Stop and question an approach | `/wait-what` | `planning` pack |
| Build from a spec or prototype an idea | `/implement`, `/implement-spec`, `prototype`, `property-based-testing` | `implementation` pack |
| Improve structure | `/improve-codebase-architecture`, `codebase-design`, `domain-modeling` | `codebase-design` pack |
| Describe a PR, track issues, harden Actions | `pr`, `github-issues`, `github-actions-hardening` | `github` pack |
| Manage a Python project | `uv`, `ruff` | `python` pack |
| Write Dockerfiles and Compose services | `docker-build-strategies`, `docker-compose-patterns`, `compose-gpu-serving` | `docker` pack |
| Pause and resume | `/handoff`, `/claude-handoff` | `productivity` pack |
| Learn and reflect | `/teach`, `/loop-me`, `/retro` | `productivity` pack |
| Steps only a human can do | `wizard` | `productivity` pack |
| Write | `writing-for-agents`, `/writing-fragments`, `/writing-shape`, `/writing-beats`, `code-documenter` | `writing` pack |
| Write or vet a skill | `writing-for-agents`, `skill-scanner`, `find-skills` | `skill-authoring` pack |
| Simplify an implementation | `/ponytail full` (explicit session mode) | `dev-workflows` pack |
| Audit security with independent verification | `/security-audit` (explicit invocation) | `security` pack |

Five skills are global. Add the others to a repository with `repo-template update . --pack NAME`
or one at a time with `--skill NAME`; see [minimal global defaults](skill-packs.md#minimal-global-defaults).

`setup-matt-pocock-skills` configures already installed workflows: tracker, triage labels and
domain-doc locations in `docs/agents/*.md`. Run it when tracker-dependent work needs missing
configuration; ordinary tests, debugging and review of a supplied spec do not need it. The local
adaptation preserves `AGENTS.md` as the authority and the `CLAUDE.md` import stub, supports local
Markdown without a remote, and keeps remote label creation separate from local configuration.
The adapted `code-review` covers the requested committed, staged, unstaged and untracked scope.

## Equip an existing project

New full-baseline `AGENTS.md` files direct agents to use the `repo-template` skill and CLI
before substantial implementation or when the stack or task needs a missing capability. The
[workflow guide](agents/workflow.md#equip-the-project-with-relevant-skills) explains how to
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
> capability, read [docs/agents/workflow.md](agents/workflow.md) for discovery, preview,
> application and verification within the user's authorized scope.

Packs-only and personal adoption create neither document; keep team instructions intact and
use the global `repo-template` skill for personal selection.

## Optional workflows

For Ponytail, add `dev-workflows` with `repo-template update <repo> --pack dev-workflows`,
then invoke `/ponytail full` to favor the smallest complete change. `lite` presents the smaller
option, and `ultra` also challenges unnecessary scope. Say "stop ponytail" to end the mode.
The template vendors the standalone skill with explicit invocation; its plugin hooks, dashboard
and review/audit companions are not included.

The [full Pocock/Addy evaluation](skill-evaluation.md) retains Pocock's core workflow and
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

## Selective Superpowers guidance

`review-feedback` handles incoming findings in `dev-workflows`; `skill-evaluation` compares
skill outcomes in `agent-evals`. Both can be selected individually. Existing global
implementation, diagnosis and TDD skills keep their names, with durable progress for substantial
tasks, evidence-based completion, focused tracing/waits and reuse of agreed test seams.
The [evaluation and selection](evaluations/superpowers.md) records the source decisions.
No Superpowers plugin or universal lifecycle router is installed. After updating the machine
catalog, reconcile existing pack users with `repo-template check .` and
`repo-template update . --no-input`; individual choices stay individual. Existing workflow
seed files are preserved, so merge relevant guidance manually. Format project files only,
avoiding installed skill symlinks.

[Back to the documentation overview](../README.md)
