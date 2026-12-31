---
reconcile_id: REC-starter-ledger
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
  domain: "none: The same guide, origin and comparison outcomes remain. Only the storage and precedence of hashes change."
  operations: "none: Local sync and explicit comparison add no service, incident route or deployment."
---

# Portable starter origins

The shared codec and sync planner persist known hashes for subsequent checkouts. DESIGN-starter-origins
covers both writers and lookup precedence. Its example matches the conflicting receipt fixture.
The docs bundle and distribution contracts reflect shared ownership, safe migration and locked mode.
The command reference and upgrade guide tell maintainers which file to track. The adoption outcome and
the document graph stay unchanged. No planned contract became active and no source feedback or deferred
requirement remains.
