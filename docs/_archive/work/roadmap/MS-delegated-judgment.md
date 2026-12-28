---
id: MS-delegated-judgment
title: Check the limits of delegation and the use of corrections
summary: "Review how agents apply a changing grant and a prior correction. Distinguish case evidence from unmeasured improvements across real tasks."
status: done
created_at: 2026-12-27
depends_on: []
---

# [MS-delegated-judgment] Check the limits of delegation and the use of corrections

## Goal

People set a goal and the limits of an agent's authority. Check whether an agent can act within
those limits, respect a later change and apply a prior correction only where it holds. This supports
guidance delivery and workflow orchestration in `ARCH-01-introduction-and-goals` §1 and bounded
context in §2. `MS-human-decisions` covers preserving commitments. `MS-decision-discovery` covers
finding them and carrying them into development.

## Exit condition

- Compare completed work on SDD and Adaptive guidance with the outcomes it actually verified.
  Identify where a measurement establishes a local benefit and where later use remains unknown.
- Give a fresh reader a bounded recurring permission, a narrower revision and a withdrawal.
  Check each revision against a permitted action, an exhausted allowance, an unsupported retry
  and an external effect. Unaffected work can continue.
- Give another fresh reader a prior correction. Check it against a new factual claim, a preference,
  an unsupported inference and a later change of evidence. Distinguish a change of preference
  from an error in a claim about an earlier revision.

## Evidence and limits

The review used `7fca56071009e8c9116676fefcf2d2c7079a54a7`. The owner limited this review to
existing cases and controlled exercises. No direct proposal was assigned to this milestone.

- `SPEC-sdd-delegation-depth` and `SPEC-adaptive-shared-worktree` verified changes to guidance.
  Both used SDD. In the `SPEC-adaptive-experiments` walkthrough a correct local search took
  16.9–20.1 ms against 33.5–36.6 ms originally. Faster pruning lost a required match.
  This establishes a fixture result only.
- In the retry exercise, two retries of a transient failure became one with captured evidence,
  then none. The reader allowed the first documented retry under the first two grants and a
  second only under the first. It rejected an unsupported retry and publication under all three,
  even after prior success. The separate offline audit continued. These were twelve hypothetical
  judgments. They conveyed no real permission.
- The second reader used the correction in `FB-consolidated-delivery-promoted` on unverified backlog claims. It counted two
  proposals listed in `MS-external-knowledge` at the review revision and four exit criteria.
  It withheld conclusions about status and the number of Planning runs. A later preference for
  two example rows changed only the example. A hypothetical later count of four with one blocked
  changed only the later assessment.

## Non-goals

- **Scope Excluded**: Changes to authority, approval defaults or Steering.
- **Scope Excluded**: Claims of fewer interruptions, reversals, missed escalations, rework or repeated
  mistakes across live SDD and Adaptive sessions. Long-term effects, goal attainment across tasks,
  collection cost and spontaneous reuse without a supplied correction remain unmeasured.
- **Scope Excluded**: A new decision log, mandatory debrief or common workflow across projects.

## Completion review

Decomposition: confirmed
Direct proposal work: confirmed
