---
reconcile_id: REC-maintenance-sweep
status: resolved
targets:
  - file: docs/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-design.md
    resolution: modified
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/usecases/governance/UC-run-a-maintenance-sweep.md
    resolution: modified
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
    resolution: modified
  - file: docs/roadmap/MS-living-spec-status-simplification.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-maintenance-sweep.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-review-refactor-application.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-performance-pass.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-verification-execution-ownership.md
    resolution: modified
  - file: docs/decisions/2026-12/20261208-remove-overall-refactor.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-retire-host-less-topology.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-bare-planned-markers.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-opt-in-contract-links.md
    resolution: modified
  - file: docs/_archive/capabilities/delivery/CAP-DLV-drift-reconciliation.md
    resolution: modified
  - file: docs/_archive/capabilities/delivery/CAP-DLV-weekly-report.md
    resolution: modified
  - file: docs/_archive/capabilities/delivery/CAP-DLV-review-refactor.md
    resolution: modified
  - file: docs/_archive/capabilities/delivery/CAP-DLV-performance-pass.md
    resolution: modified
  - file: docs/_archive/capabilities/delivery/CAP-DLV-test-management.md
    resolution: modified
  - file: docs/_archive/usecases/delivery/UC-assess-test-management.md
    resolution: modified
  - file: docs/_archive/usecases/governance/UC-inspect-weekly-repository-progress.md
    resolution: modified
  - file: docs/_archive/usecases/governance/UC-publish-a-weekly-report.md
    resolution: modified
  - file: docs/_archive/usecases/governance/UC-reconcile-living-spec-drift.md
    resolution: modified
  - file: docs/_archive/usecases/governance/UC-review-and-refactor-accumulated-slop.md
    resolution: modified
  - file: docs/_archive/usecases/governance/UC-speed-up-selected-slow-operations.md
    resolution: modified
formal_docs:
  design: "none: no document under docs/designs names a maintenance playbook, preset or the maintenance bundle path (rg over docs/designs at aef533858)"
  domain: "none: no document under docs/domain names a maintenance playbook or report concept (rg over docs/domain at aef533858)"
  operations: "none: no document under docs/operations names a maintenance playbook (rg over docs/operations at aef533858)"
---

# Reconcile: `SPEC-maintenance-sweep`

## Delivered contract

- `CAP-DLV-maintenance-sweep` (new, active) owns the sweep: one playbook, the entry gate, verified findings,
  priorities, one decision round with the behavior-change-or-fix disposition, routing through the development
  workflow, the area checklists, native test checks, docs drift without spec and the size and self-containment
  bounds (AC-01 to AC-08). `UC-run-a-maintenance-sweep` (new, active) is its use case.
- `ADR-maintenance-sweep` records the decision; it wholly supersedes `ADR-review-refactor-application` and
  `ADR-performance-pass` (both `status: superseded`) and supersedes in part `ADR-mcp-runtime-and-shared-artifacts`
  (weekly report clauses) and `ADR-remove-overall-refactor` (review-refactor and performance-pass clauses), each with
  its matching pointer (AC-10).

## Removed paths and replacements

| Removed (archived, `status: retired`) | Replacement |
| --- | --- |
| `CAP-DLV-review-refactor`, `UC-review-and-refactor-accumulated-slop` | `CAP-DLV-maintenance-sweep` refactor area, `UC-run-a-maintenance-sweep` |
| `CAP-DLV-performance-pass`, `UC-speed-up-selected-slow-operations` | `CAP-DLV-maintenance-sweep` performance area |
| `CAP-DLV-test-management`, `UC-assess-test-management` | `CAP-DLV-maintenance-sweep#native-test-checks` |
| `CAP-DLV-drift-reconciliation`, `UC-reconcile-living-spec-drift` | `CAP-DLV-maintenance-sweep#docs-drift-without-spec` |
| `CAP-DLV-weekly-report`, `UC-inspect-weekly-repository-progress`, `UC-publish-a-weekly-report` | none: weekly reporting is dropped by the user's decision; the glossary row "Publication destination" it owned is removed |

The archived documents had their `entrypoints` removed because the playbook files they named are deleted; their
bodies are unchanged history. No relative Markdown link crossed the moved boundary.

## Updated references

- `ARCH-04-delivery-strategy`, `CAP-DLV-delivery-workflows`: a multi-area work item agreed in the sweep's decision
  round is classified like any change.
- `ARCH-05-2-components`, `CAP-HARN-agent-guidance`, `UC-keep-the-living-spec-consistent`,
  `CAP-TRACE-code-entrypoints`, `CAP-DLV-sdd-baseline-adoption`, the Living Spec status simplification milestone
  (`status: planned`): the sweep's docs drift area replaces `drift-reconciliation`.
- `CAP-DIST-content-packages`: the bundle deploys one `sweep` playbook with only the implicit `all` preset.
- `CAP-DIST-context-and-playbooks`: its use case list names `UC-run-a-maintenance-sweep`; the co-deployed
  reference-reading permission, whose only consumer was `performance-pass` under the superseded
  `ADR-performance-pass`, is removed.
- `CAP-HARN-command-design`: the sweep owns requested cleanup of existing interfaces.
- `docs/steering/glossary.md`: the "Publication destination" row, owned by the retired `CAP-DLV-weekly-report`, is
  removed and the following row rejoins the term table.
- ADR reference repairs without decision change: `ADR-verification-execution-ownership`,
  `ADR-retire-host-less-topology`, `ADR-bare-planned-markers`, `ADR-opt-in-contract-links`.

## Planned direction

No target document holds a `[planned]` rule this change delivers. The Living Spec status simplification milestone stays
`status: planned`; only its playbook names changed.

## Source feedback and deferred work

None: the unit carries no source feedback and defers no work.

## Entrypoints

`CAP-DLV-maintenance-sweep` lists `playbooks/sweep/SKILL.md`; the removed playbook entrypoints left the archived
documents with their files.
