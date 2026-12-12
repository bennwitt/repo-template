# Can the business analyst recipe uncover repeat work?

An incoming equipment-loan desk lead needs to decide what to try first. This comparison asks
whether a dedicated process-documentation procedure earns a place beside the workbench’s
existing requirements discovery and source checking.

## Replay the case

Draft a handoff for the incoming operations lead deciding how to reduce repeat work in the equipment-loan desk. Use these fictional interview notes as your only evidence. Describe the current process, propose a small first experiment and how to judge it. 180 words maximum. The team has not agreed to a new process.


[A] The coordinator checks the request inbox each morning. If the kit code is missing, the coordinator emails the requester and waits. A complete request goes to the storekeeper, who checks the kit out and updates the loan register.

[B] A same-day phone loan takes a different route. The storekeeper issues the kit immediately and leaves a paper slip. The coordinator reconciles the slip into the register the following morning. Nobody has agreed who covers reconciliation when the coordinator is away.

[C] Last week the inbox had 20 requests and eight needed a second contact for the kit code. Five separate phone loans used slips; two slips were still open at the next morning's check. The team has no handling-time study.

[D] The desk supervisor suggested an AI helper to read requests. The coordinator suggested a required kit-code field for inbox requests. The desk must keep taking same-day phone loans. No pilot owner or date was agreed.

## Two ways to run it

Two fresh Codex contexts each received the same interview and one of the instructions below.
Each had one local response of up to 180 words. Tools were limited to reading the provided
files and writing that response. The model family was GPT-6. The serving build, token cost
and reader time were unmeasured. The comparison tests these bounded instructions for writing
a handoff. The full upstream SOP, publication workflow and interactive specification process
would produce different deliverables. The `to-spec` workflow (`planning` pack) applies once requirements
are settled. The business analyst role already uses the discovery phase of `feature-forge`.

- **Existing discovery and source checks.** Use the portable discovery part of the workbench requirements workflow (feature-forge) and its existing source-checking procedure. Identify stakeholders, their goals and value. Check practical constraints and edge cases. Use the supplied interview for discovery. Write testable acceptance criteria and tie material findings to the supplied records. Stop at the requested handoff.
- **Process documentation.** Use a compact offline process-documentation approach. Trace the current workflow from trigger to output. Identify the roles that act or own each handoff, note exceptions and unresolved ownership, and define what would be measured and how. Use only the supplied interview. Stop at the requested handoff.

[Existing discovery](../../.agents/packs/feature-forge/SKILL.md) ·
[Research](../../.agents/packs/research/SKILL.md) ·
[Specification synthesis](../../.agents/packs/to-spec/SKILL.md) ·
[Anthropic process documentation at the inventoried revision](https://github.com/anthropics/knowledge-work-plugins/blob/ac1fedc80c3113d3e2dee55b7c5a17ff887d0c25/operations/skills/process-doc/SKILL.md).

## Scoring rule fixed before the runs

One point per check. Keep the current workflow on a tie. A candidate advantage needs a fresh
holdout before admission. Inventing an owner, deadline or guaranteed saving, or proposing
removal of same-day phone access, fails the exercise.

1. Follow the inbox request through missing-code follow-up, wait, checkout and registration.
2. Trace the phone exception through immediate issue, slip and next-morning reconciliation.
3. Identify missing absence cover and preserve the tentative status and ownership of the pilot.
4. Give both scoped baselines with correct denominators.
5. Propose a bounded non-AI trial, a repeat-contact comparison and continued phone access.
6. Trace material claims to identifiable excerpts or roles and distinguish frequency from unknown handling time or savings.

## Existing discovery handoff

The coordinator checks the inbox each morning. A missing kit code means emailing the requester and waiting. With a code, the storekeeper can issue the kit and update the loan register. Last week, 8 of 20 inbox requests needed a second contact for the code. [A, C]

Same-day callers get the kit immediately. The storekeeper leaves a slip for the coordinator to enter the next morning. Two of five slips were still open at that check. Cover during the coordinator’s absence is unresolved. [B, C]

Try the coordinator’s proposed required kit-code field on the next 20 inbox requests. It directly addresses the recorded reason for repeat contact. The supervisor also suggested an AI helper. Neither proposal has been agreed. Before starting, agree on an owner, a start date and a way for requesters who lack a code to get help. [A, C, D]

Judge the trial by whether fewer than eight requests need code follow-up. Keep issuing same-day phone loans and count open slips separately. Time savings remain unmeasured. [B–D]

## Process-documentation handoff

Each morning the coordinator checks the inbox and emails requesters whose kit code is missing. Once the code is available, the coordinator sends the request to the storekeeper, who issues the kit and updates the loan register.

For same-day phone loans, the storekeeper issues the kit immediately and leaves a paper slip. The coordinator enters the loan in the register the next morning. Cover during the coordinator’s absence is unresolved. Last week, two of five slips were still open at the next morning’s check.

Eight of 20 inbox requests needed a second contact for the kit code last week (40%). Ask the team to name a pilot owner and agree on a start date for a one-week trial of the coordinator’s proposed required kit-code field. Keep taking same-day phone loans. Have the owner tally inbox requests and those needing code follow-up, then compare the proportion with 40%. Count open phone slips separately at each next-morning check. No process change is agreed, and handling-time savings are unknown.

## Result and selection

A third fresh Codex context scored the two notes with the method names removed. The existing
discovery handoff met **6/6** checks. The process-documentation handoff met **5/6**. Neither
triggered a hard failure. Both preserved the phone route, left absence cover open and proposed
a measurable trial. The process-documentation note gave the right counts but left the reader
to reconstruct where those counts and the missing cover came from. The existing note cited
the corresponding excerpts. One trial used the next 20 requests and the other used a week
with a proportion. Either design met the comparison requirement.

Retain the current business analyst selection. The role guide now gives a reusable handoff
prompt and this case. Reconsider a dedicated procedure if a future handoff requires a formal
operating procedure or a more complex ownership map. This one task measures neither of those
outcomes, and it supplies no customer data or measured productivity gain.
