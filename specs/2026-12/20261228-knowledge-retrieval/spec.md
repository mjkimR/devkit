---
id: SPEC-knowledge-retrieval
title: Find knowledge by symptom, term and topic
summary: Expand terms within their context and rank individual glossary entries and knowledge pages against the task.
status: planned
created: 2026-12-28
depends_on:
  - SPEC-multi-query-search
  - SPEC-knowledge-documents
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-knowledge-retrieval] Find knowledge by symptom, term and topic

## 1. Problem Statement & Motivation

Handed off from proposal PROP-knowledge-retrieval on 2026-12-28.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261228-knowledge-retrieval`
- Target Docs Blueprint: `PROP-knowledge-retrieval-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Help agents find industry knowledge when the user knows the symptom but lacks the term.
Combine rewritten queries with glossary expansion so agents can search across languages.
Assumed: A hit for the right word in the wrong field still leaves the agent without a usable answer.

### 1. Background & Hypothesis

A character's feet jump after trimming transparent sprite margins. The agent needs the term
*trim offset*, a source and the limits of the placement calculation. A search for *pivot* can
instead lead to a machine hinge.

Both prerequisites are complete. `SPEC-knowledge-documents` established stable fragment addresses.
`SPEC-multi-query-search` supplied independent votes and one final limit. At
`7fca56071009e8c9116676fefcf2d2c7079a54a7`, `CAP-DOCS-document-search#explicit-knowledge-selection`
still requires whole-document ranking. The search use case keys results by path
(`packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py:225-263`).
Two entries in one glossary cannot both appear that way. The CLI currently mounts search in
`packages/devkit-docs/src/devkit_docs/cli.py`. Mount both browse commands there.
The non-goals of the first prerequisite left ranking and term browsing here. The second left
Knowledge integration open. Keep both exclusions of workflow changes in force.
Include the use case because its field statement otherwise contradicts explicit search.
Include the migration guide because callers that deduplicate by path must switch to address
under the pre-1.0 release-compatibility decision.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Find knowledge by symptom, term and topic so that system capabilities are extended.

## 3. Non-Goals

- Changing the shared ranking engine, Knowledge schema, stored data or direct address grammar.
- Generating rewrites, using remote inference or requiring a multilingual model.
- Changing decision discovery, agent workflows, viewer screens or project terminology policy.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Recover a symptom across languages

Given the trim page, an evidence row limiting the calculation to unrotated frames with a top-left
origin, and at least six other animation candidates, run the example in lexical and installed hybrid
modes. Expect the page once within five hits. Check the matching situation, path and line in both
formats. Put “Noise after rotation” before the exact English symptom and require the latter's
line despite the shared word “after”. Search lexically for “coordinates” when it appears only
in the summary and assert that summary line. Repeat with a definition-only word in an entry.
Follow the address with `docs show` to read the passage and both limits.
Check `CAP-SRCH-document-search` §2 with absent and invalid models, including automatic fallback
only for missing dependencies or model, explicit-mode failure and truthful mode reporting.
The supplied rewrite costs another ranking. No guarantee covers an untranslated symptom alone.

### [AC-02] Keep meanings distinct

Given two pivot senses and two entries in one animation glossary, verify unscoped term lookup
shows both pivots with their topics. Limit to animation and check that no equipment spelling is
added or returned. With no project YAML, inspect `--explain` in both formats for the trial cases.
The original “이동량” adds “Offset” and “translation” with the animation offset entry as its
canonical origin. Unscoped “pivot” adds neither “placement anchor” nor “hinge”.
Scoping to animation adds “placement anchor” with the placement entry as origin.
Match a translation, a page alternate and two same-file entries. Repeat a query,
then pin a fragment and its parent by original inputs. Expect one hit per address, accurate original
ordinals, one final limit and independent resolve/show results after a heading edit.
Read `ADR-knowledge-entry-references` §4 and `CAP-DOCS-document-model#entry-extent`.
Reject duplicate addresses without choosing a winner. Exclude fenced and commented declarations.

### [AC-03] Read the latest source without an index file

For overview, terms and explicit search, monitor index, catalog, memo and vector writes including
overlays, invalid input and source errors. Expect zero. Run twice unchanged and compare output.
Edit a definition and a situation, re-run and verify revised text, line and rank evidence.
Read `CAP-DOCS-document-lookup#knowledge-reads` and `global/intent/documents-in-development`
Priority. Rebuilding in memory costs work per invocation. Exact-text memo reads stay eligible.

### [AC-04] Preserve discovery boundaries

Check global, registered, unselected and all-namespace cases under `CAP-DOCS-namespaces` §3.3
and `CAP-DOCS-document-search#glossary-expansion`. Exercise selected project token collisions,
an overlapping external spelling, a chain of synonyms and a malformed unselected register.
Only selected sources may influence expansion. No second hop occurs. Verify counts before paging,
stable page continuations, empty success, invalid topic and mixed-topic errors, default and mixed
whole-file ranking, pins, history and unchanged direct lookup across namespaces.
Under `ADR-direct-scout-discovery` §4 and `global/intent/spec-history` Priority, keep the existing
choice lookup and historical filtering tests green. Neither retrieval nor its examples direct
agents to locate governing decisions by ranked search.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

The [labeled comparison](../../../docs/reference/materials/2026-12/20261228-knowledge-retrieval/retrieval-trial.md) tests whether expansion and rewrites
recover missed addresses and whether separate situation embeddings justify their cost.
BM25 recovered four of six positives at five. Scoped expansion reached five through a project
synonym. A supplied English rewrite recovered the remaining Korean symptom. Both hybrid variants
also reached six, with one literal match falling from first to second. The unrelated query stayed
empty. The English model was the only installed provider. Multilingual benefit and startup cost
remain unknown. These are ranking measurements on projected fields, not end-to-end claims.

### 3. Proposed Design & Impact

```bash
uv run devkit docs knowledge
uv run devkit docs terms pivot --topic animation
uv run devkit docs search "여백을 자르면 발이 흔들림" --kind knowledge --topic animation \
  --query "feet shift after trimming transparent sprite margins" --limit 5 --explain
```

#### Planning decisions

| Planning alternative | Benefit | Cost and disposition |
| --- | --- | --- |
| Minimal change. Expand synonyms and keep whole files | Reuse today's path keys | Fails AC-02. A glossary consumes one slot and hides which entry supplied evidence. |
| Selected. Derive a common page and entry view for browsing and Knowledge-only search | One owner of spelling, definition and address. Independent callers share the same current evidence. | Read and project the selected files on each call. Removing the view leaves all sources intact. |
| Split situation vectors | May expose a rare situation in long metadata | More encoding and an extra per-page aggregation step. The trial recovered no additional hit. |

Choose the common view because the purpose requires separate senses and
`global/intent/documents-in-development` Priority favors a single maintained fact.
Keep search policy in devkit-docs. Use `models/parse.py#knowledge_entries` through the indexed entry
ranges and `repositories/index.py#read_only_index` in the documents feature. Derive spelling and
evidence from the same input text as the ranges. Reuse `usecases/search.py#load_glossary` and
`usecases/search.py#expand_query` for selected project clusters. Keep external clusters by address
because the project union rule loses sense boundaries. Use `SearchIndex.search_many` with opaque
keys and its existing mode, floor, ties and contribution ranks. Use the existing
`devkit_docs/utils/paging.py#check_page` and `#page` listing semantics. No new feature dependency.

#### Discover and inspect

Count topics, list senses and match a spelling on demand. Apply the namespace and exact topic
before building external vocabulary. Leave ambiguous tokens literal and show the matching topics.
Expand a unique sense from its original words once. Keep the project register independent.
Return a page or explicit fragment, path, line, matching field and reason. Follow the address
with `docs show` for the actual evidence and limits. Follow `related` on demand through existing
document references. A hit supplies a lead, with no authority over project decisions.

Use one English vector per page (summary plus situations) or entry (name plus definition).
Keep translations in lexical text. Separate the direct parent pin from independently ranked
entries. Apply the richer view only to an explicit Knowledge-only selection. Preserve whole
documents in default and mixed searches, including mixed selection's non-writing read.
The blueprint states the precise defaults, failures and compatibility checks.

### 4. Lifecycle & Retirement Criteria

Carry the fixture, measured limits, field policy and checks into Development. Re-run the relevant
fixture cases against real files and the CLI. Preserve the existing direct lookup behavior.
A rollback removes the two commands and restores whole-document ranking without rewriting sources.

