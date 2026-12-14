---
id: PADR-adaptive-batch-sequence
title: Run large adaptive work as a sequence of green batches
summary: For adaptive work too large for one batch, we run a dependency-ordered sequence of ordinary green batches with an In flight pointer and a whole-sequence review, to raise completeness ledger-free, accepting partial results on the target between batches.
proposal: PROP-adaptive-staged-work
# supersedes: [ADR-<slug>]   # write Supersedes in part `ADR-<slug>`: <the replaced clauses>. in Decision Outcome
status: draft
created_at: 2026-12-14
---

# [PADR-adaptive-batch-sequence] Run large adaptive work as a sequence of green batches

## 1. Context & Problem Statement

Adaptive development verifies one batch, the tasks that land together (`ADR-adaptive-check-tiers`), but gives the Host
no guidance for a goal too large for one batch: how to order the work, plan each part before dispatch, carry what one
part settles into the next and review the whole. SDD solves this with task waves, but through a committed handoff
journal, first-parent replay and `devkit spec wave check`, which the record-free, ledger-free kernel
(`ADR-adaptive-kernel-recast`) excludes. The Host's notes for such work also have no agreed place.

## 2. Decision Drivers

- Overall completeness of large adaptive work against its goal.
- Record-free, ledger-free delivery: no tracked per-change record, journal or command that reads Host notes.
- Host judgment over new procedures and gates where judgment suffices.
- Resume after context loss from committed state alone.
- Recurring cost: small work stays one batch with no added step.

## 3. Considered Options

- Keep ad hoc Host decisions: no cost, but the completeness gap the proposal targets remains.
- A sequence of ordinary green batches with a whole-sequence review and an In flight pointer (selected): guidance plus
  additive rules; no tier, command or record changes; partial results sit on the target between batches.
- Accumulate batches on a working branch with lighter intermediate checks and one full final tier: keeps the target
  free of partial work, but adds a second tier, defers cross-batch failures to the end, and needs the tier changes
  `ADR-adaptive-check-tiers` rejected for red handoffs.
- Port SDD waves (journal, replay, `wave check`): settled out by the user as procedure the approach does not keep.

## 4. Decision Outcome

Chosen: a sequence of ordinary green batches, because it raises completeness through decomposition, carry-forward
and a whole-sequence review while keeping every batch on the existing tiers and adding no record or command.

- The Host runs a goal too large for one batch as a dependency-ordered batch sequence, planning each batch before
  dispatch and landing each green before planning the next. → `CAP-DLV-adaptive-development` the **Batch sequence**
  draft (SHOULD).
- What a landed batch settles and leaves open revises the plan of the remaining batches.
  → `CAP-DLV-adaptive-development` the **Sequence handoff** draft (MUST).
- The last batch's reviewer pass checks the decomposition's success outcomes against the combined tree, oriented by
  the diff from the sequence base.
  → `CAP-DLV-adaptive-development` the **Whole-sequence review** draft (MUST).
- The current-context In flight section holds one in-place sequence pointer relative to the record's `Source:`
  commit, dropped by the last batch's update, so that resume needs only current context and Git. → `CAP-DLV-adaptive-development` the **Sequence pointer** draft (MUST).
- Host working notes live in an ignored directory under `.devkit/transient/adaptive/`, never committed and never
  deleted automatically.
  → `CAP-DLV-adaptive-development` the **Host scratchpad** draft (MUST).
- No command reads the scratchpad and it is never authority or a resume source.
  → `CAP-DLV-adaptive-development` the **Scratchpad non-authority** draft (MUST).
- Lighter intermediate tiers, a handoff journal, replay, attempt statuses and a sequence command are not adopted.

## 5. Consequences

- Negative: scratch directories accumulate under the ignored `.devkit/transient/adaptive/` until the user removes
  them, as with the deep-research and pilot-debrief precedents.
- Positive: large work gains an explicit decompose, plan, execute and review loop and a whole-work review with no new
  command, record or tier; each landing is a full green batch.
- Negative: partial results of a sequence sit on the target between batches; each batch pays the full batch tier.
- Risk: the In flight pointer could grow into a journal; the in-place rewrite and removal at the end bound it.
- Follow-up: if a project's landings of partial results prove harmful, a later decision may add an accumulating
  working-branch variant.

## 6. Confirmation

`CAP-DLV-adaptive-development` the **Batch sequence**, **Sequence handoff**, **Whole-sequence review**, **Sequence
pointer**, **Host scratchpad** and **Scratchpad non-authority** drafts; `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`
(reference set) and review of the kernel skill text.
