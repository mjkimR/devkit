---
id: PLAN-lead-parallel-writers
spec: SPEC-lead-parallel-writers
---

# Technical Plan: `SPEC-lead-parallel-writers` Concurrent writers inside a lead

## 1. Constitution & Invariant Review

- `ADR-worktree-isolated-parallel-workers` gives every concurrent writer, a second-level child included, its own
  worktree. Its reasons are the shared index and HEAD and accidental cross-writes. `ADR-lead-shared-worktree` supersedes
  that clause for a lead's subagents: a single committer protects the index and HEAD, and a comparison limits cross-writes.
- `ADR-leads-on-request` serializes a lead's writers. The same ADR supersedes that clause.
- `CAP-DLV-adaptive-development#writer-isolation` and `CAP-DLV-adaptive-development#lead-writers` change.
- `CAP-DLV-adaptive-kernel#boundary-audit` is unaffected: one record still covers the lead's whole worktree.

## 2. Architecture Overview & Impact

Guidance text in `adaptive/roles/lead.md` and `references/delegation.md`, its tests and Living Spec text change. No
Python source changes.

- **Architecture**: `ARCH-04-2-delivery-policy` cites the isolation decision for adaptive writers and gains the lead case.
- **Design, domain and operations**: unaffected; no stored format, term or operator step changes.

## 6. Verification & Test Plan

- `test_adaptive_dev.py` and `test_adaptive_dev_kernel.py` pin each criterion.
- `just test-affected`, its e2e tier, lint, type and rules checks.
