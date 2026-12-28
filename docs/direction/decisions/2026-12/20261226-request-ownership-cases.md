---
id: ADR-request-ownership-cases
title: Settle the open cases of request ownership
summary: For cases of request ownership that the rules left open, we decide by the published state who may work, retry, order, repair and clean up, to keep one owner under parallel sessions, accepting more steps for the agent.
proposal: SPEC-invariant-documents
supersedes: [ADR-delivery-classification]
status: accepted
created_at: 2026-12-25
---

# [ADR-request-ownership-cases] Settle the open cases of request ownership

Superseded in part by `ADR-single-owner-backlog`: the plan branch claim, dedicated claim commit and retention of the claim on postponement in §4 item 4, and the claimed draft confirmation and automatic branch discard in item 5.

Supersedes in part `ADR-delivery-classification`: the conditions that no `plan-<slug>` exists and that Planning has not begun for a session reclassification, so far as the user confirms it for a claimed draft and its branch.

## 1. Context & Problem Statement

`ADR-shared-request-ownership` decides that one published change moves a request between owners. It leaves open what parallel
sessions of one task may do, how a retry recognizes its own change, what claims a formal draft, who may repair a
contradictory record and how taken work ends. Collecting the rules and modelling them showed orders of events in which two
tasks own one request, a retry undoes a later change or finished work lands on a returned attempt
(`MAT-invariant-model-trial`).

## 2. Decision Drivers

- One owner or one end is visible on the published ref, also after an interruption.
- Several sessions and clones work without a shared lock.
- The user decides what ends, returns or repairs work.
- A case has one outcome that a model can check.

## 3. Considered Options

| Case | Selected | Rejected |
| --- | --- | --- |
| Several sessions of one task | All may work; the state at landing decides | One session at a time: needs a lock that clones do not share |
| Recognizing a retry's own change | An identifier that survives rewritten commits | Same state at the tip: a retry repeats a pause that another session has lifted |
| History too short to show a change | Report and stop | Count it as missing: a shallow clone applies the change twice |
| Claim of a draft | The first published `plan-<slug>` branch, while it exists | Adoption: a draft stays blocked by a task that never plans it |
| Order from another task's session | Pause, return, drop and session reclassification after one confirmation | None: the user has to find the old session. All: another task finishes work it does not own |
| Repair of an ended attempt | Allowed after approval; the attempt stays ended | No repair: a broken marker blocks its dependents for good |
| Dispute whether an attempt ended | The user decides; a published successor settles it as ended | Always ended: live work is lost. Always open: two owners |
| Leftover plan branch | Its task removes it, anyone else after approval | Anyone: unpublished Planning can be lost |

## 4. Decision Outcome

Chosen: the selected column. The published ref decides each case, because sessions and clones share nothing else (second
driver). The user confirmed them, except three parts that follow from others. The condition on a published successor in
clause 8 follows from the first driver. The first commit of a claim in clause 4 follows from the trailer in clause 2. That a
retry without its candidate never rebuilds, in clause 2, follows from the confirmed case of a history too short to show a
change. `INV-request-ownership` states them as rules.

1. Several sessions of the owning task may work at once. Work lands only if the attempt is open at the tip it merges onto.
2. A retry reuses its change if the history shows its identifier. It rebuilds the change if the complete history shows that
   it is missing and the rules still allow it at the observed tip. Otherwise it reports. The identifier is a commit trailer
   (user). A retry that has lost its own candidate never rebuilds.
3. A paused workspace is resumed before work, landing or completion.
4. A formal draft is claimed by its published plan branch and only while the branch exists. The
   branch starts with a commit of its own that names the task, because the trailer needs a commit to stand in. A draft never returns to the
   queue, and postponing it keeps the claim.
5. A user may order a pause, a return, a drop or a session reclassification from another task's session after one
   confirmation that shows the owner. Work, landing and completion stay with the owning task. For a claimed draft the
   confirmation of a session reclassification also covers its plan branch, which is discarded after the deletion, as in a
   rejection.
6. Taken Adaptive work stops only by pause, completion, return or drop. A drop ends it as returned without a successor.
7. An ended attempt is never reopened. Later findings run as new work that links it.
8. A contradictory record is only read and reported until the user approves a repair. An ended attempt stays ended. If it is
   disputed whether it ended, the user decides, except that a published successor settles it as ended.
9. A leftover plan branch is reported. Its own task may remove it, a session of another task only after approval.
10. The request text in the pickup evidence stays fixed while a task has the request. The task records a change of scope in
    its workspace on the user's decision.

`ADR-shared-request-ownership` stays in force. These clauses add cases to its rule of a single validated publication and change
none of its clauses.

## 5. Consequences

- Good: each combination of state and event in the model has an outcome.
- Bad: a session can work locally on a workspace that another session has paused, until it reads the ref. The work cannot
  land.
- Bad: a claim whose publication was interrupted is reported and not repeated, because a removed branch leaves no trace.
- Bad: these clauses bind agents through an instruction. No command enforces most of them.

## 6. Confirmation

The model in the document's `model/` directory checks the clauses about state and order; several of its `Mut_`
and `V_` configurations show that a rejected reading fails. Whether agents follow the instruction is review only.
