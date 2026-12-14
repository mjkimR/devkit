---
id: PROP-adaptive-staged-work
title: Staged large-work flow for adaptive development
summary: Adds a staged flow for large adaptive-dev work (decompose, plan, execute, review per stage) borrowing the spec wave concept without its procedure, with Host notes in an untracked .devkit/transient scratchpad no command reads, to raise overall result quality while keeping delivery ledger-free.
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-14
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/delivery/
    - packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-adaptive-staged-work] Staged large-work flow for adaptive development

## 1. Background & Hypothesis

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

## 2. Technical Spike Questions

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

## 3. Proposed Design & Impact

- Guidance in the `adaptive-dev` kernel skill: a staged-work reference describing decompose, plan, execute and review
  per stage, a final whole-work review, and the scratchpad convention.
- `CAP-DLV-adaptive-development`: rules for the staged flow and the scratchpad's non-authority (no command reads it;
  recovery relies on the current-context record and Git).
- No new command, record format or kernel state; `CAP-DLV-adaptive-kernel` is unchanged unless Q1 picks tier changes.
- Kernel text stays domain-neutral (`#kernel-text-boundary`).

## 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept-plan` after Planning; handed off to a spec bundle on
  `dev-adaptive-staged-work`; the proposal is deleted there and its decisions become ADRs.
- On Rejection: one base commit deletes the proposal with the user's decision and reason in its message.
