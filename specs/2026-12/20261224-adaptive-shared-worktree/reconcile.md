---
reconcile_id: REC-adaptive-shared-worktree
status: pending
targets:
  - file: docs/decisions/2026-12/20261224-adaptive-shared-worktree.md
    resolution: modified
  - file: docs/decisions/2026-12/20261224-lead-shared-worktree.md
    resolution: modified
  - file: docs/decisions/2026-11/20261106-worktree-isolated-parallel-workers.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-spec-worktree-orchestrator.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
formal_docs:
  design: "none: the boundary record keeps its format, and DESIGN-adaptive-extension-schema describes only that format."
  domain: "none: no domain term changes; the glossary entry for Lead states no worktree."
  operations: "none: no recovery step or operator action changes."
---

# Reconciliation for `SPEC-adaptive-shared-worktree`

| Criterion | Rules |
| --- | --- |
| AC-01 | `CAP-DLV-adaptive-development#shared-worktree` |
| AC-02 | `CAP-DLV-adaptive-development#shared-worktree-safety` |
| AC-03 | `CAP-DLV-adaptive-kernel#shared-worktree-attribution` |
| AC-04 | `CAP-DLV-adaptive-development#writer-isolation` |

- `ADR-adaptive-shared-worktree` supersedes in part clauses of `ADR-worktree-isolated-parallel-workers`,
  `ADR-lead-shared-worktree` and `ADR-spec-worktree-orchestrator`.
- `UC-advance-an-idea` changes extensions 5b3 and 5f1 and Scenario 26, and gains Scenario 27.
- The existing entrypoints cover the changed files. No planned rule, source feedback or deferred work applies.
