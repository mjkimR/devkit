---
id: SPEC-execution-size-xl-screening
title: Advisory execution-size estimates without size gates
summary: Estimate execution size from independent implementation bundles and dependency waves as an advisory label anyone may revise. Remove every size-driven gate; keep recorded split decisions and Backlog screening for independent goals.
status: in-progress
created: 2026-12-07
depends_on:
  - SPEC-spec-wave-execution
decomposed_from: PROP-intra-spec-wave-orchestration
related_capabilities:
  - CAP-DLV-proposal-planning
  - CAP-DLV-delivery-workflows
  - CAP-DLV-delivery-roles
  - CAP-HARN-agent-guidance
related_usecases:
  - UC-plan-and-hand-off-a-proposal
  - UC-route-development-intent
workflow: sdd-spec-feature
---

# [SPEC-execution-size-xl-screening] Advisory execution-size estimates without size gates

## 1. Problem Statement & Motivation

Handed off from proposal PROP-execution-size-xl-screening on 2026-12-07.
- **Preserved Materials**: `docs/materials/2026-12/20261207-execution-size-xl-screening`
- Target Docs Blueprint: `PROP-execution-size-xl-screening-target` (Living Spec targets for this plan and reconcile.md)
- Decision: `ADR-execution-size-screening`

A four-stage migration can have one useful end state and one rollback boundary. Today an `XL` label blocks that
migration at the `sdd-proposal` intent exit, at the `plan-` attach and at direct acceptance, even when dividing it
would duplicate a contract or expose an unsafe intermediate state. `size` is a rough estimate of the overall work,
and no size gate protects against a concrete failure with a meaningful consequence (`MAT-size-restriction-inventory`).
The direct-path refusal also contradicts `ADR-proposal-acceptance`, which rejected a size limit.

This spec makes `size` an advisory bundle/wave estimate that no lifecycle step reads, removes every size-driven code
gate and the guidance that routes by size, and keeps the recorded split decision `needs_decompose: true` with all of
its refusals. Splitting rests on the Host's Backlog screen for mixed task kinds or separately shippable goals and on
the user's decision. Backlog drafting and decomposition gain two wording requirements from the source feedback.

## 2. User Stories

- **US-1**: As the Host, I want an `XL` or mis-typed `size` to start Planning, attach and pass direct acceptance like
  any other draft, so that a cohesive large change goes through one ordinary Planning and one rollback boundary.
- **US-2**: As the Host or a planning worker, I want to revise a size estimate on my own judgment, and as an
  orchestrator I want to continue when the verified task graph outgrows it, so that an estimate never holds work.
- **US-3**: As the user, I want a recorded split decision (`needs_decompose: true`) to keep blocking Planning,
  acceptance and handoff, so that a proposal I decided to split never becomes a spec for the wrong unit.
- **US-4**: As the Host consulting the `decomposer`, I want each design item of the parent owned by exactly one
  child and each head-pinned claim to cite its source, so that children neither duplicate work nor carry unverified
  premises silently.

This changes the goals of `UC-plan-and-hand-off-a-proposal` (an `XL` draft is planned normally) and
`UC-route-development-intent` (decomposition is decided by the screen, not by size).

## 3. Non-Goals

1. **Scope Excluded**: any new gate, frontmatter field, reason code or workflow extension point; the dropped
   `decomposition_screen` field and Unified XL packet stay dropped.
2. **Scope Excluded**: a fourth-wave checkpoint, a late-XL hold or any Development check keyed to the estimate.
3. **Scope Excluded**: changes to the `needs_decompose` refusals at attach, plain and composed plan-accept, plain and
   composed handoff and direct acceptance.
4. **Scope Excluded**: task-graph syntax, validation, wave records and recovery, owned by `SPEC-spec-wave-execution`
   and consumed unchanged (`packages/devkit-spec/src/devkit_spec/features/worker/` is not edited).
5. **Scope Excluded**: review fan-out, owned by `SPEC-parallel-review-fanout`.
6. **Scope Excluded**: devkit-agt's workflow engine (`packages/devkit/src/devkit_agt/features/workflow/`); only the
   `sdd-proposal` definition's exit list changes.
7. **Scope Excluded**: spec-next ordering by size, the scaffolded default `size: M`, the target-docs recommendation
   for `M`/`L`, and descriptive size display in devkit-viewer; they block nothing.
8. **Scope Excluded**: editing `ADR-proposal-acceptance` or any other existing ADR; removing the direct-path refusal
   restores its "No size limit applies" clause.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] An XL or malformed size passes the Planning entry
- **Given** a bound `sdd-proposal` draft whose `size` is `XL`, `xl` or `3`, under `plan-intent` `ask` or `auto`
- **When** `devkit workflow next --unit docs/proposals/PROP-<slug>` runs
- **Then** it exits `0`, prints `[DONE: intent-proposal`, prints no `frontmatter(proposal.md size` check, and the
  `sdd-proposal` definition's `intent-proposal` exit is exactly `[anchor-exists]`

### [AC-02] Direct acceptance and repair ignore size
- **Given** an otherwise eligible draft on the base checkout whose `size` is `XL`
- **When** `devkit spec proposal accept <slug> --by user --direct --check --note x --format json` runs
- **Then** it exits `0` with `eligible: true`, and no `pending` item contains `size:`

### [AC-03] A Planning attach ignores size
- **Given** a `plan-<slug>` tip whose draft proposal carries `size: XL` or `size: xl` and no `needs_decompose: true`
- **When** the `devkit.attach_check` extension evaluates the attach
- **Then** it returns no reason, exactly as for `size: L` or `size: S`

### [AC-04] Recorded split decisions keep every refusal
- **Given** a proposal carrying `needs_decompose: true` together with `size: XL`
- **When** a `plan-` attach check, a direct acceptance check or a composed handoff evaluates it
- **Then** the attach returns a reason naming `needs_decompose`; the direct check exits `1` with a `pending` item
  `needs_decompose: true (Backlog splits it first)` and no item containing `size:`; the composed handoff raises
  `SPEC_HANDOFF_NOT_READY` naming `needs_decompose`; the plain handoff refusal `SPEC_PROPOSAL_NEEDS_DECOMPOSE` keeps
  its existing test; and the composed plan-accept condition `needs_decompose: true (Backlog splits it first)` in
  `native_plan_accept.py` is unchanged by this spec's diff

### [AC-05] A Planning return marked for decomposition reaches collect-feedback
- **Given** a bound proposal returned by Planning with `status: draft`, `needs_decompose: true` and `size: XL`, and no
  feedback envelope
- **When** `devkit workflow next --unit docs/proposals/PROP-<slug>` runs
- **Then** it exits `0`, prints `[DONE: intent-proposal` and `[STAGE: collect-feedback `

### [AC-06] The size predicate is gone
- **Given** the devkit-spec source tree after the change
- **When** `rg -n "size_blocker|ALLOWED_SIZES|DECOMPOSE_EXITS|\bSIZES\b" packages/devkit-spec/src` runs
- **Then** it reports 0 matches

### [AC-07] Bundle guidance routes nothing by size
- **Given** the spec bundle sources after the change
- **When** the bundle guidance tests read them
- **Then** `skills/spec-next/references/next-work.md` eligibility names `needs_decompose` and no size condition while
  keeping the size ordering `S/M/L/XL`; `skills/spec/references/planning.md` step 1 returns a proposal only when it
  must be split or carries `needs_decompose: true`, with no size trigger; `skills/spec/references/backlog.md` has no
  "XL size gate" section, states the advisory estimate with the four bundle/wave bands and the Backlog screen
  (including the legacy `XL` label before Planning, direct acceptance or session reclassification), and its session
  reclassification names no `size`; the `sdd-proposal` workflow, the `spec` skill route, the proposals catalog, the
  delegate payload, the proposal template and the scaffolded `proposal.md` contain no "decompose first" or "decompose
  before Planning" size reading

### [AC-08] The decomposer splits by goals and owns each design item once
- **Given** `subagents/decomposer.md` after the change
- **When** the role contract tests read it
- **Then** step 3 splits by independent goals or task kinds and never to reach a size, assigns each design item of
  the parent to exactly one child with every other touching child naming it as a Non-Goal citing the owning child,
  and carries the parent's evidence pointers to each child; the Return allows any `size` per child and contains no
  "below `size: XL`"

### [AC-09] Backlog claims cite their source
- **Given** `skills/spec/references/backlog.md` after the change
- **When** the bundle guidance tests read it
- **Then** it states that a draft, milestone exit item or decomposer child stating a count or a claim about existing
  code or guidance cites its source (`path:line` or the count method) or marks it unverified, and that Planning's
  first-turn recheck remains the verification

### [AC-10] Living Spec states the advisory estimate
- **Given** the six target documents of `PROP-execution-size-xl-screening-target`
- **When** `uv run devkit rules check --ci --base <diff base>` runs after `spec-sync`
- **Then** it reports no violation; `CAP-DLV-proposal-planning` holds a rule **Advisory execution estimate**, and rules
  **Backlog changes only a draft not in Planning** and **One writer of an acceptance** keep their names without the
  size predicate; `CAP-DLV-delivery-workflows` holds a rule **An estimate never gates Development** after rule 25 and
  no size clause in §4.2 or §4.7; and no target document describes size as a Planning, attach, acceptance or
  reclassification condition

## 5. Assumptions

- The composed plan-accept `needs_decompose` refusal is verified by an unchanged diff, not a new test: its
  integration-level coverage is the e2e suite, outside this spec's write scope, and no line of
  `native_plan_accept.py` changes.
- `SIZE`, `SIZES` and the two message constants are removed with `size_blocker`: no other source reads them (`rg` at
  f0d466f16).
- The new capability rules take the next free numbers (`CAP-DLV-proposal-planning` rule 22 after rule 21;
  `CAP-DLV-delivery-workflows` rule 26 after rule 25) and are cited by slug, never by number.

## 6. Source feedback

- `FB-decomposed-children-share-design-items`: the decomposer assigns each design item of the parent to exactly one
  child, and every other child whose scope touches it names it as a Non-Goal citing the owner.
- `FB-backlog-draft-premises-unverified`: Backlog drafts, milestone exit items and decomposer children cite the source
  (`path:line` or the count method) of a head-pinned count or claim about existing code or guidance, or mark it
  unverified. This is a wording requirement; Planning's first-turn recheck stays the proof.

## 7. Carried Proposal Notes

### Execution-size bands

| Size | Execution shape |
| --- | --- |
| S | One bundle in one wave. |
| M | Two or three independent bundles in one wave. This is the typical proposal default. |
| L | Four or more independent bundles in one wave, or two to three dependent waves. |
| XL | Four or more dependent waves, including a single serial migration. |

A bundle is independent implementation work delegable at baseline concurrency; a dependent wave is one whose
predecessors require verification. Physical worker count, retries, waiting for review and capacity-driven
serialization are ignored. Classification, planning depth and activity effort stay independent of the estimate.

### Planning decisions

- Trust-based sizing (user direction): `size` is a rough estimate that workers and orchestrators may adjust without
  being blocked; every size gate is removed under the repository guardrail principle. The full keep/loosen/remove
  list is `MAT-size-restriction-inventory`.
- `decomposition_screen` and the Unified XL packet are dropped (user decision); the screen stays as the Host's Backlog
  judgment with no field, and a cohesive large change states invariant, split cost, verification and rollback in
  ordinary design review.
- No workflow extension point is added: with no size condition left, the intent exit reads only the anchor.
- Legacy `XL` labels get one advisory Backlog screen before Planning, direct acceptance or session reclassification;
  the Host then revises the label or proposes a split (user decision).
- Late growth: no hold anywhere; an orchestrator may note a grown estimate in the plan-deviations item of the wave
  handoff. The fourth-wave checkpoint is dropped entirely.
- plan-accept follows ordinary policy, `auto` included, at every size.
- `ADR-proposal-acceptance` needs no change.
- Size re-estimated from L to M: three independent bundles in one wave (code gate removal with tests, bundle
  guidance, Living Spec text).
