---
id: PLAN-adaptive-shared-worktree
spec: SPEC-adaptive-shared-worktree
---

# Technical Plan: `SPEC-adaptive-shared-worktree` Host discretion over adaptive orchestration

## 1. Constitution & Invariant Review

- `ADR-adaptive-host-discretion` states the direction. It retires seven decisions in whole: worktree isolation, a
  lead's shared worktree, coordinator-led delegation, check tiers, batch sequence, trial selection and single trial.
- It replaces named clauses of ten more, which stay in force otherwise.
- `CAP-DLV-adaptive-kernel#repository-preservation` holds: the attribution only reads.
- Domain extensions keep their contract: their declared checks belong to the project's required verification, and
  Host-only paths, gates and overlays resolve as before.

## 2. Architecture Overview & Impact

- `skills/adaptive-dev/`, `adaptive/roles/`, `context/adaptive-dev.md`: requirements on how the Host works become
  choices with examples.
- `devkit_adaptive.features.boundary`: `TaskChangesUseCase` leaves out the paths other tasks of the worktree account
  for, and `boundary check` compares tasks of one worktree. The record format is unchanged.
- `role-worker` of the `essential` bundle: an assignment may allow deeper delegation.
- **Architecture**: `ARCH-04-2-delivery-policy` points to the decision for adaptive worktrees.
- **Design**: `DESIGN-adaptive-extension-schema` states the paths a `plan --task` file omits.
- **Domain and operations**: glossary entries for the tiers, batch sequence and lead change; no operator step changes.

## 3. API / Interface Contracts & Schema Changes

`boundary audit` gains the JSON key `other_tasks` (each `task` and `paths`) and one `OTHER_TASK` text line per such task.
`boundary check` no longer reports the same scope in two worktrees.

## 6. Verification & Test Plan

- `test_audit.py`, `test_check.py`, `test_task_plan.py` and the installed-consumer e2e test check the commands.
- `test_adaptive_dev_kernel.py` pins the limits and the freedom, and `test_adaptive_dev.py` the absence of the retired
  requirements.
- `just test-affected`, its e2e tier, lint, type and rules checks.
