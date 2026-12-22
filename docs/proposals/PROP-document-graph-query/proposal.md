---
id: PROP-document-graph-query
title: Query document relationships with read-only Cypher
summary: "Let agents trace bounded paths between documents and inspect the Markdown citations behind each result."
status: draft
created_at: 2026-12-22
target_area: capabilities/documents/
priority: high
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-document-graph
boundaries:
  owns:
    - docs/capabilities/documents/
    - docs/development/reference/docs.md
    - packages/devkit-docs/
    - uv.lock
    - docs/architecture/
    - docs/decisions/
  excludes:
    - scripts/affected_tests.py
    - extensions/devkit-viewer/
    - packages/devkit-agt/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-document-graph-query] Query document relationships with read-only Cypher

## 1. Background & Hypothesis

An agent reviewing a change to `CAP-DOCS-document-model` needs to identify its direct and indirect readers
and explain why each belongs in the review. `CAP-DOCS-document-lookup` §3.3 groups a single hop by partner.
The index retains the individual citations (`packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py:402`).
The viewer resolves incoming links separately (`extensions/devkit-viewer/frontend/src/features/document/references.ts:127`).

A discoverable graph schema and bounded read-only Cypher should let an agent answer that question in one
query while retaining the authored evidence. Compare the answer with repeated reference lookups on the same
snapshot. Use the embedded engine trial in `MAT-document-graph-engines` as the starting point.

## 2. Technical Spike Questions

- **Q1.** Which labels, relationship types and parameters let an agent discover the schema and ask for a
  three-hop path without knowing the storage layout? Measure calls, output size and missed citations.
- **Q2.** Can GraphQLite run as an optional dependency on Linux and macOS with Python 3.12?
  Check runtime SQLite compatibility, read-only enforcement, cancellation and result limits on the full corpus.
- **Q3.** Which shared representation preserves grouped counts, ambiguous aliases and dangling references
  across CLI and viewer fixtures? Verify cold rebuild cost before optimizing refresh.

## 3. Proposed Design & Impact

Use the document model in `CAP-DOCS-document-model` as the authority for identity and references.
Store each occurrence with its written target, field, location and optional rule fragment. Resolve a unique
canonical target separately. Keep repeated citations distinct and preserve unresolved reasons. Treat alias
resolution as identity lookup. Keep supersession distinct from citation and support explicit history and
namespace filtering. A mention alone does not establish a dependency.

Start with GraphQLite 1.0.0 behind a repository in the existing documents feature. Build from Markdown on
demand. Let agents inspect the schema and run parameterized read-only Cypher through a use case.
This example binds `$id` to the document under review and finds its readers up to three hops away.

```cypher
MATCH p = (d:Document)-[:REFERENCES*1..3]->(:Document {id: $id})
RETURN DISTINCT d.id, length(p) AS hops
ORDER BY hops, d.id
LIMIT 50
```

Return bounded results with stable identifiers and a way to retrieve each source location. Enforce read-only
access at the storage boundary. Restrict external I/O and bound work separately from the row limit.
Compare duplicate, cyclic, ambiguous, archived and missing references against existing lookups. Keep
`docs refs`, `docs show` and rules usable when the optional engine is absent.

**Scope excluded.** No GraphQL, service, viewer rewrite, Git refresh, or source analysis. Code links end at
declared paths and evidence from `CAP-DOCS-contract-evidence`. Reuse existing feature dependencies only.

## 4. Lifecycle & Retirement Criteria

Proceed when the sample and repository-wide comparisons preserve citation locations and existing lookup
results, and rejected writes leave the graph unchanged on both platforms. Revisit the engine if those checks
fail. Disabling the optional query interface must leave all Markdown and ordinary lookup commands usable.
