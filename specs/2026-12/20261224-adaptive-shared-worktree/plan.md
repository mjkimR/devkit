---
id: PLAN-adaptive-shared-worktree
spec: SPEC-adaptive-shared-worktree
---

# Technical Plan: `SPEC-adaptive-shared-worktree` Concurrent adaptive writers in one worktree

## 1. Constitution & Invariant Review

- `ADR-worktree-isolated-parallel-workers` gives each concurrent writer a separate worktree.
  `ADR-adaptive-shared-worktree` makes it a choice of the Host.
- `CAP-DLV-adaptive-kernel#boundary-audit` keeps its finding kinds. `#shared-worktree-attribution` decides which task a
  path belongs to.
- `CAP-DLV-adaptive-kernel#repository-preservation` holds: the attribution only reads.

## 2. Architecture Overview & Impact

- `devkit_adaptive.features.boundary`: `TaskChangesUseCase` reads the other records of the task's worktree and leaves out
  the paths those tasks account for. `boundary audit` and `plan --task` both read it. The record format is unchanged.
- `references/delegation.md`, `tiers.md` and `competing-trials.md`: the shared worktree becomes the default and separate ones a
  recommendation. `adaptive/roles/lead.md`: a lead may share its worktree with other tasks.
- **Architecture**: `ARCH-04-2-delivery-policy` states the worktree of adaptive writers.
- **Design, domain and operations**: unaffected; no stored format, term or operator step changes.

## 3. API / Interface Contracts & Schema Changes

`boundary audit` gains the JSON key `other_tasks` (each `task` and `paths`) and one `OTHER_TASK` text line per such task.

## 6. Verification & Test Plan

- `test_audit.py`, `test_task_plan.py` and the installed-consumer e2e test check the attribution.
- `test_adaptive_dev_kernel.py` pins the guidance.
- `just test-affected`, its e2e tier, lint, type and rules checks.
