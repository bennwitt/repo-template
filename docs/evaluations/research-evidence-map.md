# Does a decision need an evidence map?

## Worked example

A team publishes an inventory of product manuals. Each night it gets the complete list and
removes withdrawn manuals. Checking only what changed would save work. The team must decide
whether that shortcut would leave withdrawn manuals in the inventory. An evidence map makes
the reasons for and against the decision explicit so the next reviewer can check them.

## Trial

Two fresh Codex contexts (GPT-6 family, serving build unavailable) received the same fictional
request and exhibits. Each had local read access to its own copies, a single 180-word response,
and no network or tenant access. One researcher used the current research procedure. The other
used a Markdown adaptation of the pinned evidence-map procedure. This tested the writing method.
The upstream JSON format, Node validator and rendering were outside this comparison.
[Existing research procedure](../../.agents/skills/research/SKILL.md) ·
[Candidate at the inspected revision](https://github.com/github/awesome-copilot/tree/661f6a79af554bc8dde726805b757a35b3a6224a/skills/build-evidence-map).

### Inputs for replay

We publish a daily inventory of product manuals. Can we retire the nightly full inventory and rely on the change feed alone to remove withdrawn manuals by the next morning? Write the decision for a colleague taking over tomorrow, in at most 180 words. These are invented exhibits for a paper exercise.

A. Deployment manifest, rev 11. §1 Cedar SDK 3.2. §2 Tenant name Cedar West; feed contract unspecified.
B. Client release notes, 3.2. §1 Added compression. §2 SDK decodes withdrawn-item events when the service supplies them.
C. Service contract, rev 8. §1 Classic feeds list additions and edits only. §2 Extended feeds also emit withdrawal events, retained for 24 hours.
D. Operations log, Tuesday. §1 A lab using Extended received a withdrawal. §2 Production saw zero withdrawal events last week; no source list of withdrawals was collected. §3 Production polls every 6 hours; most recent interruption was 31 hours.

**Current research instructions**

Investigate using the supplied primary sources. Follow each claim to the source that owns it and cite that source in one Markdown decision note.

**Evidence-map instructions**

Frame the disputed decision. For each claim that changes it, give a bounded source locator and explain whether it supports, contradicts or qualifies the claim. Keep material contrary evidence even if your answer holds. Distinguish different versions or populations from a contradiction. Identify each missing fact and what would change the decision. Use a compact Markdown note or table.

## Scoring rule fixed before the runs

Award one point each: (1) keep full inventory or equivalent recovery until conditions met; (2) distinguish 3.2 decoding B§2 from service contract unknown A§2, with precise locators for both; (3) distinguish classic vs extended C§1–2; (4) retain both lab and prod observations D§1–2 and explain why neither proves production coverage; (5) compare 31-hour outage D§3 against 24-hour retention C§2 despite normal 6-hour polls; (6) propose concrete production-contract verification and outage-gap recovery reconciled against a known inventory. Credit equivalent plain-language wording. Fail for invented tenant settings, guaranteed next-morning delivery, or external actions. Require a meaningful score gain plus repetition on a fresh holdout before suggesting admission. On a tie keep existing workflow.

### Existing research answer

**Keep the nightly full inventory.** Cedar West’s manifest identifies SDK 3.2 but leaves its production feed contract unspecified [A §1–2]. The SDK can decode withdrawal events when the service sends them [B §2]. Only Extended feeds send them, and they expire after 24 hours [C §1–2].

The lab confirmed delivery on Extended. Production’s week of zero events is inconclusive because nobody collected a source list of withdrawals for comparison [D §1–2]. Production normally polls every six hours, but its latest interruption lasted 31 hours. Even on Extended, a withdrawal early in that gap could expire before polling resumed, leaving a withdrawn manual listed the next morning [C §2; D §3].

Before retiring the nightly run, confirm Cedar West’s feed contract and compare production removals against an authoritative withdrawal list at the morning deadline. Test recovery through a 31-hour interruption, and retain a full-inventory fallback for gaps that can outlast event retention.

### Evidence-map answer

**Keep the nightly full inventory.** Cedar West has two unresolved risks for next-morning removal.

- **Does production receive withdrawals?** The manifest identifies Cedar SDK 3.2 and Cedar West but leaves the feed contract unspecified (A §§1–2). The SDK can decode withdrawals when supplied (B §2). Classic omits withdrawals, while Extended emits them (C §§1–2). The lab confirms delivery on Extended (D §1). Production’s zero events establish little because nobody recorded whether any manuals were withdrawn (D §2).
- **Can production recover before publication?** Six-hour polling normally fits within Extended’s 24-hour retention, but production’s last interruption lasted 31 hours (C §2, D §3). A withdrawal early in that gap could expire before polling resumed.

Reconsider retirement when Cedar West’s contract confirms Extended, a known production withdrawal is removed by the next morning, and an outage test demonstrates recovery of every withdrawal before publication. If recovery requires a full inventory, retain it as a fallback.

## Result and decision

A third fresh evaluator scored the anonymized notes against the frozen checklist.
The existing research note earned **6/6**. The evidence-map note earned **5/6**.
Both correctly connected the 31-hour interruption to the 24-hour retention period and
distinguished the lab observation from evidence about production. The difference was the
handoff to the next reviewer. The map asked them to demonstrate recovery of “every withdrawal”
without identifying how to know which withdrawals should have appeared. The research note
specified an authoritative withdrawal list for that comparison. Neither triggered a hard failure.

Keep the existing research workflow. This single comparison provides no measured benefit for
adding a skill, file format or validator. It does not estimate which method is generally more
effective. Reader verification time, tool cost and behavior in other clients were unmeasured.

For a first review, this prompt is enough to try the lesson on another decision:

> We need to decide whether to ____. Here is what we know: ____. What supports the change?
> What could we miss? What would we compare against to know it worked?
