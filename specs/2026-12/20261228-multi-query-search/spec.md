---
id: SPEC-multi-query-search
title: Combine multiple document queries into one ranked result
summary: Search independent formulations together and return a bounded set of distinct hits.
status: planned
created: 2026-12-28
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-multi-query-search] Combine multiple document queries into one ranked result

## 1. Problem Statement & Motivation

Handed off from proposal PROP-multi-query-search on 2026-12-28.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261228-multi-query-search`
- Target Docs Blueprint: `PROP-multi-query-search-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Coding agents can search for a symptom and its possible technical names together, even when
one formulation misses the relevant document. They receive one ranked list of distinct results within
the requested limit. Returning separate lists would leave the agent to reconcile overlapping evidence.

### 1. Background & Hypothesis

The CLI joins positional words into one string. Its search use case loads and filters documents, expands
that string and checks exact matches. A fresh search repeats that work. The ranker already caches vectors
for an index and combines lexical and dense ranks for one query. See [the measured comparison](../../../docs/reference/materials/2026-12/20261228-multi-query-search/ranking.md)
and the source locations in the Scout report (historical Git `e2adf635037e9d5a090fca9fea4e5fbfc00dbf57:docs/work/proposals/PROP-multi-query-search/envelopes/scout-01.yaml`).

For the sprite example the symptom alone missed the trim guide. Both a joined query and independent
queries found it first. Independent rankings also let the agent see which rewrite contributed, preserve
exact lookups and give a shared second choice a chance to beat unrelated first choices.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Combine multiple document queries into one ranked result so that system capabilities are extended.

## 3. Non-Goals

- Changing playbook search or SDD decision discovery. Keep entry and owner traversal for decisions
  under `ADR-direct-scout-discovery` §4, including retries.
- Defining Knowledge records, ingestion, retrieval integration or automatic rewriting.
- Introducing another model, external calls, persistent search data or a migration.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Preserve one-query behavior

For an agent using `devkit docs search`, compare one quoted phrase and separate positional words.
Without new options preserve scores, hit order, pins, notices and output in both formats
(`CAP-DOCS-document-search` §4, `global/intent/release-compatibility` Priority).
A whitespace-only positional query or extra member fails before loading with `ARGUMENT_INVALID`,
exit 2 and the offending target, without results. A negative limit still fails. No migration is required.

For the Python batch method compare `["sprite"]` with the single search for `"sprite"`.
A bare string where a sequence is expected, including the docs helper’s extra queries, raises
`ValueError` before ranking. Test the empty batch and a blank element too.

### [AC-02] Rank before limiting

For independent rankings [A, B] and [C, B], return B at limit one and B, A, C at zero.
One first place beats two eighth places. Verify rank contributions in text and JSON.
Repeat a trimmed query and expand two distinct inputs to the same string. Each case adds zero votes.
Changing a duplicate into a genuinely different expansion can change the order.
For the library, use two opaque keys for entries sharing one source and keep both.

For docs, let A, B and C denote valid candidate paths. Pin C from the first input and A from the second, also matching C again by alias.
Expect C at limit one and C, A, B without a limit. Test two paths sharing a file name,
a shared bundle anchor, a pin with no ranked match, and a glossary synonym equal to an ID.
Apply kind, namespace and history filters before pins and ranks. Compare default and explicit history
with a completed spec and ensure unselected glossaries cannot affect either results or errors.
Read `CAP-DOCS-document-search#candidates`, `CAP-DOCS-document-search#pinning`,
`CAP-DOCS-document-search#glossary-expansion` and `global/intent/spec-history` Priority first.
The agent can request history explicitly at the cost of considering older results.

### [AC-03] Share work only inside the invocation

For multiple queries observe one index and one corpus encoding in hybrid, none in lexical.
Include duplicate-only extras, no hits and errors. With a writable transient directory and absent,
stale or invalid memo, check no index creation, replacement or modification, even temporarily.
Edit a source between calls and compare with a fresh build. Keep ordinary positional loads unchanged.
Read `CAP-DOCS-document-model#built-per-load`, `CAP-DOCS-document-model#memo-writes`,
`ADR-document-system` §4 and `global/intent/documents-in-development` Priority.
Freshness can cost a repeated parse. The user in this task requires no generated indexes.

Under `CAP-SRCH-document-search` §2 verify missing extras and missing models select lexical in auto
and fail explicit dense and hybrid. A malformed model fails every loading mode. No partial list.
One empty ranking contributes nothing. All empty with no pins yields a successful empty list
and the resolved mode. Preserve warnings and strict exit behavior.

### [AC-04] Find the technical name

At the ranker boundary replay the labeled hybrid cases in [the comparison](../../../docs/reference/materials/2026-12/20261228-multi-query-search/ranking.md) at limit five. The agent
should recover the trim guide first for the symptom plus both rewrites, see which queries found it,
and compare with symptom alone and joined text. Separately run the exact ID fixture from the
comparison through docs search. Require the trim document alone at limit one, a null JSON score,
text score `-`, and member 2 with reason `id` in both formats.
Keep the model and candidates fixed. The user in this task chose agent rewriting and independent
hybrid searches. Rewrites and labels can evolve separately from the command. Check that playbook
search still uses the single-query ranking and that decision lookup still follows
`global/intent/direct-scout-discovery` Priority and `ADR-direct-scout-discovery` §4.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- Which matches deserve more weight? The [comparison](../../../docs/reference/materials/2026-12/20261228-multi-query-search/ranking.md) tests agreement near the top
  and incidental overlap further down. The choice below favors the former. Correlated bad rewrites can still win.
- What does sharing save? The spike measured warm hybrid ranking over fixed synthetic candidates.
  Development should replay those inputs with explanation on and off, record time and peak memory,
  and verify corpus encoding counts. Timing excludes process launch and document I/O.
- Could a passage scorer avoid misleading rewrites? See [the independent design and counterexample](../../../docs/reference/materials/2026-12/20261228-multi-query-search/20261228-multi-query-search-moonshot.md).

### 3. Proposed Design & Impact

```sh
uv run devkit docs search "feet shift between frames" --query "sprite trim offset" --query "frame alignment" --mode hybrid --limit 5 --explain
```

The agent keeps the reported symptom intact and supplies each English rewrite separately.
The blueprint `PROP-multi-query-search-target` defines the result, errors, limits and evidence.

#### Planning decisions

1. Extend the current docs command. Repeating calls multiplies corpus work, can observe different source
   revisions and makes agents implement their own ranking. Joining words loses the individual pin targets.
   The user's one-list requirement and the purpose of reducing repeated calls decide this choice.
2. Keep selection and pinning in docs. Apply the same scope to all queries and read the selected glossaries
   once. Use the supplied-reader path for every load when any `--query` is present, before deduplication.
   Safe memo reads are optional acceleration. Missing or stale entries cannot change results or trigger writes.
3. Extend the shared ranker with a batch operation. It knows only unique caller keys and strings.
   Candidate keys in docs stay workspace-relative paths. A separate caller can provide several keys
   from a single file. No file layout, schema or address syntax follows from this.
4. Use reciprocal rank fusion with **k = 1 between queries**. Keep **k = 60 inside hybrid**.
   Two second places beat one first place, while two eighth places lose. The higher constant fails the
   latter check. Best rank alone fails the former. Exact matches remain stronger than either score.
   Expose evidence on demand so an agent can identify misleading rewrites without paying for extra output
   on every call. These are local choices that can be revisited with labeled examples.

#### Reuse at delivery

- Extend `packages/devkit-dist/src/devkit_dist/features/search/services/index.py#SearchIndex` first.
  Reuse its `search` and `resolve_mode` and
  `packages/devkit-dist/src/devkit_dist/features/search/services/fusion.py#reciprocal_rank_fusion`
  with an explicit outer constant. Keep the default for current callers.
- Extend `packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py#search_documents`
  through its existing use case. Reuse that module's `load_glossary`, `expand_query`, `metadata` and
  `_matches_exactly` policy, and the existing CLI sentinel and JSON adapters. No new feature edge.

### 4. Lifecycle & Retirement Criteria

Carry the draft rules and examples in `PROP-multi-query-search-target` into their owners at delivery.
Retire this draft through handoff or rejection. If the labeled examples regress, keep the failing ranks
and revisit the outer score before shipping. The small trial establishes no general recall guarantee.

