---
id: SPEC-capability-rule-ids
title: Stable slug IDs for capability rules, addressable by resolve and refs
summary: Gives every bold-named capability rule a stable CAP-X#slug ID derived from its name and makes devkit docs resolve and refs address it, so evidence and lookup can point at single rules.
status: completed
created: 2026-12-03
depends_on:
  - SPEC-proposal-lifecycle-capability-split
decomposed_from: PROP-capability-contract-status
related_capabilities:
  - CAP-DOCS-document-model
  - CAP-DOCS-document-lookup
  - CAP-GOV-spec-rules
  - CAP-VIEW-repository-viewer
related_usecases:
  - UC-find-the-right-documents
workflow: sdd-spec-feature
---

# [SPEC-capability-rule-ids] Stable slug IDs for capability rules, addressable by resolve and refs

## 1. Problem Statement & Motivation

Handed off from proposal PROP-capability-rule-ids on 2026-12-03.
- **Preserved Materials**: `docs/materials/2026-12/20261203-capability-rule-ids`
- Target Docs Blueprint: `PROP-capability-rule-ids-target` (Living Spec targets for this plan and reconcile.md)
- Decisions: `ADR-capability-rule-ids` (identity), `ADR-rule-references` (references and lookup).

Rules in capability documents are bold-named and numbered but have no address of their own: references, evidence and
lookups can only point at a whole document, and sequence numbers change when rules are inserted. At the Planning head
the 59 capability documents hold 650 column-0 numbered rules with a bold name
([evidence](../../../docs/materials/2026-12/20261203-capability-rule-ids/rule-id-planning-evidence.md)).

This spec gives each such rule the computed ID `<CAP ID>#<slug>`, makes the document model parse rule citations,
lets `devkit docs resolve` and `devkit docs refs` address a rule (`UC-find-the-right-documents` keeps its steps: rule
lookup uses the same commands), and adds the checks that keep slugs unique and citations current. It is the base the
later proposals of the capability contract status milestone (contract test markers, planned markers, rule status lookup) build
on.

Examples below use fixture IDs (CAP-A-x, UC-a) as plain text or inside double-backtick spans, because a
single-backtick span holding a capability ID with a fragment is a rule citation once this change lands.

## 2. User Stories

- **US-1**: As an agent, I want to resolve `<CAP ID>#<slug>` to the rule's file and line so that I can read one rule
  instead of a whole capability.
- **US-2**: As an agent, I want `devkit docs refs` on a rule ID to list who cites the rule and what the rule cites, so
  that I can follow the contract at rule granularity.
- **US-3**: As a capability author, I want the rules check to report duplicate or empty slugs and stale rule
  citations, so that a rule ID keeps naming exactly one rule.

## 3. Non-Goals

1. **Scope Excluded**: rule aliases or any other mechanism that keeps an old slug resolvable after a rename (user
   decision, `ADR-capability-rule-ids` rule 8); explicit per-rule anchors.
2. **Scope Excluded**: computed rule status, contract test markers, planned or partial markers and the rule lookup
   report (sibling proposals of the capability contract status milestone); hand-maintained status documents or fields; stored
   status reports, test results or per-rule verification SHAs.
3. **Scope Excluded**: viewer links for rule citations (the viewer keeps rendering them as plain code) and a
   usecase-derived status display.
4. **Scope Excluded**: a rule-level MCP tool (`devkit-docs` has no MCP adapter), a `devkit rules fix` for rule names
   or slugs, and a notice for unnamed numbered items.
5. **Scope Excluded**: new `feature_dependencies` edges or `public_modules` entries in `.devkit/architecture.toml`.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Rule population and slug derivation
- **Given** a capability document whose body holds column-0 items ``1. **Name**: text``, ``2. **Name.** text``,
  ``3. **Name** text``, a bullet ``- **Bullet**:``, an indented numbered bold item, a numbered item without a bold
  span, and numbered bold items inside a fenced code block and an HTML comment
- **When** the document is parsed
- **Then** exactly the three column-0 bold items are rules, in document order, each with its 1-based line and its
  name (the bold span only); no other line yields a rule, and a non-capability document yields no rules
- **And** the slug function maps ``Use `--force` now`` to `use-force-now`, ``Agent's view`` and ``Agent’s view`` to
  `agents-view`, ``Ünïcode Name.`` to `unicode-name`, ``A / B (c)`` to `a-b-c`, and ``***`` or ``日本`` to the empty
  (invalid) slug; text after the closing ``**`` never changes the slug; a slug is valid only when it matches
  ``[a-z0-9]+(-[a-z0-9]+)*``

### [AC-02] Rule extent
- **Given** a rule followed by indented continuation lines, a nested numbered item, a blank line, and then a section
  paragraph, a table, a heading or the next column-0 list item
- **When** the document is parsed
- **Then** the rule's extent runs from its item line through its last non-blank line before that paragraph, table,
  heading or list item, includes the continuation and nested lines, and runs to the last non-blank line of the body
  when nothing follows

### [AC-03] Rule citations as references
- **Given** prose holding `` `CAP-A-x#some-rule` ``, ``[CAP-A-x#some-rule]``, `` `CAP-A-x#Bad Name` ``,
  `` `UC-a#frag` ``, and the first citation again inside a fenced block, an HTML comment and a double-backtick span
- **When** the document is parsed
- **Then** the first three yield body references with `target` CAP-A-x, `rule` the fragment as written (some-rule,
  some-rule, Bad Name), `bracket` true only for the bracket form, `start` and `end` covering the document ID only and
  `rule_end` the offset after the fragment; the others yield no reference
- **And** a reference without a fragment has `rule` `null`, and every reference JSON object carries the key `rule`

### [AC-04] Memo round trip under a new format version
- **Given** a workspace with a capability declaring rules and a document holding rule citations
- **When** the index is loaded fresh, then again from the parse memo
- **Then** both loads return equal documents, rules and references (rule fields included), the memo file carries
  `version` `2`, and a memo written under version `1` is discarded without an advisory and rebuilt

### [AC-05] `devkit docs resolve` prints a rule
- **Given** CAP-A-x (status `active`, alias CAP-A-old) declaring the rule ``**Some Rule**`` at line 9
- **When** ``devkit docs resolve CAP-A-x#some-rule UC-a CAP-A-old#some-rule`` runs
- **Then** stdout holds, in argument order,
  ``[CAP_RULE: CAP-A-x#some-rule document=CAP-A-x document_status=active path=<path> line=9 name="Some Rule"]``, the
  ``[DOCUMENT: UC-a ...]`` line, and the same `CAP_RULE` line with ``alias=CAP-A-old`` appended; the command exits
  `0`
- **And** with `--format json` the object holds `documents` (the UC-a record), `rules` (items `id`, `document`,
  `slug`, `name`, `path`, `line`, `document_status`, `alias`, `alias` `null` for a declared ID), `errors` and
  `notices`

### [AC-06] Rule lookup errors
- **Given** the workspace of AC-05 plus CAP-A-dup declaring two rules whose slug is `twice`
- **When** `resolve` or `refs` receives CAP-A-x#missing, CAP-A-x#Some-Rule, CAP-A-dup#twice or CAP-A-none#some-rule
- **Then** the first two fail with `DOCS_RULE_UNRESOLVED` (`INPUT_ERROR`), the third with `DOCS_RULE_DUPLICATE`
  (`MAINTENANCE`, `[TARGET]` lists the rule lines), the fourth with `DOCS_ID_UNRESOLVED`; each exits `2`, and
  `resolve` prints the lines that did resolve before the errors

### [AC-07] `devkit docs refs` on a rule
- **Given** UC-a cites CAP-A-x#some-rule twice and CAP-A-x#other once, UC-b cites CAP-A-old#some-rule, and the rule
  some-rule of CAP-A-x cites UC-c within its extent while a later rule cites UC-d
- **When** ``devkit docs refs CAP-A-x#some-rule --direction in`` and ``--direction out`` run
- **Then** `in` prints ``[REF: UC-a ... count=2]`` and ``[REF: UC-b ... count=1]`` and `out` prints only
  ``[REF: UC-c ... count=1]``, each followed by the `[PAGE: ...]` line, and a `[NEXT_CMD: ...]` repeats the canonical
  rule ID; the JSON `id` is CAP-A-x#some-rule
- **And** the document-level ``refs CAP-A-x --direction in`` counts every rule citation of CAP-A-x (UC-a
  `count=3`)

### [AC-08] `RULE-capability-rule-ids`
- **Given** a capability with two rules named ``Identity`` and ``identity.`` and one rule named ``***``
- **When** `devkit rules check` runs
- **Then** it reports, as linter errors with no fix, the duplicate slug `identity` at the line of each rule sharing
  it and the empty slug at its rule's line; a capability whose slugs are unique and valid, and any non-capability
  document, yield no violation

### [AC-09] `RULE-document-reference` checks rule citations
- **Given** current documents, a steering file and a quick reference citing CAP-A-x#some-rule, CAP-A-x#missing and
  CAP-A-x#Bad Name in code spans, and a historical file citing CAP-A-x#missing
- **When** `devkit rules check` runs
- **Then** it reports the undeclared slug and the invalid fragment in each current document, steering file and quick
  reference, and nothing for the historical file's fragment; a citation of a declared slug is not reported, and an
  alias document part keeps its existing alias report

### [AC-10] Bracket fix over the whole citation
- **Given** ``[CAP-A-x#some-rule]`` and ``[CAP-A-old#some-rule]`` in a current document
- **When** `devkit rules fix` runs, then again
- **Then** both become `` `CAP-A-x#some-rule` `` (the alias document part rewritten to the canonical ID, the
  fragment unchanged), and the second run changes no file

### [AC-11] Repository contract and guidance
- **Given** this repository after the change
- **When** `uv run devkit rules check` runs
- **Then** no `RULE-capability-rule-ids` or `RULE-document-reference` violation is reported: the only in-document
  collision (``Identity`` in `CAP-VIEW-repository-viewer` sections 4.4 and 4.5) is removed by renaming the 4.4 rule
  to ``Supersession identity``, and no current document holds an exact span citing a missing capability with a
  fragment
- **And** the `capability-writing` instruction states that the bold name is the rule ID source, the rename and
  citation policy and the citation form, and the capability template notes that the rule name derives the rule ID

## 5. Source decisions

- `ADR-capability-rule-ids`: population, name, slug, ID, extent, collisions, purely computed IDs, renames (no alias,
  user decision), document renames.
- `ADR-rule-references`: grammar in `devkit_docs.features.documents.models.ids`, prose forms, reference record
  (`rule`, fragment end), rule records, `resolve` and `refs` surface, error codes, checks, placeholder repair.

Sequencing: depends on `SPEC-proposal-lifecycle-capability-split`; precedes PROP-contract-test-marker and
PROP-planned-rule-markers.

## 6. Assumptions

- The proposal premises hold at the handoff base: the parser masks a capability ID with a fragment, `resolve` fails it
  with `DOCS_ID_UNRESOLVED`, and the only exact current-document span holding one is the example in
  `ADR-capability-rule-ids` rule 4, which names the existing rule ``Workspace`` of `CAP-DOCS-document-lookup` 3.1 and
  resolves once rules parse, so the placeholder repair rewrites no span.
- A fragment is every character up to the closing backtick or bracket; inside a code span it excludes ``[`` and
  ``]``, so a code span and a bracket citation never overlap. An empty fragment is a citation with an invalid slug.
- A rule's extent ends at its last non-blank line; a heading or list item inside fenced code never ends it.
- `RULE-document-reference` skips the fragment check in historical files and materials, whose stale citations
  `ADR-capability-rule-ids` rule 8 leaves unreported; their document part is checked as before.
