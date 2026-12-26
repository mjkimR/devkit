---
reconcile_id: REC-incomplete-document-scan
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
formal_docs:
  design: "none: The live directory walk adds diagnostics without changing the index structure, memo format or dependency graph."
  domain: "none: Namespace membership, identity and request ownership retain their existing definitions."
  operations: "none: The existing lookup warning and retry protocol covers restoring access to a source."
---

# [REC-incomplete-document-scan] Document traversal diagnostics

At c34dccd92, the live index reports traversal errors through the existing warning mechanism.
`CAP-DOCS-document-lookup` §3.1 and the code table describe usable results, warning selection and
the empty-root exception. The common rules for strict exit and the choice rule in §3.11 still apply.
The index uses the same document paths and parse memo. The independent file-list loader has no traversal.

`NamespaceScope` uses the existing membership of registered roots and readable bundle anchors
(`CAP-DOCS-namespaces` §3.2). No ownership changes affect `INV-request-ownership`.
The minimal guarantee and partial-selection extension of `UC-find-the-right-documents` still apply.
The Host assigned the supporting `DOCS_DOCUMENT_INVALID` row in `CAP-DOCS-document-model` to the separate
guide Unit. This Unit changes only the lookup capability. It has no planned markers or outstanding work.

The 12 cases in `test_scan.py` check warning codes, usable rows, strict status and namespace selection.
The existing command and use case entrypoints reach the shared reader. The two repository helpers
and the regression test are internal. Listing already has its CLI entrypoint, so the browse implementation
adds no separate starting point.
