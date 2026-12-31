---
reconcile_id: REC-skeleton-upkeep
status: pending
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
formal_docs:
  design: "none: The sync planner keeps the existing journal and the docs command reads installed assets. No formal design owns either persistence format."
  domain: "none: Receipt digests and comparison statuses describe CLI files only. No domain model or relationship changes."
  operations: "none: Local comparison and explicit sync add no service, deployment or incident route."
---

# Starter ownership

The receipt codec and sync planner retain the digest of bytes written. The docs command handles
comparison and core creation. Its rule consumes the same inventory. The command reference covers
status meanings and recovery. Neither the adoption scenario nor its postconditions change.
No planned rule or document became active. No deferred requirement or source feedback remains.
