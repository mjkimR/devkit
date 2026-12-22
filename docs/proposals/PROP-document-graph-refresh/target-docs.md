---
id: PROP-document-graph-refresh-target
title: Living Spec targets for document-graph-refresh
status: draft
proposal: PROP-document-graph-refresh
created_at: 2026-12-22
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/gate/CAP-GATE-commit-gates.md
  - file: docs/development/reference/docs.md
  - file: docs/development/reference/gate.md
  - file: docs/designs/documents/DESIGN-document-graph-refresh/design.md
---

# [Blueprint] PROP-document-graph-refresh — Refresh document relationships from Git changes

## 1. System Capabilities Plan

### `CAP-DOCS-document-model` §3.4 — draft additions

1. **Graph snapshot equivalence**: WHEN refreshing a graph, the reader MUST return the same relationships, citation counts, locations and unresolved reasons as a clean build of the requested inputs.
2. **Invalid graph baseline**: IF a cache cannot be matched to its inputs and extractor version, THEN the reader MUST discard that baseline.
3. **Graph publication**: WHILE a graph refresh is incomplete, readers MUST never observe a mixture of generations.

### `CAP-DOCS-document-lookup` — draft additions

1. **Relationship changes**: WHEN comparing snapshots, the report MUST separate location-only moves from additions, removals and changes to written targets, canonical destinations or resolution status.
2. **Repeated citations**: WHEN grouping repeated citations, the report MUST show a count for each distinct combination of source document, relation, written target and before-and-after resolution, including the source rule and target fragment when present.
3. **Snapshot citation detail**: WHEN a reader requests the evidence for a group, the report MUST expose each occurrence's source field and location in each applicable snapshot.

### `CAP-GATE-commit-gates` — draft addition

1. **Staged graph verification**: WHEN the graph check runs at commit time, it MUST verify the staged snapshot without modifying the index or working files.

## 2. Use Cases Plan

An agent checks a staged deletion after restoring the target in the worktree. Only the index comparison
shows the missing target. Existing viewer interactions stay unchanged.

## 3. Architecture & Decision Impact

Use the installed document provider for snapshot interpretation. Keep the gate independent of the graph
engine. Review the separate cache against `ADR-document-system` before choosing its invalidation protocol.

## 4. Development Conventions & Governance

Describe snapshot selection, cache recovery, grouped changes and citation detail in `docs/development/reference/docs.md`.
Describe the check trigger and failure remedy in `docs/development/reference/gate.md`.

## 5. System Before & After Comparison

Compare fresh and incremental projections using small fixtures. Moving a citation changes its location
only. Reassigning an alias changes its destination even when the citing document stays untouched.

## 6. Formal Responsibility Impact and Maintenance

- **Domain.** The document model retains ownership of resolution. Test unchanged sources against a moved target.
- **Design.** The proposed document graph refresh design owns the cache datasheet, generation identity,
  invalidation and recovery algorithm. Verify interrupted publication against the declared storage layout.
- **Operations.** Recovery rebuilds from the selected input through the document command. Test a corrupt cache.
  No external service or separate escalation route is introduced.
