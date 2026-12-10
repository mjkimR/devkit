---
id: SPEC-adaptive-docs-followups
title: Move adaptive-only document facts to the docs bundle
summary: Move the regeneration, shared-support and retirement-provenance facts into living-spec-writing so spec and adaptive-dev share one owner, confirm deletion of dropped planned documents, and stop docs test support from pinning adaptive-dev wording.
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-DOCS-documentation-ownership, CAP-DLV-adaptive-development]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-adaptive-docs-followups] Move adaptive-only document facts to the docs bundle

## 1. Problem Statement & Motivation

`SPEC-adaptive-docs-alignment` left three open observations. Three formal-maintenance facts (regenerate only
support artifacts whose source changed; inspect other users of shared support and keep each retained artifact under
one canonical parent; on retirement keep source provenance and write removed source coordinates only in historical
prose with the source commit) are stated only by the approach bundles: the adaptive-dev documents reference and the
spec bundle's `spec-sync` formal-documents reference each restate them, and no docs bundle instruction owns them.
The devkit-docs formal lifecycle test harness asserts adaptive-dev and spec guide wording, so one package's test
support pins text another package owns. And the reading of "delete or retire" for a dropped planned document needed
confirmation.

## 2. User Stories

- **US-1**: As an agent maintaining design, domain or operations documents under either approach, I want the support
  and retirement-provenance facts in the docs bundle's `living-spec-writing` instruction so that one owner states them
  and the approach bundles only point at it.
- **US-2**: As a maintainer of the adaptive-dev or spec bundle, I want each bundle's wording asserted by that bundle's
  own tests so that rewording a guide changes only its own package.

## 3. Non-Goals

1. **Scope Excluded**: No change to `ADR-adaptive-doc-first-direction` or to the dropped-direction rule: by the user's
   decision, deletion of a dropped planned document stays allowed ("delete or retire").
2. **Scope Excluded**: No new docs bundle instruction file; the docs bundle keeps 11 instructions.
3. **Scope Excluded**: No rewrite of the spec `spec-sync` formal-documents reference beyond the three facts; its
   other restated procedures stay.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The docs bundle owns the three facts
- **Given** the docs bundle source `instructions/living-spec-writing.md`
- **When** its shared design, domain and operations steps are read
- **Then** they state that a support artifact is regenerated only when its actual source changed, that other users
  of a support file are inspected before it moves or is removed, with every retained artifact kept under one live or
  retired canonical parent or in historical materials with its provenance, and that a retirement keeps source
  provenance and writes removed source coordinates only in explicitly historical prose with the source commit; the
  file stays at or under 12288 bytes

### [AC-02] The adaptive-dev documents reference points at the owner
- **Given** `skills/adaptive-dev/references/documents.md` in the adaptive-dev bundle
- **When** its "Formal responsibility and maintenance" section is read
- **Then** it names `living-spec-writing` for support regeneration, shared support users and retirement provenance,
  and contains none of "Regenerate only support artifacts", "inspect its other users" or "explicitly historical prose"

### [AC-03] The spec formal-documents reference points at the owner
- **Given** `skills/spec-sync/references/formal-documents.md` in the spec bundle
- **When** it is read
- **Then** it names `living-spec-writing` for support regeneration, shared support users and retirement provenance,
  and contains none of "regenerate a supporting artifact only when", "Verify shared support users" or "historical
  prose"

### [AC-04] Docs test support pins no approach bundle wording
- **Given** `packages/devkit-docs/tests/support/docs_support/formal_lifecycle.py`
- **When** `rg -n "skills/|Reclassify|obsolete DESIGN" packages/devkit-docs/tests/support/docs_support/formal_lifecycle.py`
  runs
- **Then** it prints no line and exits `1`; the adaptive-dev and spec formal lifecycle e2e modules each assert their
  own installed guide, and both modules pass

### [AC-05] The three source observations are closed
- **Given** the three open feedback records listed under Source feedback
- **When** this unit completes
- **Then** each has `status: resolved` and a `Disposition` naming this unit and its verification; the
  retirement-pointer record states the user's decision to keep deletion with no ADR change

## 5. Source feedback

Scope `repo`, from `SPEC-adaptive-docs-alignment`:

- `FB-retirement-pointer-decision-reading`
- `FB-support-provenance-facts-lack-docs-owner`
- `FB-formal-lifecycle-harness-pins-adaptive-wording`
