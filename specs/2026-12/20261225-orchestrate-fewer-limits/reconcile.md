---
reconcile_id: REC-orchestrate-fewer-limits
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/decisions/2026-12/20261211-essential-delegation-package.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/decisions/2026-12/20261225-orchestrate-fewer-limits.md
    resolution: modified
  - file: docs/decisions/2026-12/20261224-active-orchestrate-delegation.md
    resolution: modified
  - file: docs/decisions/2026-12/20261224-leads-on-request.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-generic-subagents-in-docs-bundle.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-role-worker-subagent.md
    resolution: modified
formal_docs:
  design: "none: no format or mechanism changes; the change is guidance text of one skill and its stance."
  domain: "none: docs/domain/ states no orchestrate rule; the changed Lead entry lives in the glossary, which is a target."
  operations: "none: no recovery step or operator action changes."
---

# Reconciliation for `SPEC-orchestrate-fewer-limits`

| Criterion | Rules of `CAP-DIST-essential-bundle` |
| --- | --- |
| AC-01 | `#repair-of-failed-checks`, `#lead-dispatch-bounds` |
| AC-02 | `#active-delegation` |
| AC-03 | `#missing-generic-subagent-in-orchestrate`, `#coordinated-product-review` |
| AC-04 | `#batch-comparison` |
| AC-05 | `#lead-depth` |
| AC-06 | none: no SDD rule changes |

- `ADR-orchestrate-fewer-limits` supersedes in part clauses of five decisions.
- The rule **Bounded repair** is renamed to **Repair of failed checks**.
- The existing entrypoints cover the changed files. No planned rule, source feedback or deferred work applies.
