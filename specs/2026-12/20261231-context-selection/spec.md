---
id: SPEC-context-selection
title: Manage multiple working contexts in one Host thread
summary: Let a Host group, inspect and close independent work without redirecting writes or losing decisions in SDD or Adaptive development.
status: planned
created: 2026-12-31
depends_on:
  - SPEC-agent-working-context
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-context-selection] Manage multiple working contexts in one Host thread

## 1. Problem Statement & Motivation

Handed off from proposal PROP-context-selection on 2026-12-31.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261231-context-selection`
- Target Docs Blueprint: `PROP-context-selection-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** A Host can distinguish concurrent work after compaction and close finished work without losing
decisions that still apply. This should work for a short Adaptive investigation as well as a formal SDD Unit.

### 1. Background & Hypothesis

A Host can forget the task as well as the correction that replaced “stage the edit” with “inspect the
unstaged diff”. Git can locate the checkout. It cannot reconstruct the conversation.
`SPEC-agent-working-context` §4 AC-02/03 shipped a confirmed read. Even in a distinct Codex thread,
bare refresh currently exits 2. `MAT-context-selection-evidence` records the limits of the Host's probes.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Manage multiple working contexts in one Host thread so that system capabilities are extended.

## 3. Non-Goals

No persistent selection, implicit write target, rename, pause state, shared assignment ledger,
automatic checkpoint, crash detector, hook dependency, session control or task selection by
`get-context`. Propagating changes between assignments and issuing reminders are separate work.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Recover before knowing the task

Read the recovery requirement from the user in this task in §3 and `global/intent/orchestration-purpose`, Priority.
Bind a Host, writer in a linked checkout and read-only reviewer early. Save distinct next checks
and a correction in each writable note. Give the reader its current check in the brief.
After loss, leave only the checkout, normal host environment and installed guidance. Give no
evaluator hint, argument, stdin, receipt, name, task, scope, handoff or prepared file.
Run `uv run devkit context refresh` as each actor. Require exit 0 and the caller's latest check
and applicable correction on the first read, with no sibling field or obsolete action.
Repeat without compaction and with stdin held open. Verify identical files, workflow and selection.
Measure setup and verification even if slower. Presentation remains open.

### [AC-02] Withhold uncertain reads

Read `global/intent/agent-runtime-ownership`, Priority and Ask first, and
`CAP-DIST-working-context#ambiguous-lookup`. Test missing, shared, conflicting and mismatched
identities, including a shared Claude session without a distinct thread, a same-name clone,
another linked tree with inherited Git overrides, an unbound or former caller, and a prior confirmed-only note. Exit 2 with `CONTEXT_UNVERIFIED` and no candidate data,
including counts or tags. Reject unsafe or malformed storage without partial output.
Check both output streams and formats. Bind the Host first, then have a child report that same
ID in that checkout. Before allowing any child lookup, record the verified collision. Both bare
reads and an attempted confirmed read using the known shared ID must now refuse. Verify unrelated callers, other worktrees, contents and versions are unchanged.
Malformed, unauthorized, stale or duplicate attempts must leave native access unchanged. Test an
ordinary second Host note too. Reissue the brief where no distinct identity exists.
With independent evidence and a distinct caller, verify `refresh --confirm` still works.
The extra exchange is acceptable on unsupported routes. No runtime adapter is required.

### [AC-03] Inspect and retire concurrent work

Read `ADR-devkit-local-concurrency` §4 and `global/intent/local-concurrency`, Priority.
Bind navigation and search in one task and another search in a second task. Exercise a duplicate
bind race, tag filter, ambiguous and qualified inspection. Verify all pending decisions appear
on bare refresh. Inspect search, checkpoint navigation and verify only navigation advances.
Omit the target and expect refusal. Hold close with a running child. Stop, transfer and interrupt
after one retirement. Verify the parent retains the finding and evidence. Race preview with save.
From the running Host preview and retire search, then checkpoint navigation. Repeat as a delegate
claiming its own stop and require refusal.
After retirement, replacement and name reuse, attempt delayed Host and child writes with old pairs.
Expect `CONTEXT_STALE` on stale mutations and unchanged survivors, even with one remaining note.
A reread may be needed. Lock granularity stays open.

### [AC-04] Require independent evidence to act

Read `ADR-task-approach` §4, `CAP-HARN-agent-guidance#interrupted-recovery`,
`global/intent/adaptive-delegation`, Priority and `CAP-DLV-adaptive-development#host-scratchpad`.
Repeat recovery and close for SDD Unit and session work and Adaptive with and without a workspace.
Change the project default. With only the retrieved hint, hold resume and writes. Restore original
evidence independently and verify approach, origin, scope and live ownership before continuing.
The reviewer still cannot checkpoint. With notes omitted, verify ordinary recovery and handoff,
even if another investigation is needed. No new task, Unit, workspace, gate, scratchpad access
or grant follows from binding, guidance loading, inspection or retirement.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### Source feedback

`FB-confirmed-context-input-burden` covers reconstructing confirmation before the first useful read.

### 2. Technical Spike Questions

- **What survives compaction?** The supported caller still has a checkout and its native thread.
  Let those locate explicitly bound notes. Require independent evidence before acting.
- **What survives close?** The Host transfers applicable conclusions before retiring individual
  assignments. Recovery can inspect the parent even when cleanup stopped halfway.

### 3. Proposed Design & Impact

#### Planning decisions

1. **Bind once.** Use ordinary `uv run devkit context bind` early in the assigned checkout with
   active task evidence and the existing authorized brief. Verify the Host's shell ID. For a child
   use the distinct native ID returned by spawn when it identifies that child's shell, otherwise
   obtain it from the child's early handoff. Check against the Host and siblings. Never guess.
   Keep a brief alone when the identity, read grant or permission to bind is absent.
   No separate opt-in, launcher, hook or per-refresh receipt is needed for a new supported binding.
2. **Read before reconstructing the task.** After loss, load common development guidance and run
   `uv run devkit context refresh` from the checkout. This works before the caller knows which
   approach to reload. Match the canonical Git common directory and checkout root to active notes
   for the observed Codex thread. Show the latest saved correction and next check immediately.
   Label the result as a reminder requiring verification. Use its references to locate the original
   evidence, then reload the applicable approach and role guidance and verify before acting.
   A delegate checks with the Host. A Host checks the live request against original conversation,
   task evidence and available handoff or project records. If none survive, request confirmation
   and hold the work. Repeating intake, a note alone or a branch cannot fill that gap.
3. **Keep one source of truth.** Extend `WorkingContext.execute` and `ContextStore` in the project
   feature. Discover from current private records, validating location, schema, file key and binding
   before rendering. No second index. Reads create nothing. Serialize competing binds and replacements
   where they could create conflicting caller mappings or duplicate names. Keep atomic per-slot
   changes and complete old-or-new reads. A read after retirement sees no retired record.
   Existing notes without the new binding semantics stay confirmed-only. Preserve their data and
   support verified replacement. Never fall back from failed explicit confirmation to a native read.
4. **Distinguish work.** Keep the main Host assignment `host`. Allow other Host assignments with
   separate keys and task-local names such as `search` and `navigation`. Offer Unit or workspace
   labels where available. Optional tags belong to the binding. A Host thread may have many of its
   own notes. A child has one private assignment in the checkout. Reject competing child bindings,
   mixed roles or conflicting task evidence. Use a fresh thread or retire before reassignment.
   Within this single-user model the native thread owns its active reads until explicit withdrawal.
   Undetectable reuse of identical environment values cannot be authenticated by the CLI.
5. **Handle reported sharing.** If two actors actually report one ID in a checkout, withhold the
   child's read grant. If the ID already has access there, the authorized Host reports the collision
   explicitly through bind. After verifying the Host, active task and matching local binding,
   disable native reads for the ID in that checkout while its bindings remain. One local refusal
   marker suffices. Preserve contents and versions. Never infer sharing from retries or multiple
   Host slots. If the report fails, stop using that route. Use a handoff until the caller is distinct.
   Restore native access by verified replacement onto a fresh thread. Remove the hold with the last
   affected binding under the same serialization as bind. Keep no history or global registry.
6. **Inspect without selecting.** Bare refresh groups the caller's notes by original task. Give
   one concise row per context with name, task and assignment references, tags, applicable correction,
   next action, pending decisions and outstanding work. Use the brief for a new or read-only
   assignment. Keep long progress and links out of the overview. Use `refresh --tag research` to filter, `refresh search`
   to inspect, and `--task-id` to disambiguate equal names using the overview. Keep filters inside
   the caller's readable set. Require one match for detail. Keep links opt-in. Never resolve
   ambiguity using the last viewed or only remaining note.
7. **Save and close explicitly.** Checkpoint still takes the confirmed task, assignment and caller
   fields plus generation and revision. To close search, stop its delegated work and check authorized
   reports. Preserve applicable decisions and findings, source assignment and version, scope,
   rationale, open checks and evidence links in the parent's checkpoint or ordinary handoff.
   Reread the destination. Keep the note open while evidence is missing or work on that assignment continues.
   Retire stopped children individually, then the search note, using `context retire` with the
   checked version or its existing preview first. The Host tracks related assignments in its own
   outstanding work. For a Host retiring its own slot, `stopped: true` means activity on that
   assignment has ceased. The thread can continue navigation. Verify the stored Host role and
   matching owner and caller at preview and apply, regardless of the key. A delegate cannot attest
   to its own stop. Transfer and stop are Host checks. The command checks explicit evidence and
   the version under lock. On conflict, reassess the new facts before retrying. After interruption,
   compare retained sources with each remaining binding before continuing. Never bulk-delete by tag.

This deliberately revises `CAP-DIST-working-context#independent-proof` for reading and clarifies
`CAP-DIST-working-context#recovery-preview` for Host retirement.
`CAP-DIST-working-context#no-authority` remains in force. The user's zero-input recovery requirement
rules out prefilling only the local fields. See `MAT-context-selection-evidence` for alternatives.

### 4. Lifecycle & Retirement Criteria

Keep current refusal behavior until the change lands. Demonstrate a real supported Codex Host and
child read with hooks off. Record role, version, first command, supplied inputs and disclosure for
manual and automatic compaction separately. Mark untested combinations explicitly. An unsupported
host remains usable by handoff. A refusal proves only the negative case.

