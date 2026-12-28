---
id: PROP-multi-query-search-target
title: Target Living Spec Structure for PROP-multi-query-search
status: draft
proposal: SPEC-multi-query-search
created_at: 2026-12-28
targets:
  - file: docs/behavior/capabilities/search/CAP-SRCH-document-search.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-search.md
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
  - file: docs/reference/development/reference/docs.md
  - file: docs/reference/development/reference/search.md
---

# [Blueprint] PROP-multi-query-search

## 1. System Capabilities Plan

### `CAP-SRCH-document-search` §2

Add `SearchIndex.search_many(queries, *, mode, min_score, min_similarity)` with the same option defaults
as `search`. Accept a nonempty sequence of nonblank strings already prepared by the caller.
Reject a bare string, an empty batch or a blank member with `ValueError` before ranking. Return the resolved mode and a complete sequence
of hits with key, score and contributing pairs of first input ordinal and rank, both one-based.
Keep the existing single-string API and its scores. The outer score measures rank support across queries.

1. **Independent rankings**: WHEN given several formulations, the index MUST rank each distinct input string once over the same candidates with one resolved mode and the same floors, preserving the full ranking of each single search under §2.
2. **Shared encoding**: WHEN a batch uses dense or hybrid ranking, the index MUST reuse one encoding of the candidate metadata across its queries.
3. **Single formulation**: WHEN all inputs are identical, the index MUST return the single search's scores and order.
4. **Cross-query score**: WHEN more than one distinct input remains, the index MUST score each key in the union by summing `1 / (1 + rank)` once per distinct matching input in first occurrence order, with rank starting at one and no contribution from missing matches.
5. **Batch ordering**: The index MUST return each caller key once, by decreasing unrounded score then ascending key, with its contributing ordinals and ranks in input order.

### `CAP-DOCS-document-search` §3

1. **Query members**: Replaces **Query**. IF the joined positional query or any supplied `--query` is blank after trimming, THEN the command MUST reject the request before loading documents with `ARGUMENT_INVALID` targeting `QUERY` or `--query` respectively, exit 2 and no result list.
2. **Read-only batch**: WHERE any `--query` is supplied, document search MUST use a supplied strict UTF-8 reader on every document load to avoid creating or updating any index or parse memo under `CAP-DOCS-document-model#memo-writes`, even on failure or duplicate input.
3. **Separate expansion**: WHERE `--query` is supplied, document search MUST apply `CAP-DOCS-document-search#glossary-expansion` independently to the first occurrence of each distinct trimmed member over the same selected glossaries, passing each identical expanded string only once to the ranker.
4. **Ordered exact matches**: Replaces **Pinning**. WHEN a candidate's ID, declared alias, workspace-relative path or file name equals a trimmed original member case-insensitively, document search MUST pin it once ahead of ranked hits, by earliest matching member then path, with `pinned=yes` and `score=-` (JSON `null`), excluding shared layout anchor names such as `design.md` from file-name matching.
5. **Combined results**: Document search MUST apply `CAP-DOCS-document-search#limit` once to the pins followed by all remaining ranked paths in order, retaining the full candidate set for rank positions.
6. **Match evidence**: WHERE `--explain` is supplied, document search MUST identify the input members responsible for pins and ranking contributions of the returned hits using the fields in §4.

### Interface changes in §4

- Add repeatable `--query TEXT` and optional `--explain`. The joined positional string is required
  and comes first. Each extra is one independent formulation, even with spaces. Preserve the supplied
  originals in order. Use case-sensitive string equality after outer trimming for batch inputs and exact
  string equality after expansion. Keep the first member's original ordinal for each vote. Do not merge
  similar wordings or transfer pins through synonyms. The existing glossary errors, mode, limits,
  similarity floor, warnings and exit codes continue to apply. Without extras the original string still
  reaches the ranker through the existing expansion path.
- Keep `[SEARCH: query= mode= count=]` and `[HIT: ...]` and existing JSON fields. The singular
  `query` and `expanded` describe member one. For extras add a `queries` array of
  `{query, expanded, vote}` for all members, where `vote` identifies the first original ordinal for
  that expansion. Add `[QUERY: ordinal= query= expanded= vote=]` lines after the text header with
  extras and explanation enabled. For a batch without explanation add only `queries=N` to the
  text header (supplied member count). No new fields on ordinary positional requests.
- With explanation add `contributions` (array of `{ordinal, rank}`) and `pins` (array of
  `{ordinal, reason}`) to each returned JSON hit. Text uses `[CONTRIBUTION: ordinal= rank=]` and
  `[PIN: ordinal= reason=]` after the associated hit. Show all matching original ordinals in order,
  choosing the first matching reason per ordinal in ID, alias, path, file-name order
  (`id`, `alias`, `path`, `filename`). Pinned hits can have rank evidence and a null score.
  With one positional query its ordinal is 1. No evidence rows for omitted hits.
- Extend `search_documents` with an optional sequence of extra strings (default empty). Reject a bare
  string or blank member with `ValueError` before ranking. Expose member and hit evidence in its
  result for the CLI. Map the ranker's input ordinals back to original positions. Keep `accept`
  and `glossary_paths` selection with the caller. Use `SearchDocumentsUseCase` for command execution.

## 2. Use Cases Plan

Extend `UC-find-the-right-documents` §3 extension 1a and §5 with the agent's symptom plus technical
rewrites, tracing a selected hit back to a query and resuming at step 3. Keep 1g's declared choice
lookup independent. Verify with AC-04. This changes agent CLI output only.

## 3. Architecture & Decision Impact

A search of `docs/system/architecture/` for search, query, retrieval, fusion, hybrid, embedding,
vector, glossary and memo found no change to the following responsibilities.

- `ARCH-01-introduction-and-goals`, `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-1-containers`,
  `ARCH-05-2-components` and `ARCH-05-4-distribution-components` retain the existing docs policy
  and distribution ranking split. No new dependency, model package or deployment under `ARCH-07-deployment`.
- Preserve `ARCH-08-1-agent-output` sentinel, single JSON object and advisory routing through
  `CAP-CLI-agent-cli-toolkit` and `CAP-ADV-agent-advisory-protocol`.
  `ARCH-08-cross-cutting` and `ARCH-08-2-resource-taxonomy` still govern playbook discovery.
- `ADR-document-system` §4 already permits supplied-reader loads. Keep selected glossary scope
  under `ADR-namespace-steering-registers` §4 with locations from `ADR-purpose-grouped-docs` §4.
  `ADR-direct-scout-discovery` §4 rules out ranked discovery of governing decisions. The user
  requested a search operation for relevance. No decision is superseded.

## 4. Development Conventions & Governance

Update the docs command row and example in `docs/reference/development/reference/docs.md` and the
batch method, defaults, keys and evidence example in `docs/reference/development/reference/search.md`.
Check the former against help and both output formats and the latter against the public API.
Keep syntax examples with these references and normative behavior in the two capabilities.

## 5. System Before & After Comparison

Today one positional string yields one ranking. After delivery a caller can reuse the same in-memory
index for independent complete rankings, including a single-query fallback when all expansions coincide.
The docs use case merges exact matches and limits the list. No persistent intermediate data changes hands.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Owner and scope | Maintenance and verification |
| --- | --- | --- |
| Domain | `CAP-SRCH-document-search` §1 uses unique caller IDs. Docs still uses paths in `search_documents`. No new entity, lifecycle or stored identity. | Keep the domain model unchanged. Test two distinct opaque keys from one file in AC-02. |
| Design | `SearchIndex` and `search_documents` keep their existing ownership. The two capabilities above own visible precedence. No new format read back by another run. `DESIGN-document-interactions` covers graph handling outside this path. | Update source and API examples. Compare scores and traces in AC-02. No separate datasheet. |
| Operations | `OPS-search-mode-and-model-routing` uses the resolved mode, explicit hybrid retry and existing errors. Extra header fields leave that observation intact. | Replay its missing, broken and working model routes in AC-03. No new symptom or remedy. |
