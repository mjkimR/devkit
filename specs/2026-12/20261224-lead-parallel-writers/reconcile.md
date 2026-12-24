---
reconcile_id: REC-lead-parallel-writers
status: resolved
targets:
  - file: docs/decisions/2026-12/20261224-lead-shared-worktree.md
    resolution: modified
  - file: docs/decisions/2026-12/20261224-leads-on-request.md
    resolution: modified
  - file: docs/decisions/2026-11/20261106-worktree-isolated-parallel-workers.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-spec-worktree-orchestrator.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
    resolution: modified
formal_docs:
  design: "none: only agent guidance changes; the boundary record and its audit keep their format and meaning."
  domain: "none: docs/domain/ states no adaptive writer or lead rule, and the glossary entry for Lead still holds."
  operations: "none: no command, recovery step or operator action changes."
---

# Reconciliation for `SPEC-lead-parallel-writers`

| Criterion | Rules of `CAP-DLV-adaptive-development` |
| --- | --- |
| AC-01 | `#lead-writers` |
| AC-02 | `#lead-worktree-safety` |
| AC-03 | `#writer-isolation`, `#lead-authority` |

- `ADR-lead-shared-worktree` supersedes in part one clause each of `ADR-worktree-isolated-parallel-workers`,
  `ADR-leads-on-request` and `ADR-spec-worktree-orchestrator`.
- `UC-advance-an-idea` changes extensions 5b3 and 5b7 and Scenario 26.
- The existing entrypoints cover the changed role and reference files. No planned rule, source feedback or deferred work
  applies.
