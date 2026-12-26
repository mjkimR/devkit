# Unreviewed working notes for decomposition

Historical design candidate only. The owner selected the split, leaving the design to each child.

````markdown
---
id: PADR-intent-coverage-and-purpose
title: Trace Intent coverage separately from purpose
summary: "For planners tracing decisions, we combine declared file coverage with existing choice evidence and walk purpose links separately, to preserve applicability and provenance, accepting validation of patterns and parent links."
proposal: PROP-steering-and-intent-hierarchy

status: draft
created_at: 2026-12-26
---

# [PADR-intent-coverage-and-purpose] Trace Intent coverage separately from purpose

## 1. Context & Problem Statement

One trade-off can govern two paths and serve several goals. A tree duplicates records.
Ordinary citations do not distinguish adoption from supporting evidence.
A planner often knows a feature before knowing which files will change.

## 2. Decision Drivers

- Preserve explicit adoptions, mode boundaries, package grants and source passages.
- Explain every overlap and every purpose route from the same Markdown.
- Keep complete lookup available without an engine or a known filename.

## 3. Considered Options

- Use `Applies` and examples alone. Every extra feature has to repeat its adoption to expose overlap.
- Add file coverage and direct purpose links to the choice reader (selected). Authors maintain
  patterns and links once. The reader has to validate both.
- Also project Intent and passage nodes for Cypher. It can join immediate parents but adds another
  representation without reducing authoring work or covering a five-edge chain in one query.

## 4. Decision Outcome

Use separate authored relations because broad purpose alone establishes no local grant.

- Intent can declare file coverage independently of mode. → `CAP-DOCS-document-model` the **Intent path declarations** draft (MAY).
- Explicit record links describe a directed acyclic graph of purposes. → `CAP-DOCS-document-model` the **Declared purposes** draft (MUST).
- A reader retains every matching reason for a selected passage. → `CAP-DOCS-document-lookup` the **Combined selection** draft (MUST).
- Purpose traversal is complete without a graph engine. → `CAP-DOCS-document-lookup` the **Purpose explanation** draft (MUST).

`ADR-intent-records` §4 still governs all required sections and sourced statements.
`ADR-purpose-grouped-docs` §4 already admits scoped selection from the owner.
`ADR-document-graph-projection` §4 continues to govern graph queries.

## 5. Consequences

Authors keep one record through area moves. They must check selectors when code moves.
A record-level link says what the record serves. It makes no independent claim about a sentence.
A future demand for multi-document joins can be evaluated against the same fixture.

## 6. Confirmation

Compare path and no-file fixture results in
`packages/devkit-docs/tests/integration/features/documents/test_choices.py`.
Exercise shared ancestors, malformed links, planned parents, cycles, conflicts and namespace
visibility with and without the optional engine. Recheck `devkit docs graph schema`.

````
