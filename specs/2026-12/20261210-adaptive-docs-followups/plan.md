---
id: PLAN-adaptive-docs-followups
spec: SPEC-adaptive-docs-followups
---

# Technical Plan: `SPEC-adaptive-docs-followups` Move adaptive-only document facts to the docs bundle

## 1. Constitution & Invariant Review

None. No architecture `MUST` changes. `ADR-adaptive-doc-first-direction` clause 4 ("deleted or retired") stays as
decided, so `CAP-DLV-adaptive-development#planned-direction-upkeep` and the adaptive documents reference item 8 keep
their wording. `CAP-DOCS-documentation-ownership#maintenance`, whose entrypoint is `living-spec-writing`, gains the
three facts the instruction now states; this adds to the rule without changing an existing `MUST`.
`CAP-DLV-adaptive-development#current-state-documents` already delegates formal maintenance to the core policy and
states none of the three facts, so it stays.

## 2. Architecture Overview & Impact

Bundle text, test support and tests only; no code, command or dependency change. Bundle roots:
docs `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, adaptive-dev
`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`, spec
`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.

- `instructions/living-spec-writing.md` (docs): shared step 4 adds support regeneration and shared support users;
  shared step 5 adds retirement provenance (AC-01). Both are formal-document steps, so they sit with the other
  support and lifecycle steps; no step is renumbered. Size stays under the 12288-byte skill budget used as the
  ceiling for always-read guidance.
- `skills/adaptive-dev/references/documents.md` (adaptive-dev): the "Follow `living-spec-writing`" sentence adds
  support regeneration, shared support users and retirement provenance; the separate support paragraph is removed
  (AC-02). "Reclassify" and "obsolete DESIGN entrypoints" stay as true sentences.
- `skills/spec-sync/references/formal-documents.md` (spec): the create/update bullet and the Retire bullet replace the
  three facts with a pointer to `living-spec-writing` (AC-03).
- `formal_lifecycle.py` (devkit-docs test support): `GUIDES` and the guide assertion leave the harness; it asserts the
  installed docs-owned `living-spec-writing` instead. The adaptive-dev and spec formal lifecycle e2e modules each gain
  a test asserting their own installed guide (AC-04).
- Feedback records in `specs/2026-12/20261210-adaptive-docs-alignment/feedback/` are closed `resolved` with a
  `Disposition` (AC-05); the Host's payload names them in scope.

Decision: the provenance fact joins shared step 5 rather than the generic retirement list under "Current State and
History", because source provenance concerns source-bound design, domain and operations documents, not capabilities
or use cases.

## 3. Verification & Test Plan

- AC-01: new `packages/devkit-docs/tests/integration/bundles/docs/test_formal_doc_checkpoints_guidance.py` test
  asserting the three facts and the byte ceiling, marked `CAP-DOCS-documentation-ownership#maintenance`.
- AC-02: `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py` asserts the pointer and
  the absence of the restated sentences.
- AC-03: `packages/devkit-spec/tests/integration/bundles/spec/test_formal_document_lifecycle_guidance.py` asserts the
  pointer and absence.
- AC-04: the `rg` command of AC-04; `uv run pytest` on both formal lifecycle e2e modules.
- AC-05: `uv run devkit rules check` on the three feedback records.
- Repository checks: `just lint-check`, `just check`, `just test-affected`, `uv run devkit rules check`,
  `uv run devkit sync --check`, `git diff --check`.
