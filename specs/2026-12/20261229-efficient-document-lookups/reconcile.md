---
reconcile_id: REC-efficient-document-lookups
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
formal_docs:
  design: "none: The two request arrays and positions are invocation-local. Existing passage identity and graph handles remain unchanged."
  domain: "none: The result position identifies an input occurrence only. Neither passage nor citation gains a new identity or state."
  operations: "none: Each advisory retains the existing repair owner and remedy. No new service or persistent state."
---

# Reconciliation of `SPEC-efficient-document-lookups`

- `CAP-DOCS-document-lookup` §3.13 and §4 own validation, ordered results, independent
  selection, traversal, continued pages, visibility, grouping, freshness and exits. The choices
  and graph use cases each capture the source once. Their CLI adapters retain single-query
  rendering. The shared batch adapter groups returned advisories after each item has its result.
- `UC-find-the-right-documents` steps 1g, 1h and 3c and scenarios 16–17 cover independent
  verification and recovery. The command reference lists fields, defaults, channels and retry
  examples. Its example uses `CAP-DOCS-document-lookup#kinds` because the draft's model seed
  fails with `DOCS_RULE_UNRESOLVED`.
- `DESIGN-choice-identity` and `DESIGN-document-graph-refresh` retain the same identities,
  ordering within pages and handle checks. The standalone comparison, strict recovery,
  detail expansion and stale-handle tests exercise those boundaries.
  `ARCH-05-2-components` already assigns both adapters and use cases to the documents feature.
  Neither ownership in `INV-request-ownership` nor verification in `ADR-direct-scout-discovery` §4 changes.
- No delivered planned markers, promoted decisions, source feedback, new terms, migration
  or deferred requirements. The command entrypoints remain the choices and graph adapters.
