---
reconcile_id: REC-knowledge-retrieval
status: resolved
targets:
  - file: docs/behavior/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-search.md
    resolution: modified
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: guides/MIGRATION.md
    resolution: modified
formal_docs:
  design: "none: The documents projection uses the existing generic ranking API and changes no viewer handles."
  domain: "none: Entries retain explicit keys, extents, source schema and global parent identity."
  operations: "none: Reads introduce no persisted data, service or deployment step. Existing diagnostics apply."
---

# Knowledge discovery

The mounted commands in devkit-docs and the integration checks in
`test_knowledge_lookup.py` and `test_knowledge_retrieval.py` cover the delivered blueprint.

- `CAP-DOCS-document-lookup` owns list selection, address validation, topic counts, spelling order
  and no-write behavior. The CLI and browse use case are its added entrypoints.
- `CAP-DOCS-document-search` owns topic validity, per-address ranking, expansion, pins and
  evidence. The existing search adapter and use case still own these operations.
- `UC-find-the-right-documents` covers checking the passage and limits. Sections 1g and 1h
  still direct agents to declared choices. The quick reference and migration guide distinguish
  address grouping from file inventories. No planned marker, waiver or deferred task applies.

- `CAP-DOCS-namespaces` and `CAP-HARN-command-mount` list both commands with existing
  namespace and paging defaults. The Host authorized the catalog correction during reconciliation.
  Entrypoint derivation also suggested a broad documents directory, package mount, tests and
  migration text. Keep the specific command and use-case entrypoints instead.

## Responsibility checks

- Design. `services/knowledge.py` derives passages from current source and indexed ranges.
  `usecases/search.py` supplies one metadata string per sense to the existing
  `CAP-SRCH-document-search` interface. Captured ranking inputs and installed hybrid results
  verify the boundary. The search and embedding inventory in `ARCH-05-2-components` stays accurate.
- Domain. `repositories/index.py` keeps the source snapshot in memory with existing entry ranges.
  `CAP-DOCS-document-model#entry-extent` and `ADR-knowledge-entry-references` §4 still govern
  identity. Alias, duplicate and heading-edit tests verify the retained grammar.
- Operations. Existing invalid-source warnings and model errors remain in the two capability
  interfaces. The fixture checks missing and invalid models, read-only memo use and source edits.
  No new catalog, model or recovery procedure is required.

## Feedback

The Host dismissed `FB-codex-moonshot-role-unavailable` after comparing runtime and projection
evidence. This records no repair. No direct-fix feedback remains.
