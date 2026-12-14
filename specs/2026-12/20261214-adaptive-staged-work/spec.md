---
id: SPEC-adaptive-staged-work
title: Staged large-work flow for adaptive development
summary: Adds a staged flow for large adaptive-dev work (decompose, plan, execute, review per stage) borrowing the spec wave concept without its procedure, with Host notes in an untracked .devkit/transient scratchpad no command reads, to raise overall result quality while keeping delivery ledger-free.
status: planned
created: 2026-12-14
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-adaptive-staged-work] Staged large-work flow for adaptive development

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-staged-work on 2026-12-14.
- **Preserved Materials**: `docs/materials/2026-12/20261214-adaptive-staged-work`
- Target Docs Blueprint: `PROP-adaptive-staged-work-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

Adaptive development already verifies one unit of combined work: task boundaries
(`CAP-DLV-adaptive-kernel#boundary-snapshot`, `#scope-overlap`), the task tier and the batch tier with green batch
landing (`CAP-DLV-adaptive-development#task-check-tier`, `#batch-check-tier`, `#green-batch-landing`) and the
current-context record for resume (`#current-context-record`). It gives the Host no guidance for work too large for one
batch: how to decompose it into dependent stages, plan each stage before dispatch, carry what one stage settles into
the next and review the whole before the final landing. The Host decides that ad hoc, and quality varies with it.

SDD solves the same problem with task waves (`DESIGN-spec-wave-execution`), but through a committed handoff journal in
`tasks.md`, first-parent replay and `devkit spec wave check`. Adaptive development is deliberately record-free and
ledger-free (`ADR-adaptive-kernel-recast`), so that procedure does not transfer.

Hypothesis: a guidance-only staged flow (decompose, plan, execute, review, per stage and once more over the whole),
with the Host's working plan and stage handoff notes in an untracked scratchpad under `.devkit/transient/` that no
command reads, raises the completeness of large adaptive work without adding a record, ledger or command. Durable facts
still land in `.devkit/adaptive-dev.md` at each batch, as today. `.devkit/transient/deep-research/run-*/` is an
existing precedent for a per-run transient scratchpad.

Borrowed from waves: dependency-ordered stages, per-stage combined checks, handoff of settled interfaces and open
issues to the next stage. Not borrowed: the tasks.md handoff journal and its grammar, first-parent replay and recovery,
the `wave check` command, attempt statuses and the declared red handoff.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Staged large-work flow for adaptive development so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Q1**: Does each stage land to the target as its own green batch (no rule change, guidance only), or do stages
  accumulate on a working branch with lighter intermediate checks and one final full batch tier (a change to
  `#batch-check-tier` and `#green-batch-landing`)?
- **Q2**: Scratchpad shape and lifetime: path (`.devkit/transient/adaptive/<run>/`), suggested contents (stage plan,
  per-stage handoff notes), who deletes it and when; it stays free-form and is never read or validated by a command.
- **Q3**: What triggers the staged flow (Host judgment versus a stated signal such as dependent interfaces or more
  writers than one batch can integrate), and how does the current-context record's In flight section point to an
  in-progress staged run without depending on the untracked file for recovery?
- **Q4**: Where the guidance lives: a new `adaptive-dev` skill reference or an extension of `references/tiers.md` and
  `references/delegation.md`, and which `CAP-DLV-adaptive-development` rules state the behavior.

### 3. Proposed Design & Impact

- Guidance in the `adaptive-dev` kernel skill: a new reference describing the batch sequence (decompose, then plan,
  execute and review per batch, a whole-sequence review in the last batch, the In flight pointer and the scratchpad
  convention), with one pointer line each in `SKILL.md`, `references/tiers.md`, `references/current-context.md` and
  the current-context template.
- `CAP-DLV-adaptive-development`: six additive rule drafts in `target-docs.md`; no current rule changes.
  `UC-advance-an-idea` gains extensions 3c and 5d and one scenario; the glossary gains the term.
- No new command, record format, heading, tier or kernel state; `CAP-DLV-adaptive-kernel` is unchanged.
- Kernel text stays domain-neutral (`CAP-DLV-adaptive-development#kernel-text-boundary`).
- Decision: `ADR-adaptive-batch-sequence`.

#### Planning decisions

Evidence: historical Git `c721764a92dd03fa93724189dc3b8f6380334897:docs/proposals/PROP-adaptive-staged-work/envelopes/scout-01.yaml` to `scout-03.yaml`; moonshot routing in
`docs/materials/2026-12/20261214-adaptive-staged-work/20261214-adaptive-staged-work-moonshot.md`.

- **D1 (Q1) Each stage lands as its own green batch** (by: Planning, ranked by the user's settled decisions: Host
  judgment over new gates, ledger-free delivery). A stage is an ordinary batch through the unchanged batch tier and
  green landing. An accumulating branch with lighter intermediate checks would add a second tier and defer
  cross-batch failures, and `ADR-adaptive-check-tiers` already rejects pre-declared red; no evidence shows partial
  green landings harmful (scout-01). The project's authorized landing route still decides the target.
- **D2 (Q3 trigger) Host judgment with stated signals**: later work depends on what earlier work settles, or the
  writers or diff exceed what one batch tier can integrate and review well. Dependency alone does not force a sequence:
  a batch already sequences dependent tasks. Work that fits one batch stays one batch, so small work gains no step.
- **D3 (Q3 resume) Sequence pointer in In flight**: one entry with the goal, sequence base commit, batches completed
  through the record's `Source:` commit, remaining batches and next batch, rewritten in place at each current-context
  update. The update runs before landing (batch tier step 4), so resume confirms from Git whether that batch landed;
  the last batch's update states that the sequence ends with its landing and drops the entry, and a failure checkpoint
  after a failed landing restores it (challenger-01 finding 1). Open issues that outlive their batch go to "Open
  questions and limitations" (finding 4). No new
  heading (the heading list is pinned by `devkit adaptive context check`, scout-03). Resume needs only current context
  and Git.
- **D4 Whole-sequence review in the last batch**: the decomposition writes the goal's success outcomes; the last
  batch's batch-tier `reviewer` pass checks each outcome against the combined tree, with the diff from the sequence
  base as orientation and changes the sequence did not make out of scope (challenger-01 finding 2), so no extra pass
  or landing is added. Unmet outcomes are repaired under green landing or, when they need a goal change, go to the
  user.
- **D5 (Q2 shape) Scratchpad**: one `mktemp -d .devkit/transient/adaptive/run-XXXXXX` directory per sequence, Git
  ignore confirmed before the first write (the deep-research and pilot-debrief convention, scout-02); free-form,
  suggested contents decomposition, success outcomes, per-batch plan and handoff notes; never committed, never read by
  a command, never authority for a role or resume. Lifetime (by: user, q2): no automatic deletion; the
  user removes the directory, as in both precedents (settles challenger-01 finding 3).
- **D6 (Q4) Placement**: a new kernel skill reference (the existing references each own one concern, and `tiers.md`
  and `delegation.md` stay within their pinned phrases), additive rules in `CAP-DLV-adaptive-development`, nothing in
  `CAP-DLV-adaptive-kernel`.
- **D7 Term**: "batch sequence" instead of "stage", which the glossary already defines as a workflow stage
  (scout-03); confirmed by the user (q1), with the reference `references/batch-sequence.md`.

#### Development notes

- `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py` pins the exact reference set and a
  12288-byte cap per bundle file; the new reference updates the set. `test_adaptive_dev_kernel.py` pins phrases in
  `references/current-context.md` and the template headings: add lines, reword none.

### 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept-plan` after Planning; handed off to a spec bundle on
  `dev-adaptive-staged-work`; the proposal is deleted there and its decisions become ADRs.
- On Rejection: one base commit deletes the proposal with the user's decision and reason in its message.

