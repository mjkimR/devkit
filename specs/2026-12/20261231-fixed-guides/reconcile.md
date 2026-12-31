---
reconcile_id: REC-fixed-guides
status: resolved
targets:
  - file: docs/README.md
    resolution: modified
  - file: docs/behavior/capabilities/README.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/behavior/usecases/README.md
    resolution: modified
  - file: docs/behavior/usecases/harness/UC-adopt-in-an-existing-repository.md
    resolution: modified
  - file: docs/behavior/ux/README.md
    resolution: modified
  - file: docs/direction/decisions/README.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/reference/materials/README.md
    resolution: modified
  - file: docs/system/architecture/LOCAL.md
    resolution: modified
  - file: docs/system/architecture/README.md
    resolution: modified
  - file: docs/system/designs/documents/DESIGN-starter-origins/design.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261102-document-system.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261231-shared-area-guides.md
    resolution: modified
  - file: docs/reference/operations/OPS-distribution-sync.md
    resolution: modified
related_operations: [OPS-distribution-sync]
related_designs: [DESIGN-starter-origins]
formal_docs:
  domain: "none: Guide placement and ownership add no domain concepts or relationships."
---

# Shared documentation guides

Both docs presets maintain the same six entry points. The distribution contracts and design
cover journaled changes and how to recognize an intact copy. The docs contract and adoption
scenario distinguish these guides from the project-owned starters. The governance rules include
optional local citations. The command reference and migration guide describe safe recovery.
Only the architecture overview needs a separate local note in this repository.
No planned behavior or deferred requirement remains.
