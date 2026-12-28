---
id: INV-request-ownership
title: Request Ownership
summary: "Which published record owns a backlog request, which task may work on it, and how the request is taken, changed, returned, completed or dropped."
area: delivery
status: active
created_at: 2026-12-26
---

# [INV-request-ownership] Request Ownership

## 1. Subject

A backlog request is work written down to be done later. These rules decide which record on the published integration
ref owns it and which task may work on it. The Host changes that owner for the user, and several sessions may try at once. Independent sessions can duplicate effort.

| State | What the published ref holds |
| --- | --- |
| `Queued` | A neutral proposal. No task has the request. |
| `Draft` | A proposal bound to SDD, adopted from a neutral request or created as a formal draft. No branch reserves it. |
| `Active` | An Adaptive workspace whose task is working. |
| `Paused` | An Adaptive workspace whose task is on hold. |
| `Completed` | An Adaptive workspace with a verified outcome. |
| `Returned` | An ended attempt. A fresh `Queued` successor holds the remaining scope, unless the user dropped the work. |
| `Disposed` | No record. The untaken request was dropped, split, replaced or done as a session. |
| `Conflicting` | Records that contradict each other or name no single owner. |

A prepared change that is not published is a candidate. A candidate is no state: the published one still applies.
A workspace started without a request follows the same rules from `Active` on.

Other documents own these neighbours:

- Planning, decomposition, acceptance, rejection and handoff of a formal draft: `CAP-DLV-proposal-planning`, `CAP-DLV-proposal-handoff`.
- Ranking of next work and milestone closure: `CAP-DLV-backlog-and-milestones`.
- Continuity of any Adaptive task, with or without a request: `CAP-DLV-adaptive-development`.
- Layout of the markers and of the pickup evidence: `CAP-DOCS-document-model#workspace-discrimination`,
  `DESIGN-proposal-handoff`.

## 2. Rules

### 2.1 Reading ownership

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
8. **Approved repair**: WHILE a record is conflicting, the Host MUST only read and report it and keep its dependents
   blocked. The Host proposes a repair with its evidence and MUST apply it only after the user's approval. If the
   evidence shows that an attempt ended, a repair MAY correct its links, identities and markers but MUST keep it ended.
9. **Disputed end**: IF the evidence leaves open whether an attempt ended, THEN the user MUST decide that from the
   evidence before a repair. Finding that it never ended is no reopening. An attempt whose successor was published
   MUST stay ended.

### 2.2 Waiting in the backlog

1. **Capture**: WHEN the user defers work that has no record yet, the Host MUST save the request and its rationale in
   a neutral proposal without selecting a task, a workflow or an estimate.
2. **Queue on decision**: The Host MUST leave an incidental idea as a note until the user decides to queue it.
3. **Immediate work**: WHEN work starts at once, the Host MAY omit both the request and the workspace.
4. **No expiry**: WHEN a request ages or its milestone closes, the Host MUST retain it until an authorized transfer or
   disposition.
5. **Unclaimed before change**: WHEN changing a neutral request, the Host MUST verify that the published record
   still identifies the same neutral request without a successor.
6. **Take before work**: WHILE a request is `Queued`, the Host MUST NOT work on it or complete it before it is taken.

### 2.3 Publishing a change

1. **Single publication**: WHEN a change alters the owner, the state or the text of a request, the Host MUST publish
   one validated change conditional on the observed integration tip or through equivalent serialized checks. New feedback
   needs no such condition. No draft transition requires a second ref for a claim.
2. **Provisional candidate**: WHILE a change is unpublished, the Host MUST treat it as provisional and start neither
   delivery nor Planning from it.
3. **No forced ref**: The Host MUST NOT force a ref.
4. **Other checkouts**: The Host MUST leave other checkouts untouched.
5. **Last valid owner**: IF a decision, reference, open follow-up or recovery fact lacks a verified durable
   destination, or a needed edit exceeds the Host's authority, THEN the Host MUST retain the last valid owner.
6. **Landing check**: WHEN landing work, the Host MUST check at the tip it merges onto that the attempt is still open,
   and repeat the check if the tip moves. IF the attempt has ended, THEN the Host MUST keep the work unlanded and
   report it. A merge without conflicts does not show that the attempt is open.
7. **Source comparison**: WHEN replacing, accepting or deleting a request, the writer MUST compare the affected
   source with what it read immediately before applying the change. For manual edits compare affected paths and
   contents. For rollback compare with the result the writer produced. On a mismatch preserve the newer work,
   report the change and reread before reconsidering. Unrelated requests do not participate. This local comparison
   leaves a race between the last check and the write.

### 2.4 Taking a request

1. **Fresh task**: WHEN taking a queued request, a returned attempt's successor included, the Host MUST resolve one
   fresh task from the current default or the explicit entry before binding.
2. **Adaptive pickup**: WHEN Adaptive takes a request, the Host MUST publish a resumable workspace with its origin and
   evidence in the same change that retires the proposal.
3. **SDD pickup**: WHEN SDD takes a request, the command MUST convert the exact committed neutral proposal in place
   into a bound draft and preserve its body and supporting files.
4. **SDD depth**: WHEN SDD takes a request, the Host MUST start it at `proposal` depth.
5. **Refused SDD pickup**: IF the SDD continuation does not match, the formal workflow is unavailable, or the source differs from its commit, holds unsafe paths or pickup evidence, or lacks a
   complete neutral history, THEN the command MUST refuse before it changes the source.
6. **No fallback binding**: IF SDD pickup is refused, THEN the Host MUST NOT fall back to an unbound draft or a
   generic bind.
7. **Protected records**: IF a formal operation or cleanup other than SDD pickup targets a neutral, Adaptive or
   conflicting record, THEN it MUST leave that record unchanged: the operation refuses, cleanup skips it. Rewriting
   references in a live record is allowed.
8. **Standalone workspace**: WHERE a workspace takes no queued request, it MAY omit pickup evidence.
9. **Draft state**: WHEN assessing a formal draft, the Host MUST use the proposal's recorded status independently
   of local or fetched branches. Adoption records its task without reserving the draft. Postponement keeps it a
   draft. Reject abandoned work. A draft MUST NOT return to `Queued`.
10. **Leftover branch**: WHEN encountering a plan branch without a corresponding published formal proposal or spec,
    the Host MUST report it and preserve it for explicit continuation or authorized cleanup. Its task may remove
    it after checking the integration and branch tips against the observed commits. Another or unknown task needs
    the user's approval and the same checks.

### 2.5 Continuing or retrying

1. **Original task**: WHEN resuming or retrying, the Host MUST use the original task unchanged, even after the project
   default changed.
2. **Resume match**: WHEN resuming an `Active` or `Paused` workspace, the Host MUST first match its project, original
   task, source and assignments, and its checkpoint if one survives.
3. **Retry reuses**: WHEN a retry finds its own change in the published history, the Host MUST reuse that result and
   MUST NOT apply the change again, even if later changes followed. The change is recognized by an identifier that
   survives rewritten commits, never by the commit hash alone. IF the retry has lost that identifier, THEN it MUST reuse
   only a pickup or a return whose published evidence proves that it is the task's own.
4. **Retry rebuilds**: WHEN a retry does not find its own change and the rules still allow it at the observed tip, the
   Host MUST rebuild it from that tip. A change counts as not found only if the retry knows its
   identifier and the complete history would show it. Otherwise the Host MUST NOT rebuild it; it reports and stops.
5. **Competing claim**: IF another task owns the Adaptive workspace, THEN the Host MUST report that owner and stop,
   except for a change under `INV-request-ownership#ordered-change`.
6. **Unknown outcome**: IF a retry can establish neither the source nor a published disposition, THEN the
   Host MUST preserve both candidates, report the gap and stop.
7. **Pause keeps the claim**: WHEN pausing, the Host MUST retain the workspace and its task.
8. **Reported refusal**: IF a retry neither reuses nor rebuilds its change, THEN the Host MUST report the published
   state, or that it cannot be read, and stop.
9. **Ordered change**: WHEN the user orders a pause, a return, a drop or a session reclassification in a session of
   another task, the Host MUST show the current owner and obtain one confirmation before it applies the change. Work,
   landing and completion stay with the owning task. Another task takes over Adaptive work only by a return and a
   fresh pickup.
10. **Resume before work**: WHILE a workspace is `Paused`, the Host MUST NOT work on it, land its work or complete it
    before a published resume. Local work is judged by the ref that the session last read, landing and completion by
    the integration tip.
11. **Sessions of one task**: Several sessions of the owning task MAY work at once.
    `INV-request-ownership#landing-check` decides whose work still counts.

### 2.6 What moves with a request

1. **Request content**: WHEN moving a request or returning it with a successor, the Host MUST carry its text, choices
   and remaining scope into the successor or its linked notes.
2. **Outgoing prerequisites**: WHEN moving a request or returning it with a successor, the Host MUST carry its
   namespace and outgoing prerequisites and compare the resolved targets before publication.
3. **Incoming prerequisites**: WHEN moving, returning or deleting a request, the Host MUST apply the user's
   disposition of each live incoming prerequisite in the same change.
4. **Explicit waiver**: WHEN editing, moving, returning or deleting a request, the Host MUST remove a prerequisite
   only on the user's explicit waiver. Correcting a malformed reference is no removal.
5. **Projected graph**: WHEN moving a request or returning it with a successor, the Host MUST validate the projected
   prerequisite graph across namespaces.
6. **Open feedback**: WHEN moving, returning or deleting a request, the Host MUST move its open feedback exactly once
   with IDs, observations and status intact, to the month-level backlog if there is no successor. Feedback that
   arrives after the record is gone goes there too.
7. **Milestone membership**: The Host MUST count a proposal as a member only when one milestone lists its exact
   anchor ID in `proposals`. Removing a proposal removes its entry in the same change. In-place adoption keeps the
   anchor and its membership. Git records former placement (`ADR-milestone-owned-membership`).
8. **Placement on return**: WHEN returning a request with a successor, the Host MUST carry its priority and restore
   still-valid placement by adding the successor ID to the milestone. Read the roadmap at the pickup source commit.
9. **Origin is history**: The origin fields of pickup evidence and the return links MUST NOT act as an alias, a live
   reference, a prerequisite, a replacement for one or proof of completion. Lookup of a former request follows them.
   The outcome and verification in the same file are completion evidence under
   `INV-request-ownership#completion-proof`.
10. **Fixed original**: WHILE a request is taken, the Host MUST leave the request text in the pickup evidence
    unchanged, apart from rewritten references. Its owning task records a change of scope in the workspace on the
    user's decision.

### 2.7 Ending an attempt

1. **Explicit return**: The Host MUST return unfinished work only on the user's decision. It ends the attempt as
   `returned` and keeps it.
2. **One successor**: WHEN an attempt is returned and the user has not dropped the work, the Host MUST publish one
   fresh neutral request for the remaining scope, with a new ID and links in both directions.
3. **No reopening**: The Host MUST NOT reopen a returned or completed attempt. IF its outcome later proves wrong, THEN
   the follow-up MUST run as new work that links the attempt.
4. **Returned is inactive**: A returned attempt MUST NOT satisfy a prerequisite, be recommended or count as work in
   progress. Its own prerequisites are no longer live.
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
    feedback and an approved repair, determined separately on each snapshot they read.
11. **Reserved identities**: IDs and aliases of retained attempts MUST stay reserved in every namespace.
12. **Authorized disposition**: The Host MUST drop, split or replace a request only on the user's decision. A split or
    replacement applies to an untaken request.
13. **Session reclassification**: WHEN the user decides at pickup that a formal draft (`status: draft`) is `session`
    work and it meets the conditions of `ADR-delivery-classification`, the Host MUST delete it in one base commit and
    do the work under a new slug. Reclassification alone authorizes no branch removal.
    Any other draft keeps its route. Neutral requests, proposals in review or accepted and spec Units are excluded.
14. **Drop of taken work**: WHEN the user drops taken Adaptive work, the Host MUST end the attempt as `returned`,
    record the reason and publish no successor.
15. **Ways out**: Taken Adaptive work stops only by pause, completion, return or drop. A deferral without a return is
    a pause. A split or a replacement first needs a return or a drop. Doing the work as a session first needs a drop.

## 3. Model

`INV-request-ownership/model/` holds the TLA+ model of these rules, and its `model.toml` names the rules that the model
represents and those it does not. `Decisions.tla` gives each combination of state and event an outcome, so this document
keeps no such table. `Ownership.tla` lets sessions with independent snapshots prepare, publish, lose an acknowledgment, stop and
retry. `ADR-request-ownership-cases` records why the open cases are decided as they are, and `MAT-invariant-model-trial`
what the model showed and cannot show.
