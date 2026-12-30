---
title: Keep hybrid search English-only
summary: "Read before changing hybrid search, embedding models, search metadata or query guidance. Agents handle the user's language and supply English search terms."
---

# Keep hybrid search English-only

Subject: english-search
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner chose to keep English as the only supported language for hybrid search and assigned query rewriting to the agent for future searches. For Knowledge discovery the owner replaced the default use of the original question with English rewrites and reserved original wording for cases that need it.

## Situation

A maintainer chooses an embedding model, changes retrieval or search metadata, evaluates a missed
result or writes instructions for agents searching on behalf of users who may ask in any language.

## Priority

Keep hybrid search English-only. When a user asks in another language, the agent supplies an English rewrite.
For Knowledge discovery, default to two English formulations even for English input.
Accept that the original query alone may miss relevant results. No bound on that loss was stated.

## Left open

Improve English embeddings, ranking and query expansion. For Knowledge, the agent can add a permitted
original fragment when its exact wording helps. For other searches the agent can include the original
wording alongside the English rewrite. Lexical matches on body text and glossary equivalents remain useful
in any language (`CAP-DOCS-document-search#fields`).

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. This includes offering multilingual hybrid search or moving translation into the search engine.

## Examples

- For a symptom reported in Korean, search Knowledge with a neutral English rewrite and a distinct
  English alternative (`CAP-DOCS-docs-bundle#knowledge-lookup-guidance`).
- If a registered Korean term identifies the symptom, add just that term when permitted.
- A miss on the Korean text alone does not establish a retrieval defect. A new multilingual model
  becoming available does not change the supported language.
