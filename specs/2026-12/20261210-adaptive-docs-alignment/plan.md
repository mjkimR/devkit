---
id: PLAN-adaptive-docs-alignment
spec: SPEC-adaptive-docs-alignment
---

# Technical Plan: `SPEC-adaptive-docs-alignment` Align adaptive-dev document guidance with the docs bundle

## 1. Constitution & Invariant Review

None. No architecture `MUST` changes. `CAP-DLV-adaptive-development` rules 44 (planned direction documents) and 45
(planned direction upkeep) change wording where the stated rule changes (AC-03, AC-04); rule 45 keeps
`ADR-adaptive-doc-first-direction` clause 4 ("deleted or retired") and only names how to retire; the formal-maintenance
paragraph of rule 31 already delegates to `CAP-DOCS-document-model` and stays. `ADR-area-rollup` gets a reference
repair only, which the constitution allows without a new ADR. The supersession sentence matches
`CAP-DOCS-document-model` ("Successors go in prose and optional related_* edges, not ADR supersession").

## 2. Architecture Overview & Impact

Bundle text and its tests only; no code, command or dependency change.

- `skills/adaptive-dev/references/documents.md` (bundle root
  `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`):
  - item 1 adds that the docs bundle's instructions own document rules and keeps the opt-out once, stating that the
    pointers then have no target (AC-06);
  - item 8's dropped-direction bullet names the `living-spec-writing` retirement procedure for a retirement and
    keeps deletion, which `ADR-adaptive-doc-first-direction` clause 4 decides (AC-04);
  - item 10 calls an unmarked statement a defect found by the comparison, since no check detects it (AC-03);
  - "Formal responsibility and maintenance" keeps the adaptive facts (assessment against the retained source
    identity, results to the Host's context map, invalidation on source change, no implicit Unit, SDD history
    preserved) and replaces the restated procedures with pointers to `living-spec-writing`, the role instructions
    and `decision-writing`, plus the role-document supersession sentence (AC-01, AC-02). It keeps the three support
    facts no docs owner states (regenerate only changed artifacts, inspect other users of shared support, retirement
    provenance), which the SDD `spec-sync` formal-documents reference also states; moving them into a docs
    instruction is outside this unit (non-goal 2).
- `skills/adaptive-dev/roles/documenter.md` step 1 routes the opt-out to documents.md item 1 (AC-06).
- `AGENTS.md` adds `uv run devkit docs list --file <path>` to the entrypoints clause (AC-05); the flag exists
  (`devkit docs list --help`).
- `docs/decisions/2026-12/20261209-area-rollup.md` Confirmation names the `AreaRollupUseCase` contract tests
  (AC-08); status, frontmatter and Decision Outcome unchanged.

Design, domain and operations: unaffected. The change edits agent guidance and one ADR's Confirmation; it introduces
no persisted format, identity derivation, mechanism or operational symptom (no `DESIGN-`, `DOMAIN-` or `OPS-`
document covers the adaptive-dev bundle text: `devkit docs list design domain operations --file
packages/devkit-adaptive` lists none).

## 3. Error Handling & Edge Cases

- A project that opted the docs bundle out has no `living-spec-writing` or `decision-writing`; item 1 says the
  project's conventions govern and the pointers then have no target, so no pointer leads nowhere silently.
- `devkit rules check` still enforces what the dropped restatement said where a check exists:
  `RULE-code-entrypoints` (deleted entrypoint paths), `RULE-id-convention` and `RULE-markdown-link` after archive
  moves, and the role-document field ban of `CAP-DOCS-document-model`.

## 4. Verification & Test Plan

- `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py`: assert the new pointers,
  the role-document supersession sentence, the review-finding wording, the retirement pointer and the opt-out
  statement; assert the removed restated phrases are absent (AC-01 to AC-04, AC-06).
- `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`: the constitution test also asserts
  `uv run devkit docs list --file <path>` (AC-05).
- `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`: `REQUIRED_DOCS_INSTRUCTIONS`
  adds `living-spec-writing` (AC-07).
- `uv run devkit rules check` on the ADR and changed documents (AC-08); `just lint-check`, `just check`,
  `just test-affected`, `uv run devkit sync --check`, `git diff --check`.
- Selective e2e: `test_installed_consumer.py` (changed) and `test_formal_document_lifecycle_scenarios.py` (scripted
  formal maintenance the reference describes).

## 5. Breaking Changes

For release notes of devkit-adaptive (adaptive-dev bundle):

- The adaptive-dev documents reference no longer carries its own copy of the formal document procedures; a Host or
  documenter must read the docs bundle's `living-spec-writing` (moves, split, reclassification, retirement and
  archive) and `decision-writing` (supersession).
- A retired planned document follows the docs procedure: `status: retired` and a move into the docs root's
  `_archive/` (`CAP-DLV-adaptive-development#planned-direction-upkeep`); deletion stays allowed.
