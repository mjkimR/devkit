---
id: ADR-record-commits-per-actor-turn
title: Record commits per actor turn
summary: Executors commit workflow records no later than the point another actor reads them, keeping listed commit points and a commit after each reviewer return, instead of a commit at every stage boundary.
proposal: SPEC-lighter-spec-pipeline
supersedes: [ADR-delivery-classification]
status: accepted
created_at: 2026-12-10
---

# [ADR-record-commits-per-actor-turn] Record commits per actor turn

## 1. Context & Problem Statement

The former stage-commit rule of `CAP-DLV-delivery-workflows` and the `sdd-spec-feature` and `sdd-spec-bugfix`
"Commits" guidance make an executor commit at every stage boundary; the planning and development workers inherit
this from `ADR-delivery-classification`. Over 286 Units the median is 7 record-only commits against 2 code commits
(`docs/materials/2026-12/20261210-lighter-spec-pipeline/20261210-lighter-spec-pipeline-evidence.md`). `devkit workflow next` reads envelopes from disk, so the
commit cadence decides no resume point inside a worktree; it decides what another actor can read and what survives
a dead worker.

## 2. Decision Drivers

- Fewer record-only commits per Unit, every stage and gate kept.
- Every record another actor reads is committed before it reads it.
- A dead worker never loses an independent reviewer's work.

## 3. Considered Options

1. Commit per actor turn with kept commit points and a commit after each reviewer return.
2. Commit per actor turn only: fewest commits, but a dead worker repeats its reviews.
3. A multi-file `devkit workflow envelope commit` mode: a CLI change for what an ordinary combined commit already does.
4. Keep a commit at every stage boundary.

## 4. Decision Outcome

Option 1 (user, `q5`).

Supersedes in part `ADR-delivery-classification`: the clause that the planning and development workers commit at stage boundaries.

An executor commits code before review reads it and commits its records no later than the
point another actor reads them: a worker return, a gate request, a review dispatch, integration preparation.
Consecutive stage records of one actor turn MAY share one ordinary commit. These commit points stay: the combined
commits `CAP-DLV-delivery-workflows#record-commits-per-actor-turn` and section 5 of the `spec` skill's `references/envelope.md` keep (acceptance and decision
transactions, Planning returns, the Living Spec reflection with its reconcile resolution, spec/plan/tasks after
`RULE-task-coverage`), the reproduction test before the fix, an `answer` record before its fold, a `resolution` with
its fix, a wave handoff with its source, the emergency commit, and a commit after each independent reviewer
(`code-reviewer`, `reconcile-reviewer`) return. `devkit workflow envelope commit` and `ADR-explicit-envelope-commits`
stay; guidance no longer directs the single-envelope command at every eligible site.

## 5. Consequences

- Good: an expected per-Unit median of 4 to 6 record-only commits instead of 7 (estimate; the Host reruns the
  evidence script after landing).
- Bad: a dead worker loses the uncommitted records of its turn since the last commit point other than reviewer work.

## 6. Confirmation

Guidance tests in `packages/devkit-spec/tests/integration/bundles/spec/` pin the kept commit points and the cadence
sentence in the workflows and worker contracts.
