---
id: PROP-multi-query-search
title: Combine multiple document queries into one ranked result
summary: "Search independent formulations together and return a bounded set of distinct hits."
status: draft
created_at: 2026-12-28
target_area: behavior/capabilities/search/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-external-knowledge
boundaries:
  owns:
    - docs/behavior/capabilities/search/
    - docs/behavior/capabilities/documents/
    - docs/reference/development/reference/
    - packages/devkit-dist/src/devkit_dist/features/search/
    - packages/devkit-dist/tests/
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/tests/
  excludes:
    - packages/devkit-dist/src/devkit_dist/features/distribution/
    - packages/devkit-development/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-multi-query-search] Combine multiple document queries into one ranked result

**Purpose.** Coding agents can search for a symptom and its possible technical names together, even when
one formulation misses the relevant document. They receive one ranked list of distinct results within
the requested limit. Returning separate lists would leave the agent to reconcile overlapping evidence.

## 1. Background & Hypothesis

`devkit docs search` joins positional words into one string
(`packages/devkit-docs/src/devkit_docs/features/documents/cli/search.py:85-94`).
Hybrid search fuses the lexical and dense rankings for that string
(`packages/devkit-dist/src/devkit_dist/features/search/services/index.py:77-105`).
Independent rankings could recover a document that uses only one formulation.
A common but weak match across several queries could also displace a strong match from one.

## 2. Technical Spike Questions

- On labeled symptom, synonym and exact lookup examples, how does fusion compare with a single joined query
  and the original symptom alone? Measure relevant results in the first five and the rank of the first useful hit.
- How much time and peak memory do complete rankings require as the number of rewrites grows?
  Compare one invocation with separate calls over the same candidates.

## 3. Proposed Design & Impact

```sh
uv run devkit docs search "feet shift between frames" --query "sprite trim offset" --query "frame alignment" --mode hybrid --limit 5
```

1. Keep the joined positional query. The agent supplies each rewrite through a separate `--query`.
   Reject a blank member before searching. Keep the first copy of each trimmed query.
2. In `devkit-docs`, apply the same kind, history and namespace filters to every query.
   Whenever `--query` is present, supply a reader to every document load, even if queries collapse to one.
   This keeps the parse memo at `.devkit/transient/docs/document-index.json` read-only
   (`CAP-DOCS-document-model#built-per-load`, rules 1–4). Ordinary positional search keeps its default loader.
   Check pins against each original query. Expand each query independently with the selected glossaries.
   Collapse identical expanded strings before ranking. Preserve the original queries for explaining pins.
3. In `devkit-dist`, reuse one in-memory `SearchIndex`, resolved mode and set of document vectors.
   Compute each complete ranking with the selected similarity floor. In hybrid mode, fuse lexical and dense
   ranks within each query first. Give each hit key at most one rank per formulation.
4. For multiple rankings, sum `1 / (60 + rank)` per key across lists using reciprocal rank fusion
   (`packages/devkit-dist/src/devkit_dist/features/search/services/fusion.py:7-19`).
   Ranks start at one. A missing hit adds zero. Break ties by key. A single ranking keeps its original scores.
   The caller supplies keys so two independently searchable glossary entries can share a file.
5. Return distinct pins first in query order, breaking ties by key. Skip those keys in the fused list.
   Apply `--limit` once, including pins. Report resolved mode in text and JSON.
   Offer `--explain` for the contributing query ordinals, ranks and pin reasons of returned hits.

## Non-Goals

- Changing playbook discovery or defining the Knowledge schema.
- Calling a language model or remote service for rewrites, or maintaining a persistent search index.

## 4. Lifecycle & Retirement Criteria

Carry the ranking policy into `CAP-SRCH-document-search` §2 and the CLI behavior into
`CAP-DOCS-document-search` §§3–4 at delivery. Retire the draft through handoff or rejection.
If the evaluation exposes a relevance regression, keep the examples and revisit fusion before adoption.

## Acceptance Criteria

### [AC-01] Preserve one-query behavior

Compare a positional query with the same words passed separately under `CAP-DOCS-document-search` §4.1.
Keep scores, order, pins and output identical. Repeating that query adds no voting weight.
A blank extra query fails with `ARGUMENT_INVALID` and produces no result list.

### [AC-02] Rank before limiting

Given complete rankings `[A, B]` and `[C, B]`, a limit of one returns B.
A limit of zero returns B, A, C once each. An exact match for C takes precedence within the same limit.
Verify that a filtered document cannot reappear through a rewrite or pin.
Two distinct entry keys in one file remain separate. Explain their contributions in text and JSON.

### [AC-03] Share work only inside the invocation

Observe one corpus encoding for multiple hybrid queries and none for lexical search.
Check that the multi-query path writes no index files and sees a changed source on the next call.
Run with a missing parse memo and with a stale one. Verify the first stays absent and the second stays untouched.
With the search extra absent, `auto` reports lexical mode and explicit hybrid fails as in
`CAP-SRCH-document-search` §2. An empty ranking contributes no votes.
