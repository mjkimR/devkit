---
id: PROP-knowledge-retrieval
title: Find knowledge by symptom, term and topic
summary: "Expand terms within their context and rank individual glossary entries and knowledge pages against the task."
status: draft
created_at: 2026-12-28
target_area: behavior/capabilities/documents/
priority: high
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-external-knowledge
depends_on: [PROP-multi-query-search, PROP-knowledge-documents]
boundaries:
  owns:
    - docs/behavior/capabilities/documents/
    - docs/reference/development/reference/docs.md
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/tests/unit/features/documents/
    - packages/devkit-docs/tests/integration/features/documents/
  excludes:
    - packages/devkit-dist/src/devkit_dist/features/search/
    - packages/devkit-development/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-knowledge-retrieval] Find knowledge by symptom, term and topic

**Purpose.** Help agents find industry knowledge when the user knows the symptom but lacks the term.
Combine rewritten queries with glossary expansion so agents can search across languages.
Assumed: A hit for the right word in the wrong field still leaves the agent without a usable answer.

## 1. Background & Hypothesis

A player sees a character's feet jump after a sprite is trimmed. An agent needs to discover *trim offset*
before it can ask which coordinate assumptions apply. A bare query for *pivot* could mean either character
placement or equipment rotation.

Under `CAP-DOCS-document-search` §3, glossary expansion appends matching word clusters and dense search
uses the document ID and English summary. The search ranks and deduplicates by path
(`packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py:113-140,184-203`).
That would collapse distinct definitions in one topic glossary. We expect symptom descriptions in
`when` and separate entry matches to improve discovery. The trial below tests that hypothesis.

## 2. Technical Spike Questions

- Does ranking each `when` separately improve discovery enough to justify the extra embeddings per call?
- How often does a local multilingual model recover relevant entries missed by English rewrites and scoped
  synonyms? What does it cost on a cold start?

## 3. Proposed Design & Impact

Use the identities from `PROP-knowledge-documents` and the independent queries, fusion and final limit
from `PROP-multi-query-search`. Keep the Knowledge field and vocabulary policy in devkit-docs.

```bash
devkit docs knowledge
devkit docs terms pivot --topic animation
devkit docs search "여백을 자르면 발이 흔들림" --kind knowledge --topic animation \
  --query "feet shift after trimming transparent sprite margins" --limit 5 --explain
```

### Browse and expand

- Show a bounded overview of topics and counts. Let `devkit docs terms` list terms or look up a spelling.
  Return the topic, meaning and address of each sense. Apply namespace and topic selection before expansion.
- Read the project and selected namespace `glossary.yaml` files under `CAP-DOCS-document-search` §3.
  Derive topic vocabulary from page titles and `terms` plus multilingual names in optional `glossary.md` entries.
  Keep the project dictionary distinct from external definitions.
- Preserve the original query and each supplied rewrite. Expand matching synonyms once within the relevant
  sense. Without a topic, keep ambiguous senses separate and expose their topics. Follow `related` on demand.
  Never feed expansions back into the dictionary.

### Rank and inspect

Use BM25 over names, terms, descriptions, situations and body text. For dense retrieval start with one English
representation per page combining `summary` and `when`. For a short entry use its own English term and definition.
Keep translated spellings available to lexical search. Preserve the mode reporting and missing-model behavior
of `CAP-SRCH-document-search` §2, including lexical fallback in auto mode.

Use a standalone page ID or a glossary entry's full ID and fragment as the result key. Combine repeated
matches for the same key before the final limit. Return the matching section, a short reason and a source
pointer. With `--explain`, show the contributing query ranks and expansions. Keep text and JSON consistent.
Build these views in memory for each invocation. Write no catalog, parse memo, search index or vector cache.

### Comparative trial

Label relevant entry and page addresses before running the trial. Include Korean symptoms with English rewrites,
literal English terms, translated synonyms, ambiguous pivots and unrelated queries. Hold the corpus and limit fixed.
Compare single-query BM25, then add scoped expansion, independent rewrites and hybrid ranking in turn.
Compare combined and separate situation embeddings. Include a local multilingual alternative if available.

Report hit rate at five, first relevant rank, wrong-sense hits, cold and repeated invocation times, peak memory
and output tokens per query group. Record model, corpus revision and token counter. Prefer the simpler option
when extra computation fails to recover missed answers. Report untested variants explicitly.

## Non-Goals

- Changing the shared fusion algorithm or the Knowledge authoring schema.
- Defining agent workflows or calling a remote model.

## 4. Lifecycle & Retirement Criteria

At handoff carry the query cases, measured tradeoffs and selected field policy into the specification.
Retire the draft through the proposal lifecycle. A rollback can remove the retrieval commands and field
policy while keeping authored pages and direct references intact.

## Acceptance Criteria

### [AC-01] Recover a symptom across languages

Run the example against a fixture containing a trim-offset page and unrelated animation entries.
The intended page appears once among at most five hits. The result identifies the matching situation and
points to the source. Verify the lexical path without the optional model and the hybrid path with it installed.

### [AC-02] Keep meanings distinct

An unscoped pivot lookup shows both senses. An animation filter excludes the equipment sense from results
and expansion. Two matching entries from a single glossary retain distinct fragments. A second query matching
one of them adds no duplicate.

### [AC-03] Read the latest source without an index file

Run overview, term lookup and search with index and memo writes monitored. Change one entry and run again.
Verify the revised result, stable ordering on unchanged inputs and zero index or memo writes in both runs.
