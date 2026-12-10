---
id: SPEC-adaptive-docs-alignment
title: Align adaptive-dev document guidance with the docs bundle
summary: Point adaptive-dev's document guidance at the docs bundle owners for retirement, archiving, area moves and supersession, add the entrypoint lookup, resolve the supersession contradiction and repair the stale area-rollup ADR.
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-DLV-adaptive-development]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-adaptive-docs-alignment] Align adaptive-dev document guidance with the docs bundle

## 1. Problem Statement & Motivation

The adaptive-dev bundle's `references/documents.md` restates the docs bundle's document procedures (retirement,
archive moves, renames, area and root moves, split, reclassification) in its own condensed wording. Since
`SPEC-bundle-guidance-dedup`, the docs bundle's `living-spec-writing` instruction owns retirement, archiving and
moves, and `decision-writing` owns ADR supersession. The restatement drifts from its owners in three places:

- "Use no ADR supersession fields" reads as a ban on ADR supersession, contradicting `decision-writing` and
  `RULE-decision-supersession`, although it was written for design, domain and operations documents only.
- An unmarked statement of unimplemented behavior is called a defect without saying how it is found, while
  `living-spec-writing` states that no check verifies it.
- A dropped planned document may be retired without naming the docs bundle's procedure that moves it into
  `_archive/`.

The bundle constitution also names a document's `entrypoints` without the lookup that finds them, and
`ADR-area-rollup` still describes its confirmation by the removed `devkit docs area` command.

The other repository's adaptive-dev use is a pilot, so compatibility is no constraint: the guidance takes the shape
best for the long-term direction, and breaking changes are recorded for release notes (plan section 5).

## 2. User Stories

- **US-1**: As an adaptive-dev Host or documenter, I want document procedures to come from the docs bundle's owning
  instruction so that I follow one current rule instead of a drifting copy.
- **US-2**: As an agent checking whether documented behavior is live, I want the command that finds the documents
  owning a code path so that I can read their `entrypoints`.
- **US-3**: As a reader of `ADR-area-rollup`, I want its confirmation to name what still checks the decision so that
  I do not look for a removed command.

## 3. Non-Goals

1. **Scope Excluded**: the larger adaptive-dev redesign (orchestrator specialization, deferred verification), and
   the docs features `docs evidence --uncovered`, `docs remarks`, `spec entrypoints derive` and the viewer.
2. **Scope Excluded**: changing any decision of `ADR-area-rollup` or its superseding ADRs, or any docs bundle
   instruction.
3. **Scope Excluded**: the adaptive-dev current-context map, assignment ledger and delegation behavior.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Document procedures point to their owners
- **Given** the adaptive-dev bundle source
- **When** `references/documents.md` is read
- **Then** its "Formal responsibility and maintenance" section routes rename, area and root moves, split,
  reclassification, folding and retirement with the archive move to `living-spec-writing` and ADR supersession to
  `decision-writing`, and contains none of the restated procedure phrases "old-ID aliases", "whole bundle directory"
  and "Use no ADR supersession fields"

Assertions: `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py`.

### [AC-02] Supersession fields stay with decisions
- **Given** a design, domain or operations document replaced by a successor
- **When** the documenter follows `references/documents.md`
- **Then** the reference directs it to name the successor in prose or a `related_*` field and states that
  `supersedes` and `superseded_by` belong to ADRs under `decision-writing`

### [AC-03] Unmarked unbuilt behavior is a review finding
- **Given** an `active` document stating behavior the described source does not implement
- **When** the Host compares a returned document with the implementation
- **Then** `references/documents.md` names it a defect found by that comparison because no check detects it, and
  still states that a planned capability rule or a `status: planned` document is not a defect

### [AC-04] Dropped planned documents are retired by the docs procedure
- **Given** planned direction that is dropped
- **When** the Host updates its documents
- **Then** `references/documents.md` directs it to remove the planned rule or delete or retire the planned document,
  and names the `living-spec-writing` retirement procedure (`status: retired`, moved to the docs root's `_archive/`)
  for a retirement; deletion stays, as `ADR-adaptive-doc-first-direction` clause 4 decides

### [AC-05] Entrypoint lookup in the constitution
- **Given** the adaptive-dev bundle constitution `AGENTS.md`
- **When** an agent needs to know whether documented behavior is live
- **Then** the constitution names `uv run devkit docs list --file <path>` as the lookup of the documents whose
  `entrypoints` own a code path, beside checking the code and `uv run devkit docs show <ID>`

### [AC-06] One stated opt-out fallback
- **Given** a project that opted the docs bundle out of its selection
- **When** an adaptive-dev agent authors a document
- **Then** `references/documents.md` item 1 states once that the project's own document conventions apply and that
  the docs-bundle instruction pointers then have no target, and `roles/documenter.md` routes to that item instead of
  restating it

### [AC-07] Pointer targets ship to an adaptive consumer
- **Given** an adaptive-dev consumer installed from the real wheels without devkit-spec
- **When** it runs `devkit get-context docs`
- **Then** the listed instructions include `living-spec-writing` and `decision-writing`, the owners the reference
  points to, and the command exits `0`

Assertion: `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`.

### [AC-08] Area-rollup ADR reference repair
- **Given** `ADR-area-rollup`, superseded in part by `ADR-volatile-remark-store` and `ADR-cli-leaf-pruning`
- **When** its Confirmation section is read
- **Then** it names the `AreaRollupUseCase` contract tests instead of `area` command sentinels, its `status` stays
  `accepted` with no `superseded_by` because clauses remain in force, no Decision Outcome clause changes, and
  `uv run devkit rules check` on it exits `0`

## 5. Assumptions

1. The docs bundle can be opted out: deselecting the auto-selected bundle records an `opt_out` entry, while the
   `devkit docs` and `devkit rules` commands stay installed through the devkit-docs dependency. The fallback
   therefore stays, stated once with its consequence.
2. "Use no ADR supersession fields" was written for design, domain and operations documents: its origin commit
   a34f10ff7 and the formal-lifecycle materials ("do not borrow ADR supersession fields") scope it to role
   documents, and `CAP-DOCS-document-model` forbids `supersedes` and `superseded_by` on them.
3. Decision 5 ("point to the DOCS retirement procedure") is read as naming that procedure for a retirement, keeping
   deletion: removing deletion would change `ADR-adaptive-doc-first-direction` clause 4 and need a superseding ADR.
4. `ADR-area-rollup` is superseded in part, not whole: its membership, unknown-area, related-decision and opt-in
   layer clauses still hold for `AreaRollupUseCase`, so whole supersession metadata would be wrong under
   `decision-writing`.
