---
reconcile_id: REC-with-lead-delegation
status: resolved
targets:
  - file: docs/decisions/2026-12/20261224-leads-on-request.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-adaptive-kernel-recast.md
    resolution: modified
  - file: docs/decisions/2026-12/20261218-adaptive-trial-selection.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/usecases/delivery/UC-extend-adaptive-development.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: bundles/devkit-essential/README.md
    resolution: modified
  - file: packages/devkit-development/README.md
    resolution: modified
related_designs: [DESIGN-adaptive-extension-schema]
formal_docs:
  domain: "none: docs/domain/ names no kernel role or delegation tier; the term Lead is registered in the glossary."
  operations: "none: no operator command, recovery step or stored record changes; boundary records keep their format."
---

# Reconciliation for `SPEC-with-lead-delegation`

| Criterion | Rules |
| --- | --- |
| AC-01, AC-02 | `CAP-DIST-essential-bundle#leads-on-request`, `CAP-DLV-adaptive-development#leads-on-request` |
| AC-03 | `CAP-DIST-essential-bundle#lead-depth`, `CAP-DIST-essential-bundle#lead-dispatch-bounds`, `CAP-DIST-agent-projections#role-file-assignment`, `CAP-DLV-adaptive-development#hub-only-collaboration` |
| AC-04 | `CAP-DIST-essential-bundle#lead-fallback`, `CAP-DLV-adaptive-development#leads-on-request` |
| AC-05 | `CAP-DIST-essential-bundle#lead-attribution` |
| AC-06 | `CAP-DLV-adaptive-development#kernel-selection`, `CAP-DLV-adaptive-development#kernel-roles`, `DESIGN-adaptive-extension-schema` |
| AC-07 | `CAP-DLV-adaptive-development#lead-authority`, `CAP-DLV-adaptive-development#lead-writers` |
| AC-08 | `CAP-DLV-adaptive-development#lead-request-continuity` |

- `ADR-leads-on-request` supersedes in part one clause of `ADR-adaptive-kernel-recast` and one of
  `ADR-adaptive-trial-selection`, both only for leads the user asks for.
- `CAP-DIST-essential-bundle#plain-invocation` holds: a request for leads is plain words, not syntax.
- `ARCH-04-delivery-strategy` is unaffected: the SDD chain of Host, activity worker and leaf overrides a request for
  leads.
- The existing entrypoints `adaptive/roles/`, `orchestration.md`, `subagents/` and `skills/` cover every changed source.
- No planned rule, source feedback or deferred work applies.
