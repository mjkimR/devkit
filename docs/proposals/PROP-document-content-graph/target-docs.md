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
4. **Interaction destination**: WHEN reading a target cell, the graph MUST distinguish an empty cell, a terminal action, an unresolved ID and a resolved destination.
5. **Global action**: WHEN an interaction declares a global action, the graph MUST retain its reason without assigning a use case step.

Draft addition to `CAP-DOCS-document-lookup`:

1. **Route distinction**: WHEN summarizing interactions with the same trigger and destination, the graph MUST keep each source element visible.
2. **Matrix traceability**: WHEN returning a populated matrix cell, the query MUST provide access to every contributing source row.

Draft addition to `CAP-DOCS-docs-bundle`:

1. **Content authoring example**: The UX writing guidance SHOULD show how to associate a repeated action with its source content item.

## 2. Use Cases Plan

Use the two routes in `PROP-document-content-graph` §1 as fixtures for `UC-read-formal-document` step 5.
The use case, UX documents and object register remain unchanged.

## 3. Architecture & Decision Impact

Reuse the UX parser under the current direction in `ARCH-05-2-components`. Keep descriptive fields on
the occurrence. Reserve independent nodes for content with a stable key and a traversal use.

## 4. Development Conventions & Governance

Add a content query example and its matrix projection to `docs/development/reference/docs.md`.
Compare parsed steps and targets against `RULE-ux-links` and `RULE-ux-coverage` under `CAP-GOV-spec-rules`.
Retain the existing treatment of global actions and missing steps.

## 5. System Before & After Comparison

Document lookup locates the referring element. A content summary adds the step and transition.
Following a source row reveals its feedback and the exact authored cells.

## 6. Formal Responsibility Impact and Maintenance

- **Domain.** The document model owns local identity. Test identical labels in different elements.
- **Design.** Project existing interaction cells through the graph model. Compare refreshed and rebuilt
  matrices. There is no second persisted matrix format.
- **Operations.** The source row identifies the authoring fix. Existing UX checks own contradictions.
  No separate operational response is needed.
