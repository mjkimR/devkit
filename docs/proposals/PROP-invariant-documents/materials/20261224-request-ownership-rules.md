---
id: MAT-request-ownership-rules
title: Draft of the request ownership rules
summary: "Trial draft of an invariant document: the rules that decide which published record owns a backlog request, with the states, events and open gaps. It is no contract; the capabilities stay in force."
created_at: 2026-12-24
---

# [MAT-request-ownership-rules] Draft of the request ownership rules

This is the draft of `INV-request-ownership` that `MAT-invariant-documents-trial` describes and that
`MAT-invariant-model-trial` models. It is trial evidence and binds nobody: the rules in the capabilities and the
`shared-backlog` instruction stay in force. IDs of the form `INV-request-ownership#<slug>` name the rules below. Some
rules decide cases that the sources leave open, and the user has not confirmed them.

## Subject

A backlog request is work written down to be done later. These rules decide which record on the published integration
ref owns it and which task may work on it. The Host changes that owner for the user, and several clones may try at once.

| State | What the published ref holds |
| --- | --- |
| `Queued` | A neutral proposal. No task has the request. |
| `Draft` | A proposal bound to SDD, adopted from a neutral request or created as a formal draft. |
| `Active` | An Adaptive workspace whose task is working. |
| `Paused` | An Adaptive workspace whose task is on hold. |
| `Completed` | An Adaptive workspace with a verified outcome. |
| `Returned` | An ended attempt. A fresh `Queued` successor holds the remaining scope. |
| `Disposed` | No record. The request was dropped, split, replaced or done as a session. |
| `Conflicting` | Records that contradict each other or name no single owner. |

A prepared change that is not published is a candidate. A candidate is no state: the published one still applies.
A workspace started without a request follows the same rules from `Active` on.

Other documents own these neighbours:

- Planning, decomposition, acceptance, rejection and handoff of a formal draft: `CAP-DLV-proposal-planning`, `CAP-DLV-proposal-handoff`.
- Ranking of next work and milestone closure: `CAP-DLV-backlog-and-milestones`.
- Continuity of any Adaptive task, with or without a request: `CAP-DLV-adaptive-development`.
- Layout of the markers and of the pickup evidence: `CAP-DOCS-document-model#workspace-discrimination`,
  `DESIGN-proposal-handoff`.

## Rules

### Reading ownership

1. **One owner**: The published ref MUST show exactly one owner of a request or its terminal state.
2. **Neutral record**: A reader MUST treat a proposal as a neutral request only if it has both `status: queued` and
   `approach: unassigned` and carries no task identity.
3. **Formal by default**: IF a proposal or spec has no `approach`, THEN a reader MUST treat it as formal work, never
   as neutral. With status `queued` or `returned` it is conflicting instead.
4. **Conflicting evidence**: IF markers are malformed, identities conflict, a neutral or Adaptive record holds formal
   evidence, history shows that a neutral record was bound before, or the links to a former owner are missing, loop or
   compete, THEN the reader MUST report that record's ownership as unresolved, and the Host MUST NOT take, continue or
   end it before repair. Listing and ranking of other records continue.
5. **Visible conflict**: WHILE a record is conflicting, readers and checks MUST keep it visible for repair before they
   apply any history exemption, even if it is marked completed.
6. **No invented owner**: A fix MUST NOT invent a binding or a state.
7. **Reading claims nothing**: Listing and capturing requests MUST NOT convey ownership or start a workflow.

### Waiting in the backlog

1. **Capture**: WHEN the user defers work under either approach, the Host MUST save the request and its rationale in a
   neutral proposal without selecting a task, a workflow or an estimate.
2. **Queue on decision**: The Host MUST leave an incidental idea as a note until the user decides to queue it.
3. **Immediate work**: WHEN work starts at once, the Host MAY omit both the request and the workspace.
4. **No expiry**: WHEN a request ages or its milestone closes, the Host MUST retain it until an authorized transfer or
   disposition.
5. **Unclaimed before change**: WHEN changing a neutral request, the Host MUST first verify that its published source
   is unclaimed and that no competing branch exists.

### Publishing a change

1. **Single publication**: WHEN ownership changes, the Host MUST publish one validated change conditional on the
   observed integration tip or through equivalent serialized checks.
2. **Provisional candidate**: WHILE a change is unpublished, the Host MUST treat it as provisional and start neither
   delivery nor Planning from it.
3. **No forced ref**: The Host MUST NOT force a ref.
4. **Other checkouts**: The Host MUST leave other checkouts untouched.
5. **Last valid owner**: IF a decision, reference, open follow-up or recovery fact lacks a verified durable
   destination, or a needed edit exceeds the Host's authority, THEN the Host MUST retain the last valid owner.

### Taking a request

1. **Fresh task**: WHEN taking a queued request, a returned attempt's successor included, the Host MUST resolve one
   fresh task from the current default or the explicit entry before binding.
2. **Adaptive pickup**: WHEN Adaptive takes a request, the Host MUST publish a resumable workspace with its origin and
   evidence in the same change that retires the proposal.
3. **SDD pickup**: WHEN SDD takes a request, the command MUST convert the exact committed neutral proposal in place
   into a bound draft and preserve its body and supporting files.
4. **SDD depth**: WHEN SDD takes a request, the Host MUST start it at `proposal` depth.
5. **Refused SDD pickup**: IF the SDD continuation does not match, the formal workflow is unavailable, a competing
   activity branch exists, or the source differs from its commit, holds unsafe paths or pickup evidence, or lacks a
   complete neutral history, THEN the command MUST refuse before it changes the source.
6. **No fallback binding**: IF SDD pickup is refused, THEN the Host MUST NOT fall back to an unbound draft or a
   generic bind.
7. **Protected records**: IF a formal operation or cleanup other than SDD pickup targets a neutral, Adaptive or
   conflicting record, THEN it MUST leave that record unchanged: the operation refuses, cleanup skips it. Rewriting
   references in a live record is allowed.
8. **Standalone workspace**: WHERE a workspace takes no queued request, it MAY omit pickup evidence.

### Continuing or retrying

1. **Original task**: WHEN resuming or retrying, the Host MUST use the original task unchanged, even after the project
   default changed.
2. **Resume match**: WHEN resuming an `Active` or `Paused` workspace, the Host MUST first match its project, original
   task, source and assignments, and its checkpoint if one survives.
3. **Retry reuses**: WHEN a retry finds a published match on original ID, source revision, project and task, the Host
   MUST reuse that result once. For an edit, pause, resume, ending or disposition, the match is its published state
   and commit.
4. **Retry rebuilds**: WHEN a retry finds no published match and the source or the task's own workspace still owns the
   request, the Host MUST rebuild its own change from the observed tip.
5. **Competing claim**: IF another task holds the published claim, THEN the Host MUST report that owner and stop.
6. **Unknown outcome**: IF a retry can establish neither the source, a claim nor a published disposition, THEN the
   Host MUST preserve both candidates, report the gap and stop.
7. **Pause keeps the claim**: WHEN pausing, the Host MUST retain the workspace and its task.

### What moves with a request

1. **Request content**: WHEN moving or returning a request, the Host MUST carry its text, choices and remaining scope
   into the successor or its linked notes.
2. **Outgoing prerequisites**: WHEN moving or returning a request, the Host MUST carry its namespace and outgoing
   prerequisites and compare the resolved targets before publication.
3. **Incoming prerequisites**: WHEN moving, returning or deleting a request, the Host MUST apply the user's
   disposition of each live incoming prerequisite in the same change.
4. **Explicit waiver**: WHEN editing, moving, returning or deleting a request, the Host MUST remove a prerequisite
   only on the user's explicit waiver. Correcting a malformed reference is no removal.
5. **Projected graph**: WHEN moving or returning a request, the Host MUST validate the projected prerequisite graph
   across namespaces.
6. **Open feedback**: WHEN moving, returning or deleting a request, the Host MUST move its open feedback exactly once
   with IDs, observations and status intact, to the month-level backlog if there is no successor.
7. **Milestone membership**: The Host MUST count only proposals as milestone members. A workspace keeps its former
   placement as evidence.
8. **Placement on return**: WHEN returning a request, the Host MUST carry its priority and its milestone placement if
   still valid.
9. **Origin is history**: The origin fields of pickup evidence and the return links MUST NOT act as an alias, a live
   reference, a prerequisite, a replacement for one or proof of completion. Lookup of a former request follows them.
   The outcome and verification in the same file are completion evidence under
   `INV-request-ownership#completion-proof`.

### Ending an attempt

1. **Explicit return**: WHEN the user returns unfinished work, the Host MUST end the attempt as `returned` and keep
   it.
2. **One successor**: WHEN an attempt is returned, the Host MUST publish one fresh neutral request for the remaining
   scope, with a new ID and links in both directions.
3. **No reopening**: The Host MUST NOT reopen a returned or completed attempt. IF its outcome later proves wrong, THEN
   the follow-up MUST run as new work that links the attempt.
4. **Returned is inactive**: A returned attempt MUST NOT satisfy a prerequisite, be recommended or count as work in
   progress.
5. **Independent successor**: A queued successor MUST rank and count through its own metadata only.
6. **Retained outcome**: WHEN completing a workspace, the Host MUST retain the verified outcome and its evidence
   independently of the replaceable checkpoint.
7. **Unproven completion**: IF the outcome or its evidence is missing or inconclusive, THEN the Host MUST preserve the
   unfinished state and keep dependents blocked.
8. **Completion proof**: WHEN a completed transfer is checked as a prerequisite, the Host MUST verify its retained
   source, pickup evidence, outcome and verification file.
9. **Absence is no delivery**: Transfer, removal, deletion, former placement and an empty milestone MUST NOT count as
   delivery.
10. **Unchanged history**: Later operations MUST leave completed and returned attempts unchanged except for live
    feedback, determined separately on each snapshot they read.
11. **Reserved identities**: IDs and aliases of retained attempts MUST stay reserved in every namespace.
12. **Authorized disposition**: The Host MUST drop, split or replace a request only on the user's decision.
13. **Session reclassification**: WHEN the user decides at pickup that a formal draft (`status: draft`) is `session`
    work and it meets the conditions of `ADR-delivery-classification`, the Host MUST delete it in one base commit and
    do the work under a new slug. Any other draft keeps its route. Neutral requests, proposals in review or accepted
    and spec Units are excluded.

## States and events

`gap` marks a combination that no existing rule decides.

| State | A new task takes it | Its task resumes or retries | A second session of its task works on it | Pause | Return | Complete | Edit | Drop, split or replace |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `Queued` | `INV-request-ownership#fresh-task` → `Active` by `INV-request-ownership#adaptive-pickup` or `Draft` by `INV-request-ownership#sdd-pickup` | published edit: `INV-request-ownership#retry-reuses`; otherwise: `INV-request-ownership#retry-rebuilds` | cannot occur: no task has it | cannot occur: no task has it | cannot occur: no attempt exists | cannot occur: no attempt exists | `INV-request-ownership#unclaimed-before-change` → `Queued` | `INV-request-ownership#authorized-disposition` → `Disposed` |
| `Draft` | held by another task: `INV-request-ownership#competing-claim`; held by none: out of scope: Planning rules | resume: `INV-request-ownership#original-task`; retry: `INV-request-ownership#retry-reuses` | out of scope: SDD branch rules | cannot occur: `paused` exists for Adaptive only | `gap` | out of scope: completion follows handoff | out of scope: Planning rules | `INV-request-ownership#session-reclassification` → `Disposed`; otherwise out of scope: Planning rules |
| `Active` | `INV-request-ownership#competing-claim` | resume: `INV-request-ownership#resume-match` → `Active`; retry: `INV-request-ownership#retry-reuses` | `gap` | `INV-request-ownership#pause-keeps-the-claim` → `Paused` | `INV-request-ownership#explicit-return` → `Returned` | `INV-request-ownership#retained-outcome` → `Completed` | another task: `INV-request-ownership#competing-claim`; its own task: out of scope: `CAP-DLV-adaptive-development` | `gap` |
| `Paused` | `INV-request-ownership#competing-claim` | resume: `INV-request-ownership#resume-match` → `Active`; retry: `INV-request-ownership#retry-reuses` | `gap` | cannot occur: already paused | `INV-request-ownership#explicit-return` → `Returned` | `gap` | another task: `INV-request-ownership#competing-claim`; its own task: out of scope: `CAP-DLV-adaptive-development` | `gap` |
| `Completed` | refused: `INV-request-ownership#unchanged-history` | resume refused: `INV-request-ownership#no-reopening`; retry of the ending: `INV-request-ownership#retry-reuses` | refused: `INV-request-ownership#unchanged-history` | refused: `INV-request-ownership#no-reopening` | refused: `INV-request-ownership#no-reopening` | cannot occur: already completed | refused: `INV-request-ownership#unchanged-history` | refused: `INV-request-ownership#unchanged-history` |
| `Returned` | refused: `INV-request-ownership#unchanged-history`; take the successor | resume refused: `INV-request-ownership#no-reopening`; retry of the ending: `INV-request-ownership#retry-reuses` | refused: `INV-request-ownership#unchanged-history` | refused: `INV-request-ownership#no-reopening` | cannot occur: already returned | refused: `INV-request-ownership#no-reopening` | refused: `INV-request-ownership#unchanged-history` | refused: `INV-request-ownership#unchanged-history` |
| `Disposed` | cannot occur: no record to take | `INV-request-ownership#retry-reuses`: the published disposition stands | cannot occur: no attempt exists | cannot occur: no record exists | cannot occur: no record exists | cannot occur: no record exists | cannot occur: no record exists | cannot occur: no record exists |
| `Conflicting` | refused: `INV-request-ownership#conflicting-evidence` | refused: `INV-request-ownership#conflicting-evidence` | refused: `INV-request-ownership#conflicting-evidence` | refused: `INV-request-ownership#conflicting-evidence` | refused: `INV-request-ownership#conflicting-evidence` | refused: `INV-request-ownership#conflicting-evidence` | `gap` | refused: `INV-request-ownership#conflicting-evidence` |

Every published change also follows `INV-request-ownership#single-publication`. The gaps are:

- **Second session**: No rule says whether two sessions of the owning task may work at once, or how a running one learns of
  an ending before it resumes or publishes.
- **Return of a formal draft**: `INV-request-ownership#explicit-return` names no approach, but only an Adaptive
  workspace can be `returned`.
- **Finish while paused**: No rule says whether the task must resume first.
- **Drop of owned work**: The `adaptive-dev` skill ends a task only on completion or return, while the shared backlog
  instruction allows a drop without naming a state. No rule says whether the user must return the workspace first.
- **Repair of a conflict**: No rule says who may restore an owner, or from which evidence.

## Checks

| Level | Scope | Left out |
| --- | --- | --- |
| Collected | Rules gathered from their sources; the table reviewed by hand | Every rule: none was enumerated or model checked on this text |

`MAT-invariant-documents-evidence` reports an earlier search on other wording. It is no evidence for this text.
