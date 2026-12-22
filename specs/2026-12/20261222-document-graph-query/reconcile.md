---
reconcile_id: REC-document-graph-query
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/development/reference/docs.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
  - file: docs/decisions/2026-12/20261222-document-graph-projection.md
    resolution: modified
  - file: docs/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
formal_docs:
  design: "none: The graph reader writes only private per-call files and exposes opaque handles. The lookup contract covers stable ordering and identity."
  domain: "none: Edges project existing indexed references, prerequisite fields and decision entries described in the document model."
  operations: "none: The optional reader has no daemon or retained state. CLI errors and installation guidance route to existing lookup recovery."
---

# Reconciliation of `SPEC-document-graph-query`

## Source and ownership

- `CAP-DOCS-document-model` owns projection identity and resolution. The documents feature's
  `repositories/graph.py` projects index occurrences including replacement evidence.
  `services/graph.py` derives handle identity from the view, directed key and ordered occurrences.
  The projection fixture compares every partner in both directions and five supersession entries.
- `CAP-DOCS-document-lookup` owns order, truncation, stale evidence and refusal. Its original
  namespace rule now permits filtering a graph view after global resolution, keeping the existing ID.
  `CAP-DOCS-namespaces` records the graph default. `UC-find-the-right-documents` extends the
  existing lookup flow. The Host authorized these last two exact additions to the blueprint to
  keep command lists and namespace defaults consistent.
- `ARCH-05-1-containers` names the optional dependency. `ARCH-05-2-components` places the
  isolated reader in documents. The use case resolves the seed and selects the namespace through
  the existing service, keeping the repository independent of services. The reader in
  `repositories/cypher.py` receives separate bindings after `services/cypher.py` parses the
  statement. Its private directory, database and response expire together. No migrations apply.
- `CAP-HARN-command-mount` lists the new command. The package README and docs reference
  cover installation, syntax and recovery for `DOCS_GRAPH_ENGINE` and `DOCS_GRAPH_TIMEOUT`.
  A fresh installation without the extra retained ordinary lookup, schema, paths and detail.
- `ADR-document-graph-projection` now cites the delivered rule IDs. The decision is unchanged.
  No planned marker in the targets describes a delivered rule. No changes to unrelated planned
  direction, the existing viewer or the deferred content and refresh proposals.

## Verification

The graph-disabled baseline groups the two mentions on one line as one partner.
The graph preserves that count on a single hop and returns both columns and exact character spans
when expanded. The four-hop fixture stops at three and keeps duplicate edges. Interruption and
timeouts release the child and discard incomplete output. A large fan-out can exhaust the execution
budget even with LIMIT. Use a narrower seed or a shorter path.
