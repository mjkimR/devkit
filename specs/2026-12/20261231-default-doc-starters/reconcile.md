---
reconcile_id: REC-default-doc-starters
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/behavior/usecases/harness/UC-adopt-in-an-existing-repository.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261102-document-system.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261231-shared-area-guides.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261231-default-doc-starters.md
    resolution: modified
formal_docs:
  design: "none: The guide recognition algorithm in DESIGN-starter-origins is unchanged. Chapter recognition affects only missing project seed paths."
  domain: "none: The document index and architecture ID vocabulary are unchanged."
  operations: "none: Sync uses the existing transaction, recovery and ownership mechanisms without a new service or runbook."
---

# Default documentation starters

The docs manifest and installed wheel tests establish the default selection, starter count and managed guide split.
`ADR-default-doc-starters` replaces only the earlier selection conditions. The docs bundle owns selection.
Distribution owns preflight identity in sync.py and retention in the workspace ownership contract.
The renamed chapter tests cover file and ID matches, subchapters, package isolation, linked files and repeated sync.
The seeded context chapter now refers to the introduction by topic so it remains usable after a rename.

The existing repository use case and harness guidance follow the adoption playbook and migration procedure.
The container view identifies the same bundle owner. The essential bundle contract follows the explicit
kit-docs-enrich review and its focus test. Code sweep and its checklists remain unchanged.
No planned rule or document was activated, no sources were removed and no work was deferred.
