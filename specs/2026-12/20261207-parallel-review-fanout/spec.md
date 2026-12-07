---
id: SPEC-parallel-review-fanout
title: Parallel lens fan-out for review and challenge roles
summary: For broad review or challenge rounds, independent leaves examine the same change through complementary lenses. The orchestrator records one merged result at the existing stage.
status: in-progress
created: 2026-12-07
related_capabilities: [CAP-DLV-delivery-workflows, CAP-DLV-delivery-roles]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-parallel-review-fanout] Parallel lens fan-out for review and challenge roles

## 1. Problem Statement & Motivation

Handed off from proposal PROP-parallel-review-fanout on 2026-12-07.
- **Preserved Materials**: `docs/materials/2026-12/20261207-parallel-review-fanout`
- Target Docs Blueprint: `PROP-parallel-review-fanout-target` (Living Spec targets for this plan and reconcile.md)

`SPEC-spec-wave-execution` lets Planning dispatch independent scouts and Development dispatch disjoint implementers.
Each independent code review, reconciliation check or Planning challenge still gives one reviewer the full round. A
contract change can span a producer, a caller, tests, generated agent guidance and a Living Spec target; one reviewer
must hold those relationships in context or make several serial passes. Separate read-only leaves of the same role,
each following one lens across the same pinned change, may find missed defects sooner.

The change is guidance and capability rules only. Planning showed with the existing CLI that one merged `review`,
`reconcile-check` or `challenger` envelope round-trips lens provenance, disagreement and markers and closes by recorded
position (`docs/materials/2026-12/20261207-parallel-review-fanout/envelope-roundtrip-probe.md`), and that the existing
`spec-delegate` snapshot brackets a read-only batch
(`docs/materials/2026-12/20261207-parallel-review-fanout/snapshot-and-host-evidence.md`).

### Outcome measurement

- **Baseline**: one fresh whole-scope `code-reviewer` on this unit's pinned review range.
- **Head**: a two-lens `code-reviewer` fan-out under the new guidance on the same pinned range.
- **Measured**: elapsed wall time per pass, distinct confirmed findings and duplicate findings the orchestrator merged.
  One sample is evidence for the guidance, not a statistical result.

## 2. User Stories

- **US-1**: As an orchestrator (Host or activity worker), I want to split one broad review, reconcile check or
  challenge pass into concurrent read-only lens leaves of the same role, so that a wide change is examined faster
  without changing rounds, records or gates.
- **US-2**: As a reviewer leaf, I want a brief naming my lens and the procedure items I own, with the same pinned range
  and inputs as my siblings, so that my findings merge into one record of the pass.
- **US-3**: As the Host accepting a range, I want an incomplete fan-out never recorded as a pass, so that review
  evidence stays trustworthy.

## 3. Non-Goals

1. **Scope Excluded**: a size or scope threshold that requires or forbids a split; one whole-scope reviewer stays a
   valid pass at every effort.
2. **Scope Excluded**: production Python, schema or CLI changes, and new envelope kinds or fields; lens provenance is a
   recording convention on existing fields.
3. **Scope Excluded**: delegation beyond Host → activity worker → leaf, and fan-out of `scout`, `ux-reviewer`,
   `triage`, `decomposer` or `implementer` work.
4. **Scope Excluded**: changes to wave-end deterministic checks, the final whole-spec code review after waves, or the
   separation of code review (`review-refine`) and reconcile verification (`living-spec-draft`).
5. **Scope Excluded**: adaptive development, and `PROP-execution-size-xl-screening` with its size predicates and
   screening.
6. **Scope Excluded**: editing `CAP-DLV-delivery-workflows` rule 15, `ADR-review-loop`, `CAP-DLV-proposal-planning` or
   `ARCH-04-delivery-strategy` (`PROP-parallel-review-fanout-target` gives each reason).

## 4. Acceptance Criteria & Behavioral Contracts

Bundle guidance is verified by tests over the bundle sources in
`packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py`; capability text by
`devkit rules check`.

### [AC-01] The workflows capability states lens fan-out as a current rule
- **Given** `CAP-DLV-delivery-workflows` §3 ending at rule 24 **Resume at a verified commit**
- **When** the change lands
- **Then** rule 25 **Lens fan-out within one review pass** carries the `PROP-parallel-review-fanout-target` draft
  without a `[planned]` marker, rule 15 is byte-identical to the base, and `devkit rules check` exits `0`

### [AC-02] The roles capability states the read-only lens batch
- **Given** `CAP-DLV-delivery-roles` §3 ending at rule 6 **Use available attribution**
- **When** the change lands
- **Then** rule 7 **Read-only lens batch** carries the blueprint draft, the §4.1 `code-reviewer` row admits "its lens's
  subdirectory within it", and the paragraph after the implementer host table names lens leaves under
  `CAP-DLV-delivery-workflows`

### [AC-03] The review loop reference defines lenses for every effort
- **Given** `skills/spec/references/review-loop.md`
- **When** an orchestrator reads its lens section
- **Then** one block states that the section applies at every effort, that splitting is the orchestrator's choice with
  no threshold and one whole-scope reviewer is always a valid pass, and one table gives the recommended lens sets for
  `code-reviewer` (`spec-review` Steps 1-2, Step 3, Step 4), `reconcile-reviewer` (normative contracts; formal
  documents, traceability and hygiene) and `challenger` (items 3-5; items 1, 2 and 6), with every lens owning named
  procedure items and the lenses together owning all of them

### [AC-04] Merged findings keep severity, provenance and markers
- **Given** returns of several lenses of one pass
- **When** the orchestrator merges them
- **Then** the lens section requires combining only reports of the same violated contract, trigger and failure
  condition, keeping the highest assigned severity and every leaf's evidence tagged `(lens: <name>)`, keeping distinct
  failure conditions separate also at one location, never cancelling a finding by a lens that reported nothing,
  keeping `recurs:` at the start of `issue` and `Decision needed:` at the start of `suggested_action`, and writing one
  envelope whose `assumptions` list every lens with the items it owned, a lens without findings included

### [AC-05] A lens split is one pass and one round
- **Given** a fan-out pass at any effort
- **When** its envelope is written and closed
- **Then** the guidance states that lens count never advances the `round <N>;` marker, a cap, recurrence or recovery,
  that a later `high` round's fresh lens leaves together cover the whole batch of fixes and their effects, and that
  closure uses the existing `reverify --from` (code, Planning) or a new whole-reflection `reconcile-check` (reconcile)

### [AC-06] An incomplete fan-out is never a pass
- **Given** a leaf that fails, times out, returns nothing or cannot be confirmed terminated, a changed `diff_scope` or
  a failed snapshot comparison
- **When** the orchestrator handles the batch
- **Then** the guidance records no subset of lenses as the pass and offers exactly three remedies: rerun the missing
  lens on the identical verified input, rerun the whole pass on a newly pinned range, or run one whole-scope reviewer
  (sequentially when concurrency is unavailable); where independent review is required and none can run, the existing
  hold applies

### [AC-07] One snapshot pair brackets a read-only lens batch
- **Given** `skills/spec-delegate/SKILL.md`
- **When** an orchestrator dispatches lens leaves
- **Then** it takes the support-role snapshot once before the first dispatch, writes nothing in the activity worktree
  until every leaf returned or its termination is confirmed, takes one snapshot after, requires unchanged HEAD and an
  empty comparison, fails the whole batch on a nonempty one, and requires a missing lens's rerun to start from a
  snapshot equal to the batch's first

### [AC-08] Lens briefs carry identical inputs and a lens probe path
- **Given** `skills/spec-delegate/references/payload.md`
- **When** a lens brief is built
- **Then** every leaf receives the same role, stage, `activity-effort`, `diff_scope` base and head, shared contracts,
  earlier-round evidence and check results plus its lens and owned items; the orchestrator reruns missing or stale
  checks before dispatch; a `code-reviewer` lens gets its own lens subdirectory of the round's probe path (e.g.
  `<probe path>/review-NN/<lens>/`)

### [AC-09] Reviewer contracts accept a lens without narrowing evidence
- **Given** the `code-reviewer`, `reconcile-reviewer` and `challenger` contracts
- **When** a payload names a lens
- **Then** each contract directs the leaf to own its lens's items, follow evidence across the whole `diff_scope` range
  and its contracts, and report a defect seen outside its lens; the `code-reviewer` writes probes only in its lens
  subdirectory and never reads a sibling's

### [AC-10] Worker contracts and stage skills route to the lens guidance
- **Given** the `development-worker` and `planning-worker` contracts, `effort.md`, `spec-review` and `spec-sync`
- **When** an activity worker or the Host runs a review, reconcile check or challenge pass
- **Then** the worker contracts treat lens leaves as nested roles of one pass that it waits for, at leaf depth under
  Host → activity worker → leaf; `effort.md` states that one pass may run as lens leaves; `spec-review` and
  `spec-sync` point to the lens section of `review-loop.md`

### [AC-11] Projected assets match the bundle
- **Given** the bundle edits
- **When** `uv run devkit sync` has run and its tracked outputs are committed
- **Then** `uv run devkit sync --check` exits `0` with `[OK: the workspace matches the selection]`

## 5. Assumptions

- The proposal's premises hold at the handoff base `a3db00b21`: §3 of `CAP-DLV-delivery-workflows` ends at rule 24
  and §3 of `CAP-DLV-delivery-roles` at rule 6, so the new rules are numbered 25 and 7.
- `review-loop.md` keeps its file name and the `high` loop sections; the lens section is added as its own section that
  states its every-effort scope, so existing links stay valid.
- The `code-reviewer` lens probe path is `<probe path>/review-NN/<lens>/`, a subdirectory of the round's existing one.

## 6. Planning decisions carried

- Orchestrator discretion, no selection threshold; integrity requirements stay mandatory: whole-assignment coverage,
  one stable pinned input bracketed by a snapshot pair, and no partial round recorded as a pass.
- No PADR: the change applies the existing review-loop decision to several leaves.
- Lens provenance is tagged on `evidence`, not as an `issue` prefix, so `recurs:` keeps its position.
- `challenger-01` was folded in Planning: lenses name owned items; the recommended sets cover challenger items 1-6
  and `spec-review` Step 4; a leaf counts as stopped only on confirmed termination; a lens rerun matches the batch's
  first snapshot; the orchestrator reruns checks before dispatch; a combined finding is in scope when any evidence
  path is in the round's diff.
