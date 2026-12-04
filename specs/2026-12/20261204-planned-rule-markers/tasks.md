---
id: TASKS-planned-rule-markers
spec: SPEC-planned-rule-markers
plan: PLAN-planned-rule-markers
---

# Task Breakdown: `SPEC-planned-rule-markers` In-text planned and partial rule markers with relaxed living-spec guidance

## Phase 1: devkit-docs

- [x] **Task 1.1**: Marker parsing on rule lines, the rule record and reference `marker` fields and the memo version, with unit and integration tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents`
- [x] **Task 1.2**: `RULE-document-reference` never reports a marker reference and its fix still rewrites them, with the rule guide and tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/`
  - _Requirements: AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests`

## Phase 2: devkit-spec

- [x] **Task 2.1**: The `spec-planned-rules` hygiene extension, its three notices and entry point, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/governance/`, `packages/devkit-spec/src/devkit_spec/base/errors.py`, `packages/devkit-spec/pyproject.toml`, `packages/devkit-spec/tests/`
  - _Requirements: AC-05_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/governance/test_hygiene.py`
- [x] **Task 2.2**: Worker inspection scope of a proposal's planned-rule files and the `target-docs.md` scaffold wording, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/worker/`, `packages/devkit-spec/src/devkit_spec/features/proposals/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-06, AC-07_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/worker/test_worker_inspect.py packages/devkit-spec/tests/integration/features/proposals/test_proposal_scaffold.py`

## Phase 3: Guidance and Living Spec

- [x] **Task 3.1**: Docs and spec bundle guidance of blueprint §5, synced
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, `packages/devkit-spec/tests/`, `packages/devkit-docs/tests/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-08_
  - **Verification**: `uv run devkit sync --check`
- [x] **Task 3.2**: Capability and use case changes of blueprint §1 and §2
  - **_Boundary**: `docs/capabilities/`, `docs/usecases/governance/UC-keep-the-living-spec-consistent.md`, `docs/architecture/ARCH-04-1-ecosystem-boundaries.md` (scope extension: restates the planning-worker write scope of CAP-DLV-delivery-roles that this change widens), `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md` (scope extension: restates CAP-DLV-proposal-planning rules 13 and 17 that this change adds to Planning)
  - _Requirements: AC-09_
  - **Verification**: `uv run devkit rules check --ci --base 6147e6683`
