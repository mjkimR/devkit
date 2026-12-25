---
id: ADR-task-approach
title: Resolve the development approach once per task
summary: "For concurrent tasks in one checkout, we carry each task’s original development approach separately from the project default, to preserve it across delegation and resumption, accepting that a caller must recover matching task evidence."
proposal: SPEC-task-approach-policy
supersedes: [ADR-adaptive-development-and-research]
status: accepted
created_at: 2026-12-18
---

# [ADR-task-approach] Resolve the development approach once per task

Superseded in part by `ADR-paired-development-installation`: package independence between the two delivery implementations at installation only. Resolution and policy inspection remain independent of both.

## 1. Context & Problem Statement

A project value cannot distinguish simultaneous requests. Re-reading it after a policy change can silently
switch work already in progress. A session can precede an SDD Unit or run entirely without one.

## 2. Decision Drivers

- Keep shared policy inspectable with devkit-dist alone and preserve existing configuration consumers.
- Give both workflows one rule for intake and continuation without requiring a task ledger.
- Preserve independent checks, retained history and integration readiness across task choices.

## 3. Considered Options

- **Per-command choice** costs little initially but a missing argument can silently reroute a continuation.
- **Record lookup** reuses existing evidence but needs a separate identity mechanism before any Unit exists.
- **Explicit task evidence (selected)** keeps one resolver and works without a registry. Callers carry the result.

## 4. Decision Outcome

We choose explicit task evidence because it works before either workflow has recorded anything.

Supersedes in part `ADR-adaptive-development-and-research`: the Approach policy clauses equating the effective development approach with the shared project value and limiting adaptive development to an explicit project choice, only for resolving an identified task.

- The shared value remains the default for ordinary new tasks. → `CAP-DIST-sync-and-transactions#new-task-default` (MUST).
- An explicit entry selects the approach for one new task. → `CAP-DIST-sync-and-transactions#explicit-task-choice` (MUST).
- Matching continuations retain the original choice and provenance. → `CAP-DIST-sync-and-transactions#task-continuity` (MUST).
- Unresolved continuations produce no choice. → `CAP-DIST-sync-and-transactions#unresolved-continuation` (MUST).
- Separate inspection exposes both values and their origins. → `CAP-DIST-sync-and-transactions#task-inspection` (MUST).
- Task selection leaves configuration untouched. → `CAP-DIST-sync-and-transactions#read-only-resolution` (MUST).

The project default remains `sdd` when unset. Existing configuration inspection, local and environment
restrictions, explicit SDD adoption, package independence and retained-target readiness remain in force.

## 5. Consequences

Two workflows can consume the same result without taking a dependency on each other. A caller that loses
the reference must recover it before continuing. The result cannot establish authorization or replace
evidence of live work. Each workflow adopts the result when it can carry it across its own lifecycle.

## 6. Confirmation

Run the dist-only matrix in `packages/devkit-dist/tests/integration/features/project/test_development.py`
and the distribution CLI tests. Review that the project and committed-snapshot readers retain their meaning.
