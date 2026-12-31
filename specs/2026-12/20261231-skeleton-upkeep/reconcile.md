---
reconcile_id: REC-skeleton-upkeep
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/system/designs/documents/DESIGN-starter-origins/design.md
    resolution: modified
related_designs: [DESIGN-starter-origins]
formal_docs:
  domain: "none: Receipt digests and comparison statuses describe CLI files only. No domain model or relationship changes."
  operations: "none: Local comparison and explicit sync add no service, deployment or incident route."
---

# Starter ownership

`DESIGN-starter-origins` covers the receipt and ledger formats, digest derivation and precedence.
The receipt codec and sync planner retain the digest of bytes written. The docs command handles
comparison and core creation. Its rule consumes the same inventory. The command reference covers
status meanings and recovery. Neither the adoption scenario nor its postconditions change.
No planned rule or document became active. No deferred requirement or source feedback remains.
