---
id: TASKS-capability-rule-ids
spec: SPEC-capability-rule-ids
plan: PLAN-capability-rule-ids
---

# Task Breakdown: `SPEC-capability-rule-ids` Stable slug IDs for capability rules, addressable by resolve and refs

## Phase 1: Document model

- [x] **Task 1.1**: Rule grammar, slug function, rule records and rule citations in the parser, with unit tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/`, `packages/devkit-docs/src/devkit_docs/features/documents/__init__.py`, `packages/devkit-docs/tests/unit/features/documents/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents`
- [x] **Task 1.2**: Parse memo format version 2 with rules and rule reference fields, with memo tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/memo.py`, `packages/devkit-docs/tests/unit/features/documents/test_memo.py`, `packages/devkit-docs/tests/integration/features/documents/test_memo_index.py`
  - _Requirements: AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests -k memo`

## Phase 2: Lookup

- [x] **Task 2.1**: Rule lookup in the index, error codes, `resolve` and `refs` for rule IDs, with integration tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py`, `packages/devkit-docs/src/devkit_docs/base/errors.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/browse.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py`, `packages/devkit-docs/tests/integration/features/documents/`, `docs/usecases/documents/UC-find-the-right-documents.md` (scope extension: its extensions restate the lookup failure codes of CAP-DOCS-document-lookup, which gains DOCS_RULE_UNRESOLVED and DOCS_RULE_DUPLICATE)
  - _Requirements: AC-05, AC-06, AC-07_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/documents`

## Phase 3: Checks

- [x] **Task 3.1**: `RULE-capability-rule-ids` rule and bundle asset, with rule tests and sync outputs
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/capability_rule_ids.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`, `.devkit/installation.json` (sync output), `packages/devkit-docs/README.md` (scope extension: the package README restates the docs rule set and the resolve and refs arguments that RULE-capability-rule-ids and CAP-DOCS-document-lookup change)
  - _Requirements: AC-08_
  - **Verification**: `uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids`
- [x] **Task 3.2**: `RULE-document-reference` fragment checks and whole-citation bracket fix, with rule tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/rewrite.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/`
  - _Requirements: AC-09, AC-10_
  - **Verification**: `uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference`

## Phase 4: Repository content

- [x] **Task 4.1**: Remove the viewer rule collision, add the capability-writing and template guidance, and repair placeholders
  - **_Boundary**: `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/capability.md`, `docs/proposals/`
  - _Requirements: AC-11_
  - **Verification**: `uv run devkit rules check`
