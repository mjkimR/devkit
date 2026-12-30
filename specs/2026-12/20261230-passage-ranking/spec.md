---
id: SPEC-passage-ranking
title: Rank document search results with passage evidence
summary: Use titles, summaries, headings, passages and references to improve document and Knowledge retrieval while keeping scoped pins, glossary expansion and per-query evidence.
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DOCS-document-search, CAP-SRCH-document-search]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-passage-ranking] Rank document search results with passage evidence

## 1. Problem Statement & Motivation

An agent can miss the section answering its question when loosely related words occur throughout a longer document.
The independent English queries in `MAT-agent-search-trials` showed a gain from heading and passage matches.

## 2. User Stories

- **US-1**: As an agent, I want focused answers and relevant Knowledge in the first three results while retaining evidence for each query.

## 3. Non-Goals

1. **Scope Excluded**: Changing glossary expansion, adding public CLI modes, rewriting agent instructions or changing other search consumers.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Prefer focused evidence
- **Given** scoped documents with otherwise comparable hybrid evidence
- **When** one has the requested terms together under a matching heading
- **Then** it precedes a document with scattered matches. Compare top-three retrieval with hybrid on the 50 recorded questions.

### [AC-02] Preserve retrieval boundaries
- **Given** repeated query expansions, an exact ID and an excluded document
- **When** an agent searches with explanations and a limit
- **Then** the eligible pin appears once before ranked results, the excluded document has zero hits and each distinct expansion votes once.

### [AC-03] Keep modes and Knowledge usable
- **Given** scoped Knowledge pages or entries
- **When** searching by meaning or exact address
- **Then** hits keep canonical addresses. Check the eight current page targets within the first three.
  Lexical and dense searches retain their rankings. Missing explicit hybrid dependencies still report SEARCH_EXTRA_MISSING.
