---
id: TASKS-decouple-planned-rule-markers
spec: SPEC-decouple-planned-rule-markers
plan: PLAN-decouple-planned-rule-markers
---

# Task Breakdown: `SPEC-decouple-planned-rule-markers` Decouple planned rule markers from work IDs and simplify proposal conflict handling

## Phase 1: devkit-docs

- [x] **Task 1.1**: Bare planned grammar, rule and reference records without work, memo format 4, `refs` JSON without `marker` and no marker exemption in `RULE-document-reference`, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/src/devkit_docs/features/governance/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/`, `packages/devkit-docs/tests/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference`
- [x] **Task 1.2**: `devkit docs evidence` and `devkit docs show` without `work`/`work_status` and with `RULE_PLANNED_LINKED`, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/`
  - _Requirements: AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/evidence`

## Phase 2: devkit-spec

- [x] **Task 2.1**: `spec-planned-rules` planned inventory notices and retired work-status codes, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/base/`, `packages/devkit-spec/src/devkit_spec/features/governance/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-06_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/governance/test_hygiene.py`
- [x] **Task 2.2**: Planning worker scope without `planned-rules`, scaffolded blueprint text and handoff leaving capability files unchanged, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/worker/`, `packages/devkit-spec/src/devkit_spec/features/proposals/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-07, AC-08_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/worker/test_worker_inspect.py packages/devkit-spec/tests/integration/features/proposals`

## Phase 3: Guidance

- [x] **Task 3.1**: Docs, spec and catalog bundle guidance for bare markers, blueprint drafts, the session Doc-first lane and planned-direction settlement, with guidance tests and sync outputs
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/`, `packages/devkit-catalog/src/devkit_catalog/maintenance/`, `packages/devkit-docs/tests/`, `packages/devkit-spec/tests/`, `packages/devkit-catalog/tests/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-09_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles packages/devkit-catalog/tests` and `uv run devkit sync --check`

## Phase 4: Living Spec

- [x] **Task 4.1**: Land the planned rules and the blueprint's non-rule edits in the capabilities, use case, architecture and glossary
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-document-model.md`, `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`, `docs/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/capabilities/governance/CAP-GOV-spec-rules.md`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md`, `docs/decisions/`, `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`, `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`, `docs/steering/glossary.md`
  - _Requirements: AC-10_
  - **Verification**: `uv run devkit rules check --ci` and `rg '\[planned: ' docs/capabilities`
