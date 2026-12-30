---
id: ADR-knowledge-english-queries
title: Choose English queries for Knowledge discovery
summary: "For Knowledge discovery, we use two English rewrites and reserve original fragments for exact matches, to give distinct English formulations a vote while accepting extra work for the agent."
status: accepted
created_at: 2026-12-30
---

# [ADR-knowledge-english-queries] Choose English queries for Knowledge discovery

## 1. Context & Problem Statement

Each distinct expansion can contribute a rank independently
(`CAP-DOCS-document-search#separate-expansion`, `CAP-SRCH-document-search#cross-query-score`).
A verbatim report can therefore influence the result even when its phrasing adds little.
Hybrid search supports English. Lexical evidence can include any language.

## 2. Decision Drivers

- Preserve the question across different English search terms.
- Retain exact spellings when useful and permitted.

## 3. Considered Options

- **Two English formulations with an optional exact fragment** (selected) costs another rewrite.
- **Original report and one rewrite** saves effort but always submits the report.

## 4. Decision Outcome

- The agent starts with a neutral English rewrite and a distinct English alternative even for English input. → `CAP-DOCS-docs-bundle#knowledge-lookup-guidance`
- Only where exact wording helps and disclosure is permitted, the agent can add the relevant original fragment as another query. → `CAP-DOCS-docs-bundle#knowledge-lookup-guidance`
- This gives the agent control over which inputs contribute without changing ranking or language support.

## 5. Consequences

The agent chooses terms carefully to avoid changing the question. Distinct inputs can still expand
to the same text. The choice does not establish a retrieval improvement.

## 6. Confirmation

Check the installed examples and Scout projections against `CAP-DOCS-docs-bundle#knowledge-lookup-guidance`.
