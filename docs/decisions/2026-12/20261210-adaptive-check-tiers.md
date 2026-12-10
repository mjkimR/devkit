---
id: ADR-adaptive-check-tiers
title: Tier adaptive verification by task, batch, gate and landing
summary: For adaptive orchestration of many tasks, we run deterministic checks per task and the complete suite, combined review and document step once per batch, landing green batches or user-authorized base failures, to keep fan-in cheap, accepting later cross-task detection.
proposal: SPEC-adaptive-orchestration-kernel
status: accepted
created_at: 2026-12-10
---

# [ADR-adaptive-check-tiers] Tier adaptive verification by task, batch, gate and landing

## 1. Context & Problem Statement

An adaptive Host runs many tasks at once. Running the complete suite, end-to-end tests and an independent review per
returned task makes fan-in serial and slow; deferring every check to the end lets scope and lint defects pile up and
lets an out-of-boundary change reach the combined tree. `CAP-DLV-adaptive-development#truthful-verification` says how
to report a check, not which check runs when. g-producer already runs slice, wave and checkpoint tiers, and SDD
decided the same split in `ADR-wave-check-tiers`, whose declared-red ledger lives in `tasks.md`, a record adaptive
development does not keep.

## 2. Decision Drivers

- Fan-in cost proportional to the task, not the repository.
- The same guarantee at landing as a full run per task.
- Record-free: no expected-failure ledger.
- Domain bundles add checks to a tier without editing kernel text.

## 3. Considered Options

- Run everything per task: safe, serial and slow.
- Defer every check to the end of the session: fast fan-in, but scope and lint defects reach the combined tree.
- Tier checks by task, batch, gate and landing, landing green batches, or a batch whose only failure reproduces on its base when the user authorizes it (selected).
- Also admit pre-declared red handoffs as SDD does: needs an expected-failure ledger the approach does not keep; a user-authorized base failure recorded in current context is no such ledger.

## 4. Decision Outcome

Chosen: four tiers with green landing, because it keeps per-task fan-in cheap and lands with the full guarantee; the one exception is a failure the batch did not cause.

- Each returned task passes the boundary audit, the task-tier checks whose paths match its changes and the rules check
  on changed documents before it joins the batch. → `CAP-DLV-adaptive-development` the **Task check tier** draft (MUST).
- Once per batch, on the combined tree and before landing, the Host runs the project's complete verification, the
  batch-tier checks and one independent review of the combined diff, then the document step and the current-context
  update, then the document checks and the current-context check.
  → `CAP-DLV-adaptive-development` the **Batch check tier** draft (MUST).
- A batch lands only when its batch tier passes; a failure becomes a bounded repair task scoped to the failure under a
  new boundary snapshot and a rerun of the batch tier from its first step (only the document checks and the
  current-context check for a repair confined to documents or the record); a failure that also reproduces on the batch base lands only
  when the user authorizes it, recorded in current context. → `CAP-DLV-adaptive-development` the **Green batch landing** draft (MUST).
- Named gates run on demand, never per task. → `CAP-DLV-adaptive-development` the **Named gates** draft (MUST).
- After landing, the existing post-landing verification applies (`ADR-post-merge-verification`).
- A batch is the set of tasks that land together; its size is the Host's judgment.

## 5. Consequences

- Positive: per-task fan-in is a boundary audit plus scoped checks; the complete suite runs once per batch.
- Negative: a cross-task failure surfaces at batch end, where repair costs one more batch-tier run.
- Follow-up: none.

## 6. Confirmation

Bundle guidance tests pin the tier wording in the entry's references; restating rules as traced above.
