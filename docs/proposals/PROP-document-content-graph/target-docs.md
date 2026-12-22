---
id: PROP-document-content-graph-target
title: Living Spec targets for document-content-graph
status: draft
proposal: PROP-document-content-graph
created_at: 2026-12-22
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/development/reference/docs.md
---

# [Blueprint] PROP-document-content-graph — Trace structured content through UX interactions

## 1. System Capabilities Plan

Draft additions to `CAP-DOCS-document-model`:

1. **Content identity**: WHEN projecting a local content key, the graph MUST scope it to its owning document.
2. **Interaction provenance**: WHEN projecting a UX interaction, the graph MUST preserve the source row and its declared step, trigger, states, target, capability and feedback.
3. **Unresolved content item**: IF the source item cannot be identified uniquely, THEN the graph MUST leave the association unresolved.
4. **Terminal interaction**: WHEN a row names a terminal action, the graph MUST classify it separately from a document destination.

Draft addition to `CAP-DOCS-document-lookup`:

1. **Matrix traceability**: WHEN returning a populated matrix cell, the query MUST identify the interactions that contributed to it.

Draft addition to `CAP-DOCS-docs-bundle`:

1. **Content authoring example**: The UX writing guidance SHOULD show how to associate a repeated action with its source content item.

## 2. Use Cases Plan

Trace `UC-read-formal-document` step 5 through `UX-formal-document-relations` and
`UX-browse-formal-documents`. Verify the two sources remain distinct on arrival at
`UX-read-supporting-artifact`. The pilot uses existing screens and changes no human interaction.

## 3. Architecture & Decision Impact

Reuse the UX parser under the current direction in `ARCH-05-2-components`. Keep the storage representation
private. Check authoring compatibility before proposing any new required syntax.

## 4. Development Conventions & Governance

Add a content query example and its matrix projection to `docs/development/reference/docs.md`.
Compare parsed steps and targets against `RULE-ux-links` and `RULE-ux-coverage` under `CAP-GOV-spec-rules`.
Retain the existing treatment of global actions and missing steps.

## 5. System Before & After Comparison

Document lookup locates the referring element. A content query would also locate the originating row,
its state change and its use case step. Verify an edit from one cell back to its Markdown source.

## 6. Formal Responsibility Impact and Maintenance

- **Domain.** The document model owns local identity. Test identical labels in different elements.
- **Design.** Project existing interaction cells through the graph model. Compare refreshed and rebuilt
  matrices. There is no second persisted matrix format.
- **Operations.** The source row identifies the authoring fix. Existing UX checks own contradictions.
  No separate operational response is needed.
