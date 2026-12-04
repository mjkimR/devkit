---
id: TASKS-review-verified-rules
spec: SPEC-review-verified-rules
plan: PLAN-review-verified-rules
---

# Task Breakdown: `SPEC-review-verified-rules` Review-verified rule status

## Phase 1: Marker feature

- [x] **Task 1.1**: Parse the bare `[review]` marker and its lookalikes, with unit tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/features/documents/, packages/devkit-docs/tests/unit/features/documents/test_rule_markers.py
  - _Requirements: AC-01_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents/test_rule_markers.py`
- [x] **Task 1.2**: Review status, `RULE_REVIEW_TESTED`, reporting and `--status` in `evidence` and `show`, with tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/features/evidence/, packages/devkit-docs/tests/unit/features/evidence/, packages/devkit-docs/tests/integration/features/evidence/, packages/devkit-docs/tests/e2e/features/evidence/, packages/devkit-docs/tests/support/docs_support/contract.py, packages/devkit-docs/README.md, docs/steering/glossary.md (scope extension: the Rule status entry restates the CAP-DOCS-contract-evidence status values, which gain review)
  - _Requirements: AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/evidence packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/e2e/features/evidence`
- [x] **Task 1.3**: Hygiene notice `SPEC_REVIEW_MALFORMED`, with tests
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/base/errors.py, packages/devkit-spec/src/devkit_spec/features/governance/, packages/devkit-spec/tests/integration/features/governance/test_hygiene.py
  - _Requirements: AC-06_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/governance/test_hygiene.py`
- [x] **Task 1.4**: Guidance on the marker and its criterion in the bundle assets, then `devkit sync`
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md, packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/capability.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md, packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md, packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py, .devkit/installation.json (sync output)
  - _Requirements: AC-07_
  - **Verification**: `uv run devkit sync --check`

## Phase 2: Backfill

- [x] **Task 2.1**: Judge each re-derived unverified rule once, record the table and add the `[review]` markers
  - **_Boundary**: docs/capabilities/, specs/2026-12/20261204-review-verified-rules/materials/
  - _Requirements: AC-08_
  - **Verification**: `uv run devkit docs evidence --status unverified -n 0 --format json` and `--status review` compared with `materials/backfill-judgment.md`
