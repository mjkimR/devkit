---
id: ADR-ux-interaction-occurrences
title: Trace UX actions through interaction occurrences
summary: For agents tracing actions, we derive matrices and Cypher links from each UX interaction to preserve exact row evidence, accepting explicit local keys for item-level tracing.
proposal: SPEC-document-content-graph
status: accepted
created_at: 2026-12-22
---

# [ADR-ux-interaction-occurrences] Trace UX actions through interaction occurrences

## 1. Context & Problem Statement

A citation identifies a document. It cannot say which control opened it or what the reader saw.
Two rows can share a trigger, step and destination while promising different feedback.

## 2. Decision Drivers

- Keep the evidence a reviewer needs to explain a route.
- Preserve existing UX tables and avoid maintaining two sets of links.
- Keep ordinary graph navigation available without the Cypher engine.

## 3. Considered Options

- Join citations by target and trigger. This loses which feedback belongs to each action.
- Maintain a second matrix in Markdown. Every changed interaction would require a matching edit.
- Project each row once (selected). Item-level tracing requires an explicit association, but unkeyed
  rows remain useful and an agent can open every source.

## 4. Decision Outcome

Use the authored interaction as the common evidence for both presentations.

- Each interaction keeps its own source and cells. → `CAP-DOCS-document-model` the **Interaction provenance** draft (MUST).
- Only an unambiguous key in the owning element identifies a content item. → `CAP-DOCS-document-model` the **Content identity** draft (MUST).
- Matrices and Cypher use the same rows. → `CAP-DOCS-document-lookup` the **Interaction views** draft (MUST).
- A matrix cell can be traced to every source. → `CAP-DOCS-document-lookup` the **Matrix traceability** draft (MUST).

## 5. Consequences

An author can add an item key without revising unrelated rows. A missing key limits the answer
to the source element. A row move can invalidate a detail handle. The disposable projection in
`ADR-document-graph-projection` and citation baseline in `ADR-document-graph-refresh` retain their roles.

## 6. Confirmation

Compare the two routes to `UX-read-supporting-artifact` in each matrix and Cypher. Expand their
feedback, then remove one row and compare against rebuilding. Check a duplicate key never selects
an arbitrary item.
