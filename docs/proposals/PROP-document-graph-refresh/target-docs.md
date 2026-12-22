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

Draft additions to `CAP-DOCS-document-model` §3.4 for the derived graph:

1. **Graph snapshot equivalence**: WHEN refreshing a graph, the reader MUST return the same relationships, source locations and unresolved reasons as a clean build of the requested inputs.
2. **Invalid graph baseline**: IF a cache cannot be matched to its inputs and extractor version, THEN the reader MUST discard that baseline.
3. **Graph publication**: WHILE a graph refresh is incomplete, readers MUST never observe a mixture of generations.

Draft addition to `CAP-DOCS-document-lookup`:

1. **Graph change report**: WHEN comparing two snapshots, the report MUST distinguish changed destinations from moved citation locations.

Draft addition to `CAP-GATE-commit-gates`:

1. **Staged graph verification**: WHEN the graph check runs at commit time, it MUST verify the staged snapshot without modifying the index or working files.

## 2. Use Cases Plan

An agent checks a deletion against both the worktree and index. Existing viewer interactions stay unchanged.

## 3. Architecture & Decision Impact

Use the installed document provider for snapshot interpretation. Keep the gate independent of the graph
engine. Review the separate cache against `ADR-document-system` before choosing its invalidation protocol.

## 4. Development Conventions & Governance

Describe snapshot selection, cache recovery and comparison output in `docs/development/reference/docs.md`.
Describe the check trigger and failure remedy in `docs/development/reference/gate.md`.

## 5. System Before & After Comparison

A fresh projection is the reference result. Compare it with an incremental refresh after a rename,
alias collision, deletion, target restoration and staged-only edit. Compare warm and cold latency separately.

## 6. Formal Responsibility Impact and Maintenance

- **Domain.** The document model retains ownership of resolution. Test unchanged sources against a moved target.
- **Design.** The proposed document graph refresh design owns the cache datasheet, generation identity,
  invalidation and recovery algorithm. Verify interrupted publication against the declared storage layout.
- **Operations.** Recovery rebuilds from the selected input through the document command. Test a corrupt cache.
  No external service or separate escalation route is introduced.
