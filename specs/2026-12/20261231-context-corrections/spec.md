---
id: SPEC-context-corrections
title: Keep delegated work aligned with user corrections
summary: Apply corrections to affected assignments and detect results produced under superseded instructions.
status: planned
created: 2026-12-31
depends_on:
  - SPEC-agent-working-context
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-context-corrections] Keep delegated work aligned with user corrections

## 1. Problem Statement & Motivation

Handed off from proposal PROP-context-corrections on 2026-12-31.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261231-context-corrections`
- Target Docs Blueprint: `PROP-context-corrections-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** When the user changes direction during delegated work, the Host and affected agents can recognize
which steps need another look. Unrelated work can continue, and an old result cannot silently override the correction.

### 1. Background & Hypothesis

A Host asks A to implement X and B to investigate an unrelated issue. The user replaces X with Y while A is
working. Even a faithful recovery of A's private notes could send A back to X. The same risk exists if A
finishes before compaction and reports afterward.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Keep delegated work aligned with user corrections so that system capabilities are extended.

## 3. Non-Goals

No shared ledger, automatic checkpoint, mandatory notes, interception of messages or commands, guaranteed
immediate cancellation, undo of completed effects, runtime control, new approval gate, identity discovery,
context selection, tags or compaction hook. No semantic freshness guarantee from a version or a timestamp.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Reach the first safe action without a prepared receipt

Start a Host, A implementing X and B checking an unrelated file. Disable hooks, then replace X with Y
while A is running. Without compaction observe the Host's first controllable action. Send A the scoped
change or hold affected dispatch and use when contact fails. Observe B complete its check. With delayed
delivery, reconcile A's intervening edit before using it. Repeat for a task-wide change and an unclear
one. Everyone affected must be covered, with only uncertain work pending clarification.

Repeat after context loss with no receipt, task ID in memory or prepared confirmation payload. Recover
the latest request from authorized conversation or handoff and the original continuation from that
handoff or active project record. A asks the Host to confirm or reissue its current brief. Use Git for
checkout and project and the observed thread for caller, never to infer a job. With verified evidence
use the available refresh route or the brief alone. Demonstrate A actually identifies Y and performs
its first authorized check. Withhold the handoff and access to notes too. Hold dependent actions and
request missing evidence. Supply the verified brief and replay to the useful check. A refusal alone
proves privacy only. A fresh brief can cost an extra exchange. No host delivery guarantee is assumed.
Read `global/intent/agent-runtime-ownership` and `global/intent/orchestration-purpose`, Priority and
Left open, `ADR-task-approach` §4 and `CAP-DIST-working-context#no-authority`.

Now let a reader miss the message and lose its receipt and assignment details. Save Y only in the
reader's corrected note. The Host can still verify the original task and authorization. Have it
supply the original continuation, request, assignment, role and scope from the bind handoff and
confirm the reader's current identity without disclosing Y.
The reader reconstructs the confirmation input from those facts, Git and its observed thread.
Require a successful confirmed refresh that supplies Y and the next check without a sibling marker.
Have the reader verify the recovered direction with the Host before acting. Remove that confirmation
and check the explicit route withholds private data. Reissue the verified brief and repeat the first
useful check, still without any reader write. If authority cannot be recovered, keep the action held.

### [AC-02] Correct only a confirmed live assignment

In a linked checkout bind a writer, then repeat with a reader. Lose the version. From the independently
confirmed assignment use Host preview and apply. Verify only the version is returned, no progress or
sibling data. Refresh as the delegate in text and JSON. Show Y, its rationale, completion and first
verification step in place of X. Recheck after a fresh writer update, even one claiming X is next,
and a second correction preserving a still-applicable constraint. Reject reader writes, attempts to
edit the Host direction by checkpoint, other Hosts, wrong task, caller, role, scope, request or checkout,
unsafe storage and incomplete changes. Check unchanged bytes on refusal and no private output.
Test uncorrected notes and correction without a Host note. Keep the exact delivery channel open.
Read `CAP-DIST-working-context#private-refresh`, `CAP-DIST-working-context#scoped-update`,
`CAP-DIST-working-context#correction` and `global/intent/deterministic-checks`, Priority.

### [AC-03] Race a late write and replace a delegate

Race the Host correction against A's checkpoint at one version. Require one success and one exit 2
`CONTEXT_STALE`. When progress wins, recheck the brief and newly observed version before applying Y.
When Y wins, the old checkpoint cannot restore X. Replay a delayed Host correction after a newer change,
retirement and label reuse. Verify a second assignment's concurrent write survives. Interrupt between
two affected assignments and verify the Host still holds unresolved work. Confirm a stopped A before
replacement. Verify same role and scope keep Y and the old generation cannot write.
Try replacing a corrected binding with a different brief and completion Z under the same role and
scope. Refuse an implicit override. Recheck Z against the user's
latest direction and supply the complete replacement correction. Verify only Z governs refresh.
Check an uncorrected binding still accepts a new brief normally. In a separate replay with narrower
access supply Y in a new approved brief and show no inherited private fields. Allow a reread and
retry after review. Read `ADR-devkit-local-concurrency` §4, `CAP-DIST-working-context#conditional-mutation`,
`CAP-DIST-working-context#retirement` and `SPEC-agent-working-context` §5, Assignment lifecycle.

### [AC-04] Recheck results even after the investigation ends

Let A report that a release is ready based on a passing local test and permission to publish. Retain
the conclusion, scope, source and assumptions, close the investigation and drop intermediate detail.
Withdraw publication permission. Recover as Host and then as a replacement. Before presenting a next
step flag readiness and downstream publication as blocked. Verify the unchanged test result against
its source and retain it. Deliver A's pre-change result after a successful refresh, once as an ordinary
unattributed message and once as a recorded return. Neither can authorize publication. Remove the
source and show only dependent claims need fresh evidence. Keep the reporting form open. Read
`global/intent/orchestration-purpose`, Priority and Examples, and `ADR-delegated-work-control` §4.

### [AC-05] Preserve the ordinary handoff

Replay the correction with notes disabled, inaccessible and forbidden by a read-only batch. Exercise
SDD Unit and session handoffs and Adaptive with and without a workspace. In a fresh checkout recover
Y, the affected conclusion and its next check from authorized sources. Flag missing local edits and
uncertain effects. Keep original task, checks, permissions and approval boundaries. Require no new
record, permanent investigation archive or Adaptive procedure. Verify sequence scratchpad isolation
and existing current-context triggers. Allow reinvestigation. Read `CAP-HARN-agent-guidance#durable-handoff`,
`CAP-DLV-adaptive-development#host-scratchpad`, `CAP-DLV-adaptive-development#current-context-record`
and `global/intent/adaptive-delegation`, Priority and Left open.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

**Can the Host reach A?** It can send a scoped brief where the agent host supports it. A message can
wait behind tool calls. Silence cannot prove that a pending effect stopped. Even with no channel,
the Host controls further dispatch, use of results and integration. Hold those uses until reconciled.

**Can a returning reader recover Y?** A reader cannot save it. At the inspected revision even an
authorized Host cannot revise a running child's brief. See `MAT-context-corrections-moonshot` for
the code trace and the missing-history case. Give the binding Host one explicit way to correct that
brief. The existing handoff still works without notes.

### 3. Proposed Design & Impact

#### Planning decisions

1. **Act on the correction when it arrives.** At the next opportunity the Host controls, compare the
   user's latest direction with the original briefs, active assignments and conclusions already in use.
   Notify each affected delegate of the change, reason, applicable scope and next check through its
   authorized channel. Where the channel is absent, delivery uncertain or scope unclear, hold the
   potentially affected work and resolve the gap. Continue independent work. A delegate receiving a
   change reconciles before its next affected step. Check actual files and external effects already
   in flight. A sent message or saved note establishes neither receipt nor cancellation.
2. **Make an optional note useful to the affected caller.** In the bound checkout let the authorized
   binding Host run `uv run devkit context correct [--preview]` on one live reader or writer assignment.
   This revises its brief under the existing version check. A preview only supplies the missing version.
   The Host can save its own latest direction, outstanding holds and next check by ordinary checkpoint.
   Keep a useful, current summary of all applicable constraints when a later correction supersedes part
   of an earlier one. Do not rely on atomicity across assignments. Track any partial delivery in the
   ordinary handoff or Host summary and reconcile before relying on an affected result.
3. **Separate the user's direction from progress.** Refresh presents the corrected assignment and
   required check even after later writer checkpoints. Treat progress as evidence to verify. A permission,
   role or scope change takes the existing stop and reassign path. If the binding Host is unavailable,
   use a verified handoff. A new actor gets no implicit control over a live assignment.
4. **Check the claim, including indirect dependencies.** For conclusions worth keeping, carry just their
   source, scope, material assumptions and unresolved check where the next actor may read them. Compare
   each affected claim with the latest instruction before presenting it as usable or relying on it.
   Reopen downstream conclusions when a premise changes. Hold or repeat only what cannot be verified.
   A report can arrive after refresh yet describe X. Check the work that produced it, even in an
   ordinary message without a report ID. No mandatory metadata or acknowledgment protocol.
5. **Keep both approaches usable without notes.** Reach the shared correction guidance from the normal
   SDD and Adaptive delegation paths even without context loss. Keep existing approvals, required checks,
   role permissions and read-only batch boundaries. The Adaptive Host chooses its method. Preserve only
   necessary decisions, outstanding uncertainty, ownership and accessible evidence in existing handoffs.
   Do not checkpoint Adaptive batch sequence content. Leave delegated discovery and brief-only roles
   within their original limits.

The user in this task chose lightweight temporary context and selective handoff. We accept one explicit
update per affected note and focused rechecks to preserve the latest decision. Keep this change in
`devkit_dist.features.project` and the development bundle. No new feature edge. See the target drafts
for the interface, owners and checks. Current task evidence and handoff authority always apply.

### 4. Lifecycle & Retirement Criteria

Run CLI races separately from Host scenarios. Record actual host, delivery opportunities, agent actions,
result use and effect checks with and without compaction. Mark scripted inputs, unavailable host evidence
and gaps explicitly. Never infer agent judgment from a passing command test. The Host owns the matched
baseline and completion comparison. Reuse the same long task, count missed corrections, forgotten work
and wrong resumptions, and report elapsed time and tokens including capture, review and cleanup for
completed comparable runs only. State ties or missing measurements. Preserve unresolved facts before
retiring disposable notes under existing authority.

