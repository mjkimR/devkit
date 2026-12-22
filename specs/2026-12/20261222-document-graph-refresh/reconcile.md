---
reconcile_id: REC-document-graph-refresh
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
  - file: docs/decisions/2026-12/20261222-document-graph-refresh.md
    resolution: modified
  - file: docs/development/reference/docs.md
    resolution: modified
  - file: docs/development/reference/gate.md
    resolution: modified
  - file: docs/designs/documents/DESIGN-document-graph-refresh/design.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
related_designs: [DESIGN-document-graph-refresh]
formal_docs:
  domain: "none: Projection reuses DocumentIndex canonical and alias resolution and the existing Node and Edge identities."
  operations: "none: GraphChangesUseCase reports local retries and comparison failures through the existing command boundary without a new service or escalation route."
---

# Reconciliation of `SPEC-document-graph-refresh`

At 3e67c825c586ee5cad688a83b3fda4c783e38a5b the documents feature implements all comparison scenarios. No target has a planned rule
or planned document delivered by the change. No deferrals, source feedback, support files or removals.

- `CAP-DOCS-document-model` owns clean equivalence, affected references and safe publication.
  The snapshot, reuse and cache integration fixtures cover the repository code.
- `CAP-DOCS-document-lookup` owns mode behavior, grouping, ordering, error and paging contracts.
  The CLI, use case and grouping service agree with the unit and E2E checks.
  `CAP-HARN-command-mount` lists the subcommand. The docs reference and package README
  demonstrate staged review. The gate reference shows opt-in use without a settings change.
  `UC-find-the-right-documents` covers discovery before editing and has no comparison step.
- `ADR-document-graph-refresh` replaces three draft traces with delivered rule IDs.
  `DESIGN-document-graph-refresh` records the manifest, generation format and handle derivation
  from graph_inputs.py, graph_cache.py and services/graph_changes.py. Recheck the generation
  and source reuse fixtures after extractor changes.
- Domain identity remains with DocumentIndex. The comparison retains the graph's physical endpoint
  identity even on duplicate names. The alias transfer fixture verifies this boundary.
- Operations remain with the existing CLI and `CAP-GATE-commit-gates`. Snapshot failure and clean
  disagreement use the existing advisory boundary. The refusal fixtures exercise those remedies.
- `ARCH-05-2-components` already assigns graph projection to documents and allows the existing
  commit-index dependency. No new package or feature edge. The command adds no viewer screen.
- Entrypoints retain the graph CLI and focus on the new use case and design mechanism. The command
  catalog and the ADR have no new source ownership. No test or unrelated helper is an entrypoint.
