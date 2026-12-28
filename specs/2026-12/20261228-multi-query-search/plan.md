---
id: PLAN-multi-query-search
spec: SPEC-multi-query-search
---

# Technical plan for `SPEC-multi-query-search`

## 1. Constitution & Invariant Review

No conflict or new ADR. At the handoff revision, the positional CLI still calls the document
use case once, the ranker caches vectors per index, and the supplied reader suppresses memo writes.
The trial can therefore use the existing index without changing storage or dependencies.

- AC-01. Read `CAP-DOCS-document-search` §4 and global/intent/release-compatibility Priority.
  Keep explicit compatibility. No user steps or migration.
- AC-02. Read `CAP-DOCS-document-search#pinning`, `CAP-DOCS-document-search#glossary-expansion`,
  `CAP-DOCS-document-search#candidates`, global/intent/spec-history Priority and
  `ADR-namespace-steering-registers` §4 as amended by `ADR-purpose-grouped-docs` §4.
  Selection still precedes matching. History costs a wider search only when requested.
- AC-03. Read `CAP-SRCH-document-search` §2, `CAP-DOCS-document-model#built-per-load`,
  `CAP-DOCS-document-model#memo-writes`, `ADR-document-system` §4 Parse memo
  and global/intent/documents-in-development Priority. Prefer a repeat parse to a batch write.
- AC-04. Read `ADR-direct-scout-discovery` §4 and global/intent/direct-scout-discovery Priority.
  Relevance stays separate from discovery of governing decisions, including retries.

## 2. Architecture Overview & Impact

Keep the distribution ranker independent of document policy as in `ARCH-05-2-components`.
No new feature edge. The architecture search for search, query, retrieval, fusion, hybrid, embedding,
vector, glossary and memo leaves distribution ownership, playbook entry conditions, and
`ARCH-08-1-agent-output` channels intact. Follow `CAP-ADV-agent-advisory-protocol` and
`CAP-CLI-agent-cli-toolkit`. Keep agent CLI output in `CAP-DOCS-document-search`, rank ordering
in `CAP-SRCH-document-search` and the user's journey in `UC-find-the-right-documents`.
Reflect the five targets in `PROP-multi-query-search-target` at reconciliation.

- US-2. Extend `packages/devkit-dist/src/devkit_dist/features/search/services/index.py#SearchIndex`.
  Use its `resolve_mode` and single-query ranking with
  `packages/devkit-dist/src/devkit_dist/features/search/services/fusion.py#reciprocal_rank_fusion`.
  The explicit outer constant rewards two second places without promoting two eighth places.
- US-1. Extend `packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py#search_documents`
  and its `SearchDocumentsUseCase`. Use that file's `load_glossary`, `expand_query`, `metadata`
  and `_body`. Extend `_matches_exactly` into one reason lookup to prevent policy drift.
  Keep batch evidence local to search, unmarked because these helpers serve only this operation.
  Use `packages/devkit-dist/src/devkit_dist/adapters/cli.py#fields_line` and its `sentinel`,
  plus `libs/devkit-cli/src/devkit_cli/output.py#echo_json` and its `is_json` via that adapter.
- Domain. Caller IDs and document paths retain their meanings. Verify distinct keys in AC-02.
  Design. No persisted format or identity derivation, so the two search modules own computation.
  `DESIGN-document-interactions` covers graph handling outside this command.
  Operations. `OPS-search-mode-and-model-routing` still uses resolved mode and the same
  model error codes. Verify the three branches in AC-03.

## 3. Component & Interface Design

```text
search_cmd -> SearchDocumentsUseCase -> search_documents -> SearchIndex.search_many
                one load, scope          expand, pin, cap     full rankings, contributions
```

Use `SearchIndex.search_many(queries: Sequence[str], *, mode=SearchMode.AUTO, min_score=0.0,
min_similarity=0.0)` returning a result with mode and hits (id, score, contributions with ordinal and rank).
Use exact first occurrences and preserve one distinct query's raw scores. Otherwise sum 1/(1+rank)
in member order, ties by key. Keep hybrid's internal k=60. Preserve the public single method.

Add keyword `extra_queries: Sequence[str] = ()` to `search_documents` and pass the extras through
the use case. Validate before loading. Store original, expansion and first vote ordinal for each
member. Trim batch inputs only, expand each distinct spelling once and map unique rankings back
to first original positions. Pin by first matching ordinal then path, keeping all matching originals
in id, alias, path, filename precedence per member. Include pinned paths in ranks. Cap only after
merging. Preserve existing rule IDs for pinning and query because tests link to them.

Use repeatable `--query TEXT` and flag `--explain` with the fields and placement in
`PROP-multi-query-search-target` §1. Extra queries add JSON queries or a compact text count.
Explained batches show text query rows instead of the count. Explanation adds pins and
contributions for returned hits, including ordinal one on a single search.

## 4. Storage & State Management

Supply a strict UTF-8 reader to DocumentIndex.load for every batch, before deduplication.
Only the existing positional load may update the memo. Reuse vectors within the invocation.

## 5. Error Handling & Edge Cases

Reject empty batches, bare string sequences or blank members with ValueError. Reject blank CLI
members with ARGUMENT_INVALID and QUERY or --query, exit 2. Keep negative limit errors, model
fallbacks and fatal errors, glossary failures and strict warnings. An empty union succeeds.

## 6. Verification & Test Plan

- AC-01. Freeze positional text and JSON with integration tests before changing docs. Compare single
  and repeated searches, invalid input timing, notices and limits.
- AC-02. Test rank counterexamples, first ordinals, collisions, exact reasons, filters and limits in
  the ranker and document integration suites.
- AC-03. Count corpus encodings and loads, probe memo writes and freshness, simulate missing and
  broken models, selected glossary failures, empty rankings and strict warnings.
- AC-04. Replay [the labeled cases](../../../docs/reference/materials/2026-12/20261228-multi-query-search/ranking.md)
  and the exact ID through the installed command. Compare warm runs to separate calls as in the spec.
  Verify the playbook caller and decision discovery remain unchanged.
- Use the task exits plus `just lint-check`, `just check`, `just test-affected --base main`,
  selective E2E, `uv run devkit rules check`, committed `--ci` and `uv run devkit sync --check`.
  Reuse only unchanged source checks. Final review compares both packages.
