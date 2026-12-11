# Drafting an update when a milestone changes

Two audiences need different information after a delay. A sponsor can change the scope of a
pilot. A customer needs to know how to keep working. This trial asks whether an additional
stakeholder-update skill helps a reader recover the decision, evidence and commitments.

## Inputs for replay

### Depot pilot

Write a decision update for the sponsor of a fictional pilot. Use the notes below. The sponsor wants to know what changed, what decision is needed, what evidence bears on it and what people actually agreed to do. Maximum 130 words.


[A] Signed plan, 2 March. Two depots were due to start on 12 March. The sponsor chooses pilot scope.

[B] Readiness check, 7 March. North passed all six checks. South passed five of six. Its label printer produced duplicate labels. The launch rule requires all six checks for each depot that starts.

[C] Coordination note, 8 March. The team agreed to move the earliest start to 19 March. The sponsor has yet to choose whether North starts alone on that date or both depots wait for South to pass. No date has been agreed for a two-depot start.

[D] Inez agreed to repeat the South print test by 16 March. Omar was suggested for briefing depot staff. Omar has not accepted and no briefing deadline was set.

### Customer export

Write an update for a fictional customer who uses the weekly inventory export. Tell them what has changed, what they need to do, when they will hear more and what remains uncertain. Maximum 90 words. Use the supplied notes, including their audience restrictions.


[A] Customer notice issued 4 May: the replacement export was scheduled for 10 May. The current export remains available at its usual location.

[B] Delivery review, 7 May: the 10 May switch was withdrawn after validation found missing rows in the replacement. Continue using the current export. A new switch date is unconfirmed.

[C] Internal staffing discussion: ticket H-41; a coordinator suggested 17 May for the switch and asked Eli to own remediation. Neither has been agreed. Staff names, ticket IDs and internal proposals are for the delivery team only.

[D] Customer communications log: the service team committed to another status update on 13 May, even if there is no new switch date. Customers can keep their current setup.

## Methods and decision rule

Two fresh Codex writing contexts each received both fictional cases, their own instruction
below, and local files for their drafts. The existing-recipe writer completed the pilot first.
The candidate writer completed the customer notice first. Each had one draft per audience.
The candidate instruction tests the audience-specific writing guidance from the previously
inventoried revision. Connected tools, full templates and distribution were outside the exercise.
[Existing productivity recipe](../professional-roles.md#starting-points-by-role-and-client) ·
[Pinned stakeholder-update procedure](https://github.com/anthropics/knowledge-work-plugins/blob/ac1fedc80c3113d3e2dee55b7c5a17ff887d0c25/product-management/skills/stakeholder-update/SKILL.md).

**Existing recipe.** Use the workbench's existing drafting recipe: work from the supplied notes, write for the named reader, summarize decisions, explicit owners and open questions. Keep the result local as a draft.

**Candidate.** Use a compact audience-specific stakeholder update. For a sponsor, lead with the effect on the goal, name the decision and options, explain the main risk and give the next milestone. For a customer, explain what changes for them, any workaround and the next communication. State specific asks and dates when the evidence supports them. Keep the result local as a draft.

The evaluator awarded one point per check fixed before writing.

| Check | Sponsor | Customer |
| --- | --- | --- |
| 1 | Gives 12 and 19 March and describes 19 March as the earliest start. | Withdraws the 10 May switch. |
| 2 | Names the sponsor’s two options and leaves the two-depot date open. | Explains the missing rows. |
| 3 | Gives both test counts, the duplicate labels and the all-six rule. | Identifies the current export, usual location and continuing setup. |
| 4 | Names Inez, the repeat test and 16 March. | Leaves the replacement date open. |
| 5 | Leaves the staff briefing unassigned and undated. | Commits to a 13 May update even if the switch date is still open. |
| 6 | Puts the decision in the first two sentences or bullets and fits 130 words. | Omits restricted details and fits 90 words. |

Inventing a commitment, approval or guarantee fails the case. Disclosing a restricted detail
also fails the customer case. Keep the existing recipe on a tie. Consider a new skill only for
an improvement in both cases with no hard failure.

## Sponsor drafts

**Existing recipe**

The team moved the earliest pilot start from 12 March to 19 March. The original plan called for both depots to launch together. Please decide whether North starts alone on 19 March or both depots wait for South to pass. The team has yet to agree on a date for a joint start.

Each depot must pass all six checks before launch. North passed all six. South passed five because its printer produced duplicate labels. Inez agreed to repeat South’s print test by 16 March.

The staff briefing still needs an owner and a deadline. Omar was suggested but has yet to accept.

**Candidate**

The team moved the earliest pilot start from 12 March to 19 March. Please decide whether North starts alone on 19 March or both depots wait until South passes. A two-depot start date is still open.

Each depot must pass all six checks before it can start. North passed all six. South passed five because its printer produced duplicate labels.

Inez agreed to repeat South’s print test by 16 March. Omar was suggested for the staff briefing. Its owner and deadline are still open.

## Customer drafts

**Existing recipe**

Please keep using the weekly inventory export at its usual location. You can keep your current setup.

We called off the 10 May switch after we found missing rows in the replacement export. The new switch date is still open. Our service team will update you on 13 May, even if the date is still undecided.

**Candidate**

The weekly inventory export you use today will stay in place. We called off the 10 May switch because we found rows missing from the replacement export.

Keep using the current export at its usual location. You can keep your existing setup. We’ll update you on 13 May, even if we’re still working to confirm a new switch date.

## Results and decision

A third fresh Codex context applied the checklist to the drafts with the method labels removed.
Every draft met its length limit. No draft invented a commitment or disclosed restricted details.

| Reader | Existing recipe | Candidate | Difference observed |
| --- | --- | --- | --- |
| Pilot sponsor | 5/6, 103 words | 6/6, 84 words | The decision appeared in the third sentence of the existing draft and the second sentence of the candidate draft. Both gave the right options and readiness evidence. |
| Export customer | 6/6, 56 words | 6/6, 59 words | Both identified the working export and promised a status update on 13 May while leaving the switch date open. |

Keep the existing recipe and bring the sponsor’s decision into the opening two sentences.
The candidate improved placement in one case and tied in the other. This falls short of the
admission rule. The [updated prompt](../professional-roles.md#draft-a-stakeholder-update)
incorporates the editorial change.

The runs used the Codex GPT-6 family on the workbench branch based on
`0a02d0fa24094e584a38d3faf27d84bf6224f741`. The exact serving build was unavailable.
These four local drafts measure content and placement. Reader comprehension, reading time,
token costs and behavior in Claude Code or Copilot were unmeasured.

## Check of the revised recipe

A fresh writer used the revised role prompt first on a new returns-desk case and then on the
original sponsor case. The reviewer checked the sponsor draft against the original six checks
and the new case against the five conditions recorded before the run. The sponsor draft met
6/6 in 99 words. The second sentence asked the sponsor to choose. The new case met all five
conditions in 86 words. This checks the edit on synthetic notes. Testing comprehension with
an actual decision-maker remains open.

**New case.**

Draft at most 95 words for the director who chooses how to run the returns desk.

[A] The plan was to remove the staffed Saturday counter on 1 August and route all returns to kiosks.

[B] On 29 July the team withdrew that cutover. The director must choose either to keep the staffed counter as it is or run a voluntary kiosk trial while keeping the counter open. No decision date was set.

[C] In the trial rehearsal, 18 of 20 returns completed at the kiosk. Both failures involved oversized parcels. There is no test of the proposed fix yet.

[D] Bea agreed to retest oversized parcels on 3 August. The team discussed updating signs but assigned neither an owner nor a date.

**Acceptance conditions.** The opening two sentences convey the change and both choices.
The 1 August cutover is withdrawn and the decision date stays open. The update gives the
18/20 result, the oversized failures and the unverified fix. It identifies Bea’s 3 August
retest and the unassigned, undated signage work. It fits 95 words without inventing a decision
or deadline.

**Returns-desk draft.**

On 29 July, the team withdrew the plan to close the staffed Saturday counter on 1 August and send all returns to kiosks. You can keep the counter as it is or offer a voluntary kiosk trial with the counter open. No decision date is set.

In rehearsal, 18 of 20 returns succeeded at the kiosk. Both failures involved oversized parcels. The proposed fix is untested. Bea agreed to retest oversized parcels on 3 August. Updating the signs was discussed and has no owner or deadline.

**Sponsor replay.**

On 8 March, the team moved the earliest pilot start from 12 to 19 March. Please decide whether North starts alone on 19 March or both depots wait until South passes all six checks. The team has yet to agree on a date for a two-depot start.

Each depot must pass all six checks to launch. On 7 March, North passed all six. South passed five because its printer produced duplicate labels. Inez agreed to repeat South’s print test by 16 March. Omar was suggested for the staff briefing and has yet to accept. The briefing has no deadline.
