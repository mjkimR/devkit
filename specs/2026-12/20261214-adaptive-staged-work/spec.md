---
id: SPEC-adaptive-staged-work
title: Staged large-work flow for adaptive development
summary: Adds kernel guidance for running large adaptive-dev work as a batch sequence of green batches with a whole-sequence review, an in-place In flight sequence pointer and an ignored Host scratchpad no command reads, keeping delivery ledger-free.
status: in-progress
created: 2026-12-14
related_capabilities:
  - CAP-DLV-adaptive-development
related_usecases:
  - UC-advance-an-idea
workflow: sdd-spec-feature
---

# [SPEC-adaptive-staged-work] Staged large-work flow for adaptive development

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-staged-work on 2026-12-14.
- **Preserved Materials**: `docs/materials/2026-12/20261214-adaptive-staged-work`
- Target Docs Blueprint: `PROP-adaptive-staged-work-target` (Living Spec targets for this plan and reconcile.md)
- Decision: `ADR-adaptive-batch-sequence`

Adaptive development verifies one batch of combined work: task boundaries, the task tier and the batch tier with
green batch landing (`CAP-DLV-adaptive-development#task-check-tier`, `CAP-DLV-adaptive-development#batch-check-tier`,
`CAP-DLV-adaptive-development#green-batch-landing`) and the current-context record for resume
(`CAP-DLV-adaptive-development#current-context-record`). It gives the Host no guidance for a goal too large for one
batch: how to decompose it into dependent batches, plan each batch before dispatch, carry what one batch settles into
the next and review the whole before the final landing. The Host decides that ad hoc, and the completeness of large
work varies with it.

SDD solves the same problem with task waves (`DESIGN-spec-wave-execution`), through a committed handoff journal in
`tasks.md`, first-parent replay and `devkit spec wave check`. Adaptive development is record-free and ledger-free
(`ADR-adaptive-kernel-recast`), so that procedure does not transfer. This spec borrows the concepts (dependency-ordered
parts, per-part combined checks, carrying settled interfaces and open issues forward) and adds guidance only: a batch
sequence of ordinary green batches, an in-place In flight pointer for resume and an ignored Host scratchpad that no
command reads.

The change modifies the goal of `UC-advance-an-idea` (a new extension for large goals and one for resuming a
sequence) and adds rules to `CAP-DLV-adaptive-development`.

## 2. User Stories

- **US-1**: As the Host of adaptive development, I want guidance for decomposing a goal too large for one batch into a
  dependency-ordered sequence of green batches with stated success outcomes, so that large work reaches its goal
  completely instead of by ad hoc splitting.
- **US-2**: As the Host, I want to carry what each landed batch settled and left open into the remaining plan and to
  have the last batch's review check the goal's success outcomes, so that the combined result is reviewed as a whole.
- **US-3**: As a Host resuming in a new agent context, I want the current-context record and Git alone to tell me
  where a sequence stands, so that resume never depends on untracked notes.
- **US-4**: As the Host, I want an agreed ignored place for my working notes that no command reads, so that notes help
  me without becoming a ledger.

## 3. Non-Goals

1. **Scope Excluded**: any new `devkit adaptive` command, flag, record format, current-context heading, check tier or
   kernel state; `CAP-DLV-adaptive-kernel` and the kernel command code stay unchanged.
2. **Scope Excluded**: an accumulating working branch with lighter intermediate checks; every batch of a sequence runs
   the unchanged batch tier and green landing.
3. **Scope Excluded**: SDD wave machinery: a handoff journal, first-parent replay, attempt statuses, declared red
   handoffs or a `wave check` equivalent.
4. **Scope Excluded**: automatic creation, validation or deletion of the scratchpad; the user removes it.
5. **Scope Excluded**: a size or count threshold that forces a sequence; the trigger is Host judgment on the stated
   signals.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The entry skill routes large and resumed sequences to one new reference

- **Given** the kernel bundle source under `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`
- **When** `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py` runs
- **Then** the set of `references/*.md` named in `skills/adaptive-dev/SKILL.md` equals the files in
  `references/` and includes `references/batch-sequence.md`, its naming line contains "when", and every bundle
  Markdown file is at most 12288 bytes and cites no document ID; the test exits `0`.

### [AC-02] The reference states when and how to run a batch sequence

- **Given** `skills/adaptive-dev/references/batch-sequence.md`
- **When** the kernel guidance test reads it
- **Then** one block states the two trigger signals (later work depends on what earlier work settles; the writers or
  diff exceed what one batch tier integrates and reviews well) and that work fitting one batch stays one batch; one
  block states decomposition into dependency-ordered batches with the goal's success outcomes; one block states that
  each batch is planned before its tasks are dispatched and lands through the unchanged batch tier and green landing
  before the next batch is planned.

### [AC-03] Settled interfaces and open issues carry forward

- **Given** the same reference
- **When** the kernel guidance test reads it
- **Then** one block states that after each landing the Host carries settled interfaces and open issues into the plan
  of the remaining batches and revises that plan, and that an open issue outliving its batch goes to
  "Open questions and limitations".

### [AC-04] The last batch's reviewer pass checks the success outcomes

- **Given** the same reference and `references/tiers.md`
- **When** the kernel guidance test reads them
- **Then** the reference states in one block that the last batch's `reviewer` pass checks each success outcome against
  the combined tree with the diff from the sequence base for orientation and changes the sequence did not make out of
  scope, and that an unmet outcome is repaired under green landing or goes to the user when it needs a goal change;
  `tiers.md` points to `references/batch-sequence.md` for the sequence base, and every phrase the existing tier tests
  pin still passes.

### [AC-05] One In flight sequence pointer makes resume depend only on current context and Git

- **Given** the reference, `references/current-context.md` and `templates/current-context.md`
- **When** the kernel guidance tests read them
- **Then** they state one In flight entry with the sequence goal, its base commit, the batches completed through the
  record's `Source:` commit, the remaining batches and the next batch, rewritten in place; the last batch's update
  drops it and any failure checkpoint or pause taken before that landing succeeds restores it; resume confirms from Git whether the recorded
  batch landed; the template's H2 headings still equal the kernel headings and the template contains no "ledger".

### [AC-06] The Host scratchpad is ignored, free-form and never authority

- **Given** the reference
- **When** the kernel guidance test reads it
- **Then** one block names `.devkit/transient/adaptive/run-XXXXXX/` created by `mktemp -d` after `git check-ignore`
  confirms the path ignored, never committed and never deleted automatically (the user removes it); one block states
  that no command reads it, it is never passed to a role as authority or used for resume, and it yields to current
  context and Git when they disagree.

### [AC-07] The kernel boundary and command surface are unchanged

- **Given** the change range from the handoff commit
- **When** `just test-affected` and `uv run devkit sync --check` run
- **Then** the kernel text-boundary test passes (no domain bundle or tool named), `git diff --stat` shows no change
  under `packages/devkit-adaptive/src/devkit_adaptive/features/`, every existing adaptive bundle test passes, and
  `uv run devkit sync --check` exits `0` after the projected copies are synced.

## 5. Planning Decisions

Carried from the proposal (`ADR-adaptive-batch-sequence` records the decision; historical Git
`c721764a92dd03fa93724189dc3b8f6380334897:docs/proposals/PROP-adaptive-staged-work/envelopes/` holds the scout and
challenger evidence):

- **D1** Each batch of a sequence lands as its own ordinary green batch through the unchanged batch tier.
- **D2** Trigger by Host judgment on two signals: dependency on what earlier work settles, or more writers or diff
  than one batch tier integrates and reviews well. Dependency alone does not force a sequence.
- **D3** One In flight entry, rewritten in place at each current-context update; the last batch's update drops it, a
  failure checkpoint after a failed landing restores it (refined in Development: any failure checkpoint or pause before
  that landing succeeds); carried open issues go to "Open questions and limitations";
  no new heading.
- **D4** The last batch's batch-tier `reviewer` pass checks the decomposition's success outcomes; no extra pass or
  landing.
- **D5** Scratchpad `mktemp -d .devkit/transient/adaptive/run-XXXXXX`, ignore confirmed first, free-form, never
  committed, never read by a command, never authority; no automatic deletion (by: user).
- **D6** A new kernel skill reference `references/batch-sequence.md`, additive rules in
  `CAP-DLV-adaptive-development`, nothing in `CAP-DLV-adaptive-kernel`.
- **D7** Term "batch sequence" (by: user); the glossary already defines "Stage" as a workflow stage.
