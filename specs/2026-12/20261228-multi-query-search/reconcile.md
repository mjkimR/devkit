---
reconcile_id: REC-multi-query-search
status: resolved
targets:
  - file: docs/behavior/capabilities/search/CAP-SRCH-document-search.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-search.md
    resolution: modified
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/reference/development/reference/search.md
    resolution: modified
formal_docs:
  design: "none: Batch ranking in SearchIndex produces in-memory evidence and retains existing identities. No new storage layout or graph mechanism."
  domain: "none: SearchDocument.id stays an opaque caller key and search_documents uses the existing workspace-relative path."
  operations: "none: SearchDocumentsUseCase keeps mode and the existing missing or invalid model advisories used for routing."
---

# Reconciliation of `SPEC-multi-query-search`

Compared implementation at d26fabcf49da6daf7f21a16a18920ad77a35a43a against a503639f672ce11c46ccd3812d37b302bb62c1c8.
All five targets of `PROP-multi-query-search-target` changed. No planned marker or planned
document appears in these targets, and no Intent, PADR, model, migration, feedback or
deferred delivery item requires a separate change.

## Behavior and ownership

- `CAP-SRCH-document-search` §2 owns ranking and order over caller IDs. Compare
  `packages/devkit-dist/src/devkit_dist/features/search/services/index.py` and
  `packages/devkit-dist/tests/integration/features/search/test_search_many.py`.
  The Python reference shows the same defaults, fields, ordinal gaps and lexical result.
- `CAP-DOCS-document-search` §§3–4 owns original and expanded inputs, reader selection,
  filters, pin precedence, error targets, final limit and both output shapes. Compare the
  `search.py` command and use case in `packages/devkit-docs/src/devkit_docs/features/documents/`.
  Keep the Query and Pinning rule IDs so existing evidence still resolves. The docs command
  reference shows the repeatable option and an explanation example.
- `UC-find-the-right-documents` extension 1a follows a chosen hit to its references.
  The installed-command test checks that the second member pins the trim guide.
  Choice discovery in 1g stays on its owner path under `ADR-direct-scout-discovery` §4.
- Entrypoints select the ranker service, document search command and existing search use case.
  Type declarations, re-exports and tests are secondary reading. The command remains attached
  to the use case alongside its existing choices entrypoint.

## Structural and operational checks

Both features remain in the existing layers under `ARCH-05-2-components`. The playbook
caller still uses SearchIndex.search. CLI sentinels and JSON stay on the existing boundary
under `ARCH-08-1-agent-output`. The strict supplied reader follows `ADR-document-system` §4.
No architecture or dependency change is required.

The implementation in the two search modules owns the local mechanism. The new order belongs
to the capabilities above. `DESIGN-document-interactions` concerns graph handling outside these
modules. The opaque-key and same-file-name cases retain distinct identities without adding
a domain concept or lifecycle. `OPS-search-mode-and-model-routing` still observes the resolved
mode, missing dependency fallback and invalid model errors. Batch integration tests exercise
these modes and no operational recovery or stored artifact changed.

## Outcome

At 55060789877dff57bf04909e9788c0f4c9f64e0a the default model and the
[Planning fixture](../../../docs/reference/materials/2026-12/20261228-multi-query-search/ranking.md)
reproduced all nine top-five lists. For the symptom, the original returned B C F D J, the
joined search returned A B F G J, and independent inputs returned A B J F C.
A received two first places from members 2 and 3. With the noisy rewrite the joined
search put A second and the batch put A first. The synonym case kept A first throughout.

Use one warmup and five timed runs per arm, a separate tracemalloc run, 550 candidates,
the same loaded model, hybrid floor 0.35 and OPENBLAS_NUM_THREADS=1. Compare search_many
to separate indexes on this head using single search and outer fusion at k=1. Both arms
produce all scored keys. With explanation they also serialize every contributing ordinal
and rank to JSON. Both outputs matched exactly. This excludes CLI startup, document I/O
and native allocations outside tracing. One query has no encoding savings.

| Members | Evidence serialized | Shared median ms | Separate median ms | Shared peak KiB | Separate peak KiB |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | No | 12.40 | 11.65 | 979 | 979 |
| 1 | Yes | 12.00 | 10.45 | 979 | 979 |
| 3 | No | 11.15 | 27.62 | 1016 | 1048 |
| 3 | Yes | 13.72 | 30.90 | 1016 | 1048 |
| 6 | No | 13.71 | 57.17 | 1006 | 1075 |
| 6 | Yes | 13.69 | 56.53 | 1006 | 1075 |
