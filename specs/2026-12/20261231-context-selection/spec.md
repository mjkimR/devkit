---
id: SPEC-context-selection
title: Manage multiple working contexts in one Host thread
summary: Let a Host group, inspect and close independent work without redirecting writes or losing decisions in SDD or Adaptive development.
status: in-progress
created: 2026-12-31
depends_on:
  - SPEC-agent-working-context
related_capabilities: [CAP-DIST-working-context]
related_usecases: [UC-route-development-intent]
workflow: sdd-spec-feature
---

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

- **US-1**. After losing my task, I want the next check and correction for my assignment before reconstructing evidence in `UC-route-development-intent`.
- **US-2**. As Host I want to inspect and retire one investigation while preserving its conclusions and other active assignments.

## 3. Non-Goals

**Scope Excluded**. No persistent selection, implicit write target, rename, pause state, shared assignment ledger,
automatic checkpoint, crash detector, hook dependency, session control or task selection by
`get-context`. Propagating changes between assignments and issuing reminders are separate work.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Recover before knowing the task

Given a distinct Codex thread bound to one assignment in this checkout,
When the agent runs bare refresh with no remembered input,
Then exit 0 with one reminder, current check and verification instruction, without any sibling data.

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

Given no eligible binding, including a verified collision,
When the caller requests its notes,
Then exit 2 with CONTEXT_UNVERIFIED and zero private values. Invalid storage fails with exit 2 before rendering.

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

Given three Host notes with two equal names across tasks,
When the Host inspects one by name and task, then retires that stopped assignment by version,
Then exit 0 with exactly two survivors and reject a delayed save with CONTEXT_STALE (exit 2).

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

Given a reminder alone in either approach,
When a caller attempts to checkpoint without active continuation evidence,
Then exit 2 with zero updates. Resume requires independent verification.

Read `ADR-task-approach` §4, `CAP-HARN-agent-guidance#interrupted-recovery`,
`global/intent/adaptive-delegation`, Priority and `CAP-DLV-adaptive-development#host-scratchpad`.
Repeat recovery and close for SDD Unit and session work and Adaptive with and without a workspace.
Change the project default. With only the retrieved hint, hold resume and writes. Restore original
evidence independently and verify approach, origin, scope and live ownership before continuing.
The reviewer still cannot checkpoint. With notes omitted, verify ordinary recovery and handoff,
even if another investigation is needed. No new task, Unit, workspace, gate, scratchpad access
or grant follows from binding, guidance loading, inspection or retirement.

## 5. Source feedback

`FB-confirmed-context-input-burden` covers reconstructing confirmation before the first useful read.

## 6. Privacy and assumptions

Trust a supported runtime to provide distinct thread identities and the Host to withdraw each grant
before reassignment. A shared session cannot distinguish actors. The same user can read private files
directly. Omit private transcripts and secrets. Bind early only with permission and a verified caller.
Where evidence is lost, request it and hold the work. Keep the ordinary handoff available throughout.
