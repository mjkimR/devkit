---
id: MS-document-graph
title: Trace document and content relationships from Markdown
summary: "Agents can follow references across documents and then into structured content. Each result points back to its source and can be reproduced from the same repository state."
status: done
created_at: 2026-12-22
depends_on: []
---

# [MS-document-graph] Trace document and content relationships from Markdown

## Goal

Help agents and reviewers choose which documents to open first for a change and explain why each matters.
Start with document references, then extend the same traversal to content such as a use case step or a UX
interaction. This advances bounded context and deterministic execution under `ARCH-01-introduction-and-goals`
§§2–3 while keeping local use free of a database service.

## Exit condition

- **Document relationships.** An agent can follow a bounded path in either direction and distinguish a
  mention from a declared dependency. Current references, historical context, supersession and unresolved
  targets remain distinct.
- **Review context.** A reviewer sees each repeated relationship once and can trace every citation to its
  location in Markdown. Different reasons to review the same document remain visible.
- **Reproducibility.** After an edit, move or deletion, the agent sees the same relationships and source locations
  as a clean rebuild of the selected snapshot. A missing local index costs time without losing authored facts.
- **Content relationships.** An agent can trace a user action from its content item through the relevant use case
  step to its destination. Authors can derive a relationship matrix without maintaining a second list of links.

## Non-goals

- **Scope excluded.** Code traversal stops at declared entrypoints and collected evidence. Import graphs,
  call graphs, a GraphQL API and a separately operated graph service are outside this theme.
- Markdown remains the source of record. Authors do not maintain a database or rewrite ordinary prose as nodes.

## Completion review

Decomposition: confirmed
Direct proposal work: confirmed
