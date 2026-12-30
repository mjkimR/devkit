---
reconcile_id: REC-passage-ranking
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-search.md
    resolution: modified
  - file: docs/behavior/capabilities/search/CAP-SRCH-document-search.md
    resolution: modified
  - file: docs/reference/development/reference/search.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
formal_docs:
  design: "none: The existing document use case supplies a local policy to the existing index. No component or dependency boundary moves."
  domain: "none: Passage scores are transient. The document model, identity and Knowledge addresses remain unchanged."
  operations: "none: No new model, cache, installation step, service or configuration is needed."
---

# Passage ranking reconciliation

`CAP-SRCH-document-search` covers the optional score callback in the search service index.
`CAP-DOCS-document-search` owns the document policy in the search use case and passage ranking service.
Both reference guides describe the same ordering. The use case and index remain the public entrypoints.
`UC-find-the-right-documents` retains the same actor steps and outputs.
`CAP-DOCS-document-model` retains metadata and memo behavior.
The implementation changes no planned rules or accepted decisions.

The original M pooled queries. This implementation preserves separate contributions and restricts
passage boosts to the first 60 hybrid hits per expansion. On the reused 421-document snapshot in
`MAT-agent-search-trials`, independent English pairs with glossary expansion reached 38/50 in the top
three versus 30/50, and without expansion 36/50 versus 32/50. Questions 11, 30 and 49 fell out of the top
three. The same questions informed tuning. This comparison cannot predict unseen retrieval quality.
