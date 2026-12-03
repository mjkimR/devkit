---
id: TASKS-contract-evidence-docs
spec: SPEC-contract-evidence-docs
plan: PLAN-contract-evidence-docs
---

# Task Breakdown: `SPEC-contract-evidence-docs` Contract evidence backfill for devkit-docs and devkit-viewer tests

## Phase 1: Tagging

- [x] **Task 1.1**: Tag devkit-docs core tests that verify CAP-DOCS, CAP-GOV-spec-rules or CAP-TRACE-code-entrypoints rules
  - **_Boundary**: `packages/devkit-docs/tests/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest --collect-only -q packages/devkit-docs/tests`
- [x] **Task 1.2**: Tag docs bundle rule tests whose check a capability rule states
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/code_entrypoints/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/decision_supersession/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/steering_documents/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/traceability_link/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_coverage/tests/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_links/tests/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest --collect-only -q packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules && uv run devkit sync --check`
- [x] **Task 1.3**: Tag devkit-viewer tests that verify CAP-VIEW-repository-viewer rules
  - **_Boundary**: `packages/devkit-viewer/tests/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest --collect-only -q packages/devkit-viewer/tests`

## Phase 2: Evidence report

- [x] **Task 2.1**: Measure evidence counts after tagging and list unverified primary rules in the final change report
  - **_Boundary**: `specs/2026-12/20261203-contract-evidence-docs/`
  - _Requirements: AC-04_
  - **Verification**: `uv run devkit docs evidence --area documents -n 0 && uv run devkit docs evidence --area viewer -n 0`
