---
id: SPEC-multi-query-search
title: Combine multiple document queries into one ranked result
summary: Search independent formulations together and return a bounded set of distinct hits.
status: in-progress
created: 2026-12-28
related_capabilities: [CAP-SRCH-document-search, CAP-DOCS-document-search]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-multi-query-search] Combine multiple document queries into one ranked result

## 1. Problem Statement & Motivation

**Purpose.** Coding agents can search for a symptom and its possible technical names together, even when
one formulation misses the relevant document. They receive one ranked list of distinct results within
the requested limit. Returning separate lists would leave the agent to reconcile overlapping evidence.

### Current behavior

The CLI joins positional words into one string. Its search use case loads and filters documents, expands
that string and checks exact matches. A fresh search repeats that work. The ranker already caches vectors
for an index and combines lexical and dense ranks for one query. See [the measured comparison](../../../docs/reference/materials/2026-12/20261228-multi-query-search/ranking.md)
for reproducible examples.

For the sprite example the symptom alone missed the trim guide. Both a joined query and independent
queries found it first. Independent rankings also let the agent see which rewrite contributed, preserve
exact lookups and give a shared second choice a chance to beat unrelated first choices.

## 2. User Stories

- **US-1** As a coding agent following `UC-find-the-right-documents`, I can keep a symptom and
  its rewrites separate, see why a document won and follow it within one result budget.
- **US-2** As a library caller I can rank opaque keys against several prepared strings with one index.

## 3. Non-Goals

**Scope Excluded**

- Changing playbook search or SDD decision discovery. Keep entry and owner traversal for decisions
  under `ADR-direct-scout-discovery` §4, including retries.
- Defining Knowledge records, ingestion, retrieval integration or automatic rewriting.
- Introducing another model, external calls, persistent search data or a migration.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Preserve one-query behavior

Given an agent using `devkit docs search`, compare one quoted phrase and separate positional words.
When no new option is supplied, then preserve scores, hit order, pins, notices and output in both formats
(`CAP-DOCS-document-search` §4, `global/intent/release-compatibility` Priority).
A whitespace-only positional query or extra member fails before loading with `ARGUMENT_INVALID`,
exit 2 and the offending target, without results. A negative limit still fails. No migration is required.

For the Python batch method compare `["sprite"]` with the single search for `"sprite"`.
A bare string where a sequence is expected, including the docs helper’s extra queries, raises
`ValueError` before ranking. Test the empty batch and a blank element too.

### [AC-02] Rank before limiting

Given independent rankings [A, B] and [C, B], when combined, then return B at limit one and B, A, C at zero.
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

Given multiple queries, when searching, then observe one index and one corpus encoding in hybrid, none in lexical.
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

Given the default model, when we replay the labeled hybrid cases in [the comparison](../../../docs/reference/materials/2026-12/20261228-multi-query-search/ranking.md) at limit five. Then the agent
recovers the trim guide first for the symptom plus both rewrites, see which queries found it,
and compare with symptom alone and joined text. Separately run the exact ID fixture from the
comparison through docs search. Require the trim document alone at limit one, a null JSON score,
text score `-`, and member 2 with reason `id` in both formats.
Keep the model and candidates fixed. The user in this task chose agent rewriting and independent
hybrid searches. Rewrites and labels can evolve separately from the command. Check that playbook
search still uses the single-query ranking and that decision lookup still follows
`global/intent/direct-scout-discovery` Priority and `ADR-direct-scout-discovery` §4.

## 5. Delivery evidence

Repeat the comparison's warm 550-document benchmark for one, three and six inputs against
separate single searches on the same head. Report median time and peak traced memory with
and without evidence serialization. Keep the model, floor and inputs fixed. The examples
test the chosen tradeoff, with no claim of general improvement in recall.
