---
reconcile_id: REC-document-content-graph
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/decisions/2026-12/20261222-ux-interaction-occurrences.md
    resolution: modified
  - file: docs/development/reference/docs.md
    resolution: modified
  - file: docs/designs/documents/DESIGN-document-interactions/design.md
    resolution: modified
related_designs: [DESIGN-document-interactions]
formal_docs:
  domain: "none: services/ux.py reads the existing UX element and use case step. The suffix is document-local syntax without an independent lifecycle."
  operations: "none: the new reads use the existing graph process and optional engine. Stale handles use the existing repeat-read remedy."
---

# Reconciliation of SPEC-document-content-graph

Compared c9b1eac2d0ad26913817b117150df17a929789d5 to f8e054f8d and the targets in PROP-document-content-graph-target.
The additional design records the identity exchanged across two CLI reads.

- CAP-DOCS-document-model owns optional keys, identity and row evidence. The reader, projection and
  refresh tests check resolution, visibility and reproduction from captured texts.
- CAP-DOCS-document-lookup owns matrix grouping, paging, handle validation, text and query vocabulary.
  The worked fixture and native engine tests compare occurrences and feedback. The docs command
  reference shows both reads and the follow-up query.
- CAP-DOCS-docs-bundle owns the authoring example. The guidance test and clean sync cover delivery.
- ADR-ux-interaction-occurrences changes only the four traces. No applicable planned marker, screen,
  use case, object register, glossary term, open source feedback or deferred deliverable changed.
- DESIGN-document-interactions records the occurrence key from services/content.py and the route token
  from services/matrix.py. The worked read verifies the example and its detail. The stored baseline
  in DESIGN-document-graph-refresh stays unchanged.
- ARCH-05-1-containers and ARCH-05-2-components retain the same package and feature responsibilities.
  Governance imports the documents API and still owns agreement and coverage policy.
