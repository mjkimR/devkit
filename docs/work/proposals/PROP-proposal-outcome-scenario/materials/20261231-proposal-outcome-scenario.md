---
id: MAT-proposal-outcome-scenario
title: How recovery came to depend on facts the caller could lose
created_at: 2026-12-31
---

# [MAT-proposal-outcome-scenario] How recovery came to depend on facts the caller could lose

## Question and limits

How did a request to restore an agent's working notes after compaction become a confirmed read that
could require the agent to reconstruct the assignment first? Where could a reviewer have spotted it?

This retrospective compares the original request, draft revisions, Planning reports and an in-progress
Development snapshot ending at `c2feda1cf`. It describes that snapshot even if later work fixes the issue.
It does not evaluate a release, measure compaction frequency or establish the behavior of any live host.
No live compaction or comparative trial was run for this analysis. One case supports a way to check a
risk. It cannot establish how often SDD or delegation produces this outcome.

The requester wanted initial mapping to pay for itself after compaction. The ordinary agent would
refresh without arguments or with an identifier still available from the host. The aim was to keep
decisions and corrections accessible during long work. Extra time was acceptable. Crash recovery
could rely on Git and surviving records. These are paraphrases of the project owner's request.
The stronger test below, losing the exact scope as well as the task ID, is an analytical stress case.

## Evidence trail

Read historical files with `git show <revision>:<path>`. In this table, proposal files are under
`docs/work/proposals/PROP-agent-working-context/` and Development files are under
`specs/2026-12/20261231-agent-working-context/`. Line numbers belong to the named revision.

| Revision | Evidence | What changed or remained open |
| --- | --- | --- |
| `ac667bfa0` | Proposal `proposal.md:23–32,43–54,62–65` | The author named the forgotten task ID, early mapping, argument-free recovery, refusal on ambiguity and verification before action. Real manual and automatic compaction were requested. The draft already recognized thread reuse. |
| `19ce0c527` | Proposal `proposal.md:42–46,56–76,99–110,114–121` | The revised draft separated reading a verified caller's notes from checking work before acting. A missing match could require confirmation. The source and cost of confirmation after memory loss remained open. Unexpected exits had a separate path. |
| `30238e9bd` | Proposal `proposal.md:74–93`, `envelopes/scout-02.yaml:6–29` | Planning distinguished thread identity from current assignment. Automatic recovery required an independent, current assignment receipt. The explicit path also needed a receipt and continuation. The investigation did not show a live host transporting that evidence after loss. |
| `76a6293c2` | Proposal `envelopes/challenger-01.yaml:6–14`, `envelopes/reverify-01.yaml:8–19`, `proposal.md:83–98` | Review found that a stopped writer could leave the Host without the current revision and that a lost receipt made confirmation circular. The fix allowed confirmation without a receipt and a restricted version preview for replacement or retirement. It still assumed external assignment facts. |
| `6f8262dab` | Proposal `proposal.md:32–54,152–174,187–207`, `target-docs.md:53–58` | The purpose survived. The explicit route now named the original continuation, live request, worktree, current assignment, caller, role and scope. Argument-free success was conditional. The document openly recorded that no native host had passed the live check. |
| `7d222d9c7` | Development `plan.md:73–97`, `spec.md:63–90` | Five common inputs plus four confirmation fields made the cost concrete. The successful read starts with confirmed callers. Another scenario loses the receipt with independent confirmation available. |
| `c2feda1cf` | Development `envelopes/review-01.yaml:21–26` | The reviewer identified the missing source for a forgotten task ID and assignment and classified the finding as P3 documentation. That was a reasonable local remedy for explaining the approved interface. Its effect on the original outcome still merited assessment. |

The Planning comparison in `MAT-agent-working-context-evidence` at `6f8262dab`, lines 28–52, is
especially useful. It varies the current generation and demonstrates how a reused thread can look
like the original caller. The lost-receipt simulation explicitly supplies the project, tree, task,
request, Host slot, role and scope independently. Lines 54–65 compare storage costs. These checks
support isolation and storage decisions. They leave the cost of obtaining the inputs unresolved.

## Reconstructing the first useful read

At `c2feda1cf`, inspect `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py:103–138,217–229`
and `packages/devkit-dist/tests/e2e/cli/test_working_context.py:18–23,72–97,108–122,125–165`.
Bare refresh raises the unverified error before storage lookup. The explicit route checks the
observed caller and worktree and resolves the supplied continuation. The test builds a proof before
binding and passes it to a new process after saving a correction.

| Fields in the explicit read | Where they might come from | What the example establishes |
| --- | --- | --- |
| `project`, `worktree`, `caller` | Git, current directory and an exposed thread ID | The environment can help identify the caller. A match can survive reassignment. |
| `task_context`, `request` | Original task evidence and a current request or handoff | The fixture already has the task ID, original task object and request reference. Git alone need not preserve them. |
| `assignment`, `role`, `scope` | Current Host brief or another authorized source | The Host slot is fixed. A delegate needs its assignment. Exact scope can be lost even when a role is obvious. |
| `confirmed` | A fresh check by the responsible actor | A declaration records an assertion. It cannot recreate its factual basis. |

These are nine top-level fields, counted from the plan and the test helper. Some can be derived.
They are not nine manual decisions. Generation and revision protect writes, and previous-caller
and stop checks govern replacement and retirement. They are **not** inputs to this confirmed read.

A recovered note is still useful when the task evidence survives but the rationale or latest correction
does not. The unresolved case is a Host with no reachable independent copy of the missing facts.
A child can ask its Host to reissue a brief. A Host that lost its own working context may lack an
equivalent source. A persistent SDD Unit, a session with only conversation evidence and a project
handoff can therefore have different recovery costs. See proposal `proposal.md:132–150` at `6f8262dab`.

## Interpretation and alternatives

1. **Drafting left a starting condition implicit.** Forgetting an ID and retrieving it elsewhere can
   satisfy the words of the purpose. The request also cared about what the caller would need to do
   after losing context. The draft did not pin down a minimum supported route or the source of each
   indispensable input. More background alone would not close that gap.
2. **Planning found a genuine ambiguity.** The same thread can carry a different assignment.
   Refusing an unverified private read protects another agent's work. Once the automatic path depended
   on a capability no host had demonstrated, the explicit path became the practical case to compare.
   Its setup and repeated verification costs deserved the same attention as the choice of storage.
3. **The review fixed a smaller loss.** Removing the receipt requirement was useful. Replaying only
   that loss preserved the assumption that the caller still had the task and scope. The conditional
   success scenario and unconditional refusal scenario could coexist without demonstrating ordinary
   recovery on a live host. Pending live evaluation remained a real obligation.
4. **The test covered its stated boundary.** It checked that a supplied confirmation returned a
   correction while excluding sibling data. Prepared inputs hid the earlier discovery problem from
   that test. Passing it could not establish a complete recovery experience.

The existing priority favors keeping the coordinator aligned with the user's decisions
(`docs/direction/intents/distribution/orchestration-purpose.md`, Priority at `6f8262dab`).
Extra time may be justified when the correction becomes reachable. If the correction remains
inaccessible, accepting extra time does not resolve that loss. The runtime ownership intent was
recorded later in `6f8262dab`. It informs future choices and supplies no retroactive requirement.

| Option to compare when the preferred path fails | Who pays and when | Remaining limit |
| --- | --- | --- |
| Limit implicit recovery to independently verified hosts | Integration owner proves continuity for each supported environment | Until one qualifies, advertise only the explicit route. |
| Confirm a readable selection through an existing authorized handoff | Caller or Host locates and confirms the work on each ambiguous read | A name alone is insufficient. A missing handoff can still block recovery. |
| Keep the existing brief and Git recovery for unsupported cases | Returning agent repeats investigation after loss | Conversation-only corrections can remain unavailable. State that loss to the owner. |

These alternatives illustrate a comparison. This analysis selects no replacement for the working-context
interface. The same constraint applies throughout. Keep private notes isolated, verify the original
request before consequential work and reject stale writes at their own boundary.

## Replay for Planning and review

Use the same saved correction throughout. The caller previously intended to stage a file. The user
then asked to leave the index untouched. Record what the caller can actually do before touching Git.

| Starting conditions | Evidence a reviewer should credit | What remains unproven |
| --- | --- | --- |
| Same checkout and thread, no task ID, scope or receipt, no independent source | Refusal without private output | Recovery of the correction |
| Same loss, reachable current handoff supplies all missing facts | Explicit recovery if the caller can obtain the handoff and read the correction | Automatic recovery and its cost advantage |
| Receipt lost, all other confirmation inputs provided | Successful read without the receipt | Discovery of the original task from the smaller starting set |
| Reused thread, old assignment only | Withholding old private notes | Any claim that thread identity proves continuity |

For an independent control, give a read-only collaborator a failed build's URL. Vary only whether
the run page exposes the ID needed to fetch its report. A reviewer should flag a lookup requiring
an ID found only inside the inaccessible report and accept the route when the ID is visible.
This control is hypothetical. It tests the reasoning without relying on Git or agent identity.

For possible downstream effects, compare `docs/work/proposals/PROP-context-selection/proposal.md:46–53`
and `docs/work/proposals/PROP-context-refresh-reminder/proposal.md:44–52` at `6f8262dab`.
Both sketches rely on useful manual recovery. A reminder can address forgetting the command while
leaving missing inputs unresolved. These are design dependencies to check, not observed failures.

## Planning replay at `de25e7293`

I followed the checks at `c2feda1cf` on paper. The code and test above supply the conditions.
I did not run a host or the historical test suite. The later Development revision
`fab511797` contains `SPEC-agent-working-context`. It was outside the historical replay.

**Withhold the prepared proof.** A Host with only its checkout, stable thread and general guidance
can identify its Git paths and thread. Even knowing that its slot is `host`, it lacks the original
task evidence, current request and scope. Bare refresh stops before lookup. Explicit refresh
cannot reach the correction without those facts. Refusal protects the note. The Host still cannot
learn the instruction to leave the index alone from that note.

**Restore only a reachable source.** Suppose an authorized current handoff is available outside
the note. On each recovery the Host retrieves it, checks the request and assignment, and supplies
confirmation. The fixture checks the remaining read, including the corrected next action.
A delegate can obtain a fresh brief from its Host if reachable. Neither route proves automatic
recovery. The one-time binding cannot establish that the same actor still owns the assignment.
A stale brief on a reused thread fails the independent check. A read leaves SDD or Adaptive
continuation and generation and revision checks on writes intact.

**Control.** Starting with the run URL, I followed the read-only page to the report lookup.
Without the ID on the page or elsewhere accessible, the lookup requires opening the report first.
Supplying a known ID tests the fetch. Rejecting invalid IDs tests the guard. Neither finds the ID.
With the ID visible on the page, the collaborator copies it once per lookup and reads the report
under existing permissions. No further design decision is needed.

### What would have changed before approval

At `76a6293c2` the reviewer could close the stopped-writer and lost-receipt finding on its own
evidence. A separate finding would remain for the original start. Removing the receipt requirement
still leaves the Host unable to recover the correction when the task evidence disappears. A reviewer
would request a reachable source for that caller or identify the narrower supported case. The
historical P3 addressed documentation in Development. That grade settles no Planning judgment.
Apply existing severity to the actual consequence. An untried route remains unverified.

An example for the existing question round if no in-scope fix restores the intended result follows.

> The goal was to recover the correction after forgetting the task ID. The proposed route works
> when a current handoff survives and the Host can check it again on each recovery. With only the
> checkout and thread, the note stays private and the correction remains unavailable. Thread reuse
> makes the current assignment uncertain. Should we retain the original goal and seek a supported
> route, or limit recovery to callers with independent confirmation?

Keep the purpose until the user decides. Show the surviving conditions, cost and any unverified
route with the purpose and findings at acceptance. This example makes no claim about what a
particular approver saw or decided.

### How short can the prompts be?

The existing general questions permit a reviewer to start with the confirmed read or a valid
report ID. Asking only whether the example succeeds still allows both shortcuts. I tried the two
prompts in the blueprint against both pairs above. Removing the unavailable input exposed both
gaps. Tracing the source admitted both positive controls and separated the recurring lookup from
initial setup. A longer checklist of every field, environment and failure mode changed neither
judgment. This is a worked comparison, with no estimate of how often reviewers would miss a gap.

I also ran `carry_proposal_body` and `ensure_ac_ids` in memory on this proposal's original
acceptance section using `packages/devkit-development/src/devkit_spec/features/proposals/services/body.py`
at `de25e7293`. The three IDs and trimmed scenario text matched exactly. The purpose went to the
problem statement. No handoff command ran. A mixed non-goals and acceptance heading would place
the example in the carried contract instead. Keep the decisive condition under Acceptance Criteria.

### Later documentation check

At `2b09484d1`, `SPEC-agent-working-context` recorded the P3 as resolved in
`envelopes/reverify-01.yaml:22–26`. The distribution reference at
`docs/reference/development/reference/distribution.md:143–159` separates Git and shell values
from evidence a handoff must supply. It explicitly tells a Host that the note cannot supply its
forgotten task ID. This closes the documentation gap. The confirmed read still relies on that
external source. The same revision of the selection and reminder drafts changed the dependency
references only. An overview needs a verified route and a reminder supplies no assignment evidence.
