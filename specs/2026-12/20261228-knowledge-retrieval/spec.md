---
id: SPEC-knowledge-retrieval
title: Find knowledge by symptom, term and topic
summary: Expand terms within their context and rank individual glossary entries and knowledge pages against the task.
status: in-progress
created: 2026-12-28
depends_on:
  - SPEC-multi-query-search
  - SPEC-knowledge-documents
related_capabilities: [CAP-DOCS-document-lookup, CAP-DOCS-document-search]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-knowledge-retrieval] Find knowledge by symptom, term and topic

## 1. Problem Statement & Motivation

Handed off from proposal PROP-knowledge-retrieval on 2026-12-28.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261228-knowledge-retrieval`
- Target Docs Blueprint: `PROP-knowledge-retrieval-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Help agents find industry knowledge when the user knows the symptom but lacks the term.
Combine rewritten queries with glossary expansion so agents can search across languages.
A hit for the right word in the wrong field still leaves the agent without a usable answer.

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

- **US-1**: As an agent following `UC-find-the-right-documents`, I need to narrow an unfamiliar symptom by topic, compare senses and open the matching source with its limits.

## 3. Non-Goals

**Scope Excluded**

- Changing the shared ranking engine, Knowledge schema, stored data or direct address grammar.
- Generating rewrites, using remote inference or requiring a multilingual model.
- Changing decision discovery, agent workflows, viewer screens or project terminology policy.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Recover a symptom across languages

- **Given** the trial trim page and six animation distractors
- **When** an agent supplies the Korean symptom and English rewrite
- **Then** lexical and hybrid each return the page once in the first five with the correct situation line.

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

- **Given** two pivot senses and two entries in one file
- **When** the agent compares topics and searches with pins
- **Then** both senses list separately and only the selected unique trigger expands. Duplicate identities fail with exit 2.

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

- **Given** current Knowledge sources
- **When** the agent browses and ranks them twice and after an edit
- **Then** zero index, memo, catalog or vector writes occur and only the revised evidence appears after the edit.

For overview, terms and explicit search, monitor index, catalog, memo and vector writes including
overlays, invalid input and source errors. Expect zero. Run twice unchanged and compare output.
Edit a definition and a situation, re-run and verify revised text, line and rank evidence.
Read `CAP-DOCS-document-lookup#knowledge-reads` and `global/intent/documents-in-development`
Priority. Rebuilding in memory costs work per invocation. Exact-text memo reads stay eligible.

### [AC-04] Preserve discovery boundaries

- **Given** global and registered vocabularies
- **When** the agent narrows scope and pages through results
- **Then** only selected vocabularies contribute, empty results exit 0 and an invalid topic or mixed topic request exits 2 with ARGUMENT_INVALID.

Check global, registered, unselected and all-namespace cases under `CAP-DOCS-namespaces` §3.3
and `CAP-DOCS-document-search#glossary-expansion`. Exercise selected project token collisions,
an overlapping external spelling, a chain of synonyms and a malformed unselected register.
Only selected sources may influence expansion. No second hop occurs. Verify counts before paging,
stable page continuations, empty success, invalid topic and mixed-topic errors, default and mixed
whole-file ranking, pins, history and unchanged direct lookup across namespaces.
Under `ADR-direct-scout-discovery` §4 and `global/intent/spec-history` Priority, keep the existing
choice lookup and historical filtering tests green. Neither retrieval nor its examples direct
agents to locate governing decisions by ranked search.

## 5. Source feedback

`FB-codex-moonshot-role-unavailable` received the Host's dismissal during feedback hygiene.
This Unit changes no role registration.
