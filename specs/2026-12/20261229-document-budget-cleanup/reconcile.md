---
reconcile_id: REC-document-budget-cleanup
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
formal_docs:
  design: "none: existing exact-path max_bytes values and prose only, with no change to format, algorithm or output."
  domain: "none: all four owners retain the same rule names, identities, statuses and relationships."
  operations: "none: the same hygiene warning, diagnostic and remediation apply above the three historical ceilings."
---

# [REC-document-budget-cleanup] Capability reading budgets

Against a258cf549, the four owners at 09fb909b7 retain all 338 rule IDs, markers, statuses, decisions,
test links and entrypoints. No rule had a planned marker. All four documents remain active.
Their combined size fell from 305,139 to 268,917 bytes.

- `CAP-DLV-delivery-workflows` keeps the review, effort, acceptance and verification contracts.
  Only `accept-plan` merges Planning.
- `CAP-DOCS-document-lookup` retains rule and batch cardinality, spec-only task counts and per-decision
  trace counts. Its new link points to the existing command reference's Usage section.
- `CAP-DOCS-document-model` keeps the distinction between reviewing ADR edits and checking metadata.
  Loads with supplied lists or readers still read the memo without writing it.
- `CAP-GOV-spec-rules` shortens the catalog and groups shared checks without changing validation.

No executable code, named concepts, architectural boundaries, operational procedures, use case steps
or acceptance decisions changed. Incoming references still resolve. Wording changes require no added
code entrypoints. The three exact limits use the existing `RULE-file-length` interface and protect
completed snapshots without changing defaults. Further growth still warns.
