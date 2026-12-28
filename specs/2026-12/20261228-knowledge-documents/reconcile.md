---
reconcile_id: REC-knowledge-documents
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-search.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/system/designs/documents/DESIGN-document-graph-refresh/design.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261228-knowledge-entry-references.md
    resolution: modified
  - file: docs/reference/background/glossary.md
    resolution: modified
related_designs: [DESIGN-document-graph-refresh]
formal_docs:
  domain: "none: Source authority and addresses do not alter delivery request states or distribution entities."
  operations: "none: The docs commands add no model, installation, persistent store or recovery procedure."
---

# Knowledge documents reconciliation

The Host authorized three reference repairs in `ADR-knowledge-entry-references` and one project
glossary definition of Knowledge in addition to the ten targets of `PROP-knowledge-documents-target`.
`ADR-rule-references` already links back to the partial supersession. The ADR still uses the explicit key and existing rule ownership. Its positions trace points to the retained
rule ID `CAP-DOCS-document-model#positions`. No decision changed.

## Verification

- AC-01. The documents models, index and memo codec own the kind, line ranges, stable keys and
  citation offsets in `CAP-DOCS-document-model`. The two pivot fixtures exercise global lookup and
  namespace filtering under `CAP-DOCS-namespaces`. The kind table ends with knowledge as in
  `models/kinds.py` and the list order of `usecases/owners.py`. The browse and show use cases implement
  `CAP-DOCS-document-lookup` and `CAP-DOCS-contract-evidence`. The CLI reference gives examples and recovery.
- AC-02. The docs bundle templates and governance use cases implement the English metadata,
  evidence and placement checks in `CAP-DOCS-docs-bundle` and `CAP-GOV-spec-rules`.
  The guide and `CAP-DOCS-documentation-ownership` share the tested routing table. The project
  glossary defines the kind only. Neither a translated spelling nor a source can adopt project policy.
  In the material exercise, subtracting the trim offset applies to revision 1 only. Applying it
  to revision 2 would subtract twice. A Latin-script title such as “Point de rotation” still
  needs language review. A script check cannot establish English or source accuracy.
- AC-03. Promotion and selected deletions exercise the reference checker and its companion.
  `DESIGN-document-graph-refresh` explains the surviving document endpoint, key and loss reason from
  graph projection and the comparisons used by changes and detail. Its memo datasheet follows
  `repositories/memo.py` and the encoded round-trip example in `test_knowledge.py`. The search use case follows
  `CAP-DOCS-document-search` without altering multi-query ranking or the existing model routing in
  `OPS-search-mode-and-model-routing`. Only a non-writing memo scope changes explicit reads.
  The delivery and distribution domains keep their entities and transitions.

## Scope

No project glossary term from an external sample was adopted. `UC-find-the-right-documents`
keeps the same goal and actors. No screen or feature edge changed. The accepted blueprint
replacements keep the existing rule IDs. No applicable planned rule remains to promote.
Entrypoint review retains the existing command, graph, evidence, search, governance and bundle paths.
Add the memo codec to the design as the source of its layout. Other helpers, tests and templates
need no additional entrypoints.
The existing requests `PROP-knowledge-retrieval` and `PROP-knowledge-curation` own any later ranking,
browsing and collection work.
