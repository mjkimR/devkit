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

A discoverable schema and bounded read-only Cypher should give the agent enough context to choose what
to read next and explain why. Reuse the engine findings in `MAT-document-graph-engines`.

## 2. Technical Spike Questions

- **Q1.** Can an agent discover the schema and follow a direct and an indirect reference without knowing
  the storage layout? Which source passages explain why the documents merit review?
- **Q2.** Can GraphQLite run as an optional dependency on Linux and macOS with Python 3.12?
  Check runtime SQLite compatibility, read-only enforcement, cancellation and result limits with small fixtures.
- **Q3.** Which shared representation preserves grouped counts, ambiguous aliases and dangling references
  across CLI and viewer fixtures?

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

Use one change to `CAP-DOCS-document-model` for a short walkthrough. Have the agent name the documents
it would open first, show a direct and an indirect path, and point to the citations behind its choices.
The reviewer checks those passages and judges whether the result gives enough context to start the review
without mistaking a mention for a dependency. A brief verdict and any concrete gap in the existing review
are sufficient. Stop there if the starting context is adequate. No repeated agent runs, timing targets or
token accounting are required.

Keep correctness checks separate. Use fixtures to verify citation locations, compatibility with existing
lookups and rejection of writes on both platforms. Disabling the optional query interface must leave all
Markdown and ordinary lookup commands usable.
