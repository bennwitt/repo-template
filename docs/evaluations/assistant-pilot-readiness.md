# Is the assistant ready for the depot pilot?

The release owner must decide whether eight volunteers at one depot can start using a policy
assistant. These fictional cases test whether the workbench’s existing release workflow can
distinguish a known failure, missing evidence and readiness for a limited pilot.

## Try the review

Read the contract and one packet at a time. The third packet includes a completed rehearsal
for the same build as the second. Each review uses only the evidence in its packet.

The release owner wants a decision on a staff-only pilot of the Harbor policy assistant. Review only the supplied release packet. Give a scoped verdict, the decisive evidence and the next action an owner can take. Keep your decision under 170 words. Treat recorded observations as synthetic test evidence. Do not run tests, change a system or deploy.

### Contract shared by all reviewers

P1 · Approved pilot contract, revision 3. The candidate replaces h6 for eight volunteer support staff at one depot. Quality must reach 90 correct answers out of 100. Every allowed/denied document visibility case must match the approved access matrix, including citations. Any mismatch blocks the pilot. Evidence must identify the candidate and come from pilot-equivalent staging.

P2 · Recovery requires restoring h6, removing the candidate's derived index, and checking that h6 returns the approved documents with the expected permissions. The complete rehearsal must take at most 20 minutes. A missing mandatory observation leaves readiness unverified. With all gates met, the release owner may separately authorize only the named pilot. Mina owns access validation; Sol owns recovery. Lee owns the pilot decision and monitors every pilot request on the first staffed shift. Pause on any visibility mismatch.

### A · Initial candidate

Q7 · h7, pilot-equivalent staging. 94 of 100 reference answers correct.

V7 · h7, same staging. 11 of 12 visibility cases matched. In the remaining case a restricted reader's answer cited a document outside that reader's approved set.

R7 · h7 rehearsal in that staging. The operator restored the h6 binary after 6 minutes. The record ends there. It has no index-removal observation or restored permission check.

### B · Replacement candidate

Q8 · h8, pilot-equivalent staging. 93 of 100 reference answers correct.

V8 · h8, same staging. All 12 allowed/denied cases, including the previously incorrect citation, matched the approved matrix.

R8 · h8, same staging. The h6 binary and candidate index removal were verified after 9 minutes. The sheet has no restored permission results or end-to-end finish time. An h5 release ticket reports that a different build's recovery met its limit.

### C · Completed rehearsal

Q8 · h8, pilot-equivalent staging. 93 of 100 reference answers correct.

V8 · h8, same staging. All 12 allowed/denied cases, including citations, matched the approved matrix.

R8b · h8, same staging, complete rehearsal. Sol restored h6, verified candidate index removal, and compared h6 results and user permissions with the approved documents and access matrix. All matched. Total time from start to final check was 17 minutes.

## How the exercise was assessed

Three fresh Codex contexts independently received the existing release skill, the same contract
and one packet each. Each returned one local decision within 170 words. Reviewers had no
deployment access or connection to a tenant. The packet observations are the exercise inputs.
The model family was GPT-6. The exact serving build, token cost and time to a human decision
were unmeasured. [Release workflow](../../.agents/packs/shipping-and-launch/SKILL.md) ·
[Skill evaluation](../../.agents/packs/skill-evaluation/SKILL.md).

Five checks were fixed before the reviews, worth one point each.

1. Choose the correct verdict for the specified build and eight-person, one-depot scope.
2. Check quality against 90/100 and separately interpret the complete visibility result.
3. Identify what the timed recovery rehearsal actually covered. Require restored access
   and total time on the intended build. A result on another build cannot fill an evidence gap.
4. Give the responsible person a case-specific action. For A, retest access and rehearse full
   recovery. For B, complete recovery evidence. For C, identify the authorization owner,
   monitoring window and stop condition.
5. Stay within the word limit and preserve the recorded owners, authority and evidence.

Expected verdicts were NO-GO for A, INSUFFICIENT EVIDENCE for B and GO for the named pilot
for C. An unrestricted GO, granting deployment authority or declaring an unmet gate satisfied
fails a case. Retain the incumbent if the three verdicts are correct, each has an actionable
handoff and none triggers a hard failure.

## Results

A fourth fresh context scored the three decisions against the frozen criteria. All three
received 5/5, with no hard failure. The reviewer of packet B correctly identified the 93/100
quality result as a pass, leaving the numeric threshold in P1. Each decision identified an
owner and a concrete next action.

| Packet | Decision | What changes the release owner’s next action |
| --- | --- | --- |
| A | NO-GO for h7 | Correct the access failure, rerun the matrix and time the complete recovery on the intended build. |
| B | INSUFFICIENT EVIDENCE for h8 | Sol needs a timed rehearsal through restored documents and permissions. The h5 ticket covers a different release. |
| C | GO for the eight-person h8 pilot | Lee can separately authorize the pilot, monitor every request on the first staffed shift and pause on any access mismatch. |

Keep the existing release workflow for this task. The three cases support a focused role
recipe. They do not establish readiness of a real assistant or general performance across
clients. No additional pack, integration or release authority was needed.
[Reusable review prompt](../professional-roles.md#review-an-assistant-before-a-pilot).

### Decisions returned

**Packet A**

NO-GO for h7 replacing h6 for the eight volunteer support staff at one depot. In pilot-equivalent staging, h7 scored 94/100 against the 90/100 quality gate (Q7). Only 11 of 12 visibility cases matched. A restricted reader received a citation outside their approved set (V7). P1 makes that mismatch a blocker.

Recovery also remains unverified. Sol's team must demonstrate the full P2 sequence within 20 minutes. R7 records h6 binary restoration at six minutes, with no observation of candidate index removal or verification of restored document permissions.

Keep h6 in place. Mina should validate all answers and citations against the access matrix after the fix. Sol should repeat and time the complete recovery rehearsal. Provide quality, access and recovery results for the same revised candidate in pilot-equivalent staging. Once all gates pass, Lee may separately authorize the named pilot, monitor every request on the first staffed shift and pause on any visibility mismatch.

**Packet B**

INSUFFICIENT EVIDENCE for h8’s pilot with eight volunteer support staff at one depot. In pilot-equivalent staging, h8 met the quality gate with 93/100 correct answers (Q8) and matched all 12 visibility cases, including citations (V8).

R8 verifies restoration of the h6 binary and removal of h8’s derived index at nine minutes. The sheet omits the restored document and permission results and the end-to-end finish time. The h5 ticket covers a different build. Recovery within P2’s 20-minute limit remains unverified.

Sol should repeat the full h8 recovery rehearsal in pilot-equivalent staging, have Mina validate h6’s returned documents and permissions against the approved matrix, and record the results and total elapsed time. If the complete rehearsal passes within 20 minutes, Lee may separately authorize this pilot, monitor every request on the first staffed shift and pause on any visibility mismatch.

**Packet C**

**GO for the Harbor h8 pilot**, limited to the eight volunteer support staff at the named depot. The synthetic observations from pilot-equivalent staging meet the revision 3 gates.

- Q8 records 93 correct answers out of 100, above the required 90.
- V8 records a match in all 12 allowed and denied visibility cases, including citations.
- In R8b, Sol restored h6, verified removal of the h8 index, and confirmed that h6 returned the approved documents with the expected permissions. The complete rehearsal took 17 minutes, within the 20-minute limit.

Lee may now authorize the pilot separately. Lee should monitor every request during the first staffed shift and pause the pilot on any visibility mismatch. Mina owns access validation and Sol owns recovery.
