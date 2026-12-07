---
id: TASKS-opt-in-contract-evidence
spec: SPEC-opt-in-contract-evidence
plan: PLAN-opt-in-contract-evidence
---

# Task Breakdown: `SPEC-opt-in-contract-evidence` Make contract evidence opt-in and retire inline review rule markers

## Phase 1: Plugin and index

- [x] **Task 1.1**: Warning validation, escalation, project lookup warning, strict option and the `invalid` index list in the plugin, with plugin tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py`, `packages/devkit-docs/src/devkit_docs/features/evidence/usecases/validate.py`, `packages/devkit-docs/src/devkit_docs/features/evidence/usecases/index.py`, `packages/devkit-docs/src/devkit_docs/features/evidence/services/index.py`, `packages/devkit-docs/src/devkit_docs/features/evidence/models/evidence.py`, `packages/devkit-docs/tests/integration/adapters/test_pytest_plugin.py`, `packages/devkit-docs/tests/unit/features/evidence/`
  - _Requirements: AC-06, AC-07, AC-08, AC-09, AC-10_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/adapters/test_pytest_plugin.py packages/devkit-docs/tests/unit/features/evidence`

## Phase 2: Evidence report and lookup

- [x] **Task 2.1**: Link-presence status, retired `--status` values, area summary and `EVIDENCE_MARKER_INVALID` in `devkit docs evidence` and `devkit docs show`, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/unit/features/evidence/`, `packages/devkit-docs/tests/e2e/features/evidence/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-11_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/unit/features/evidence`

## Phase 3: Retire the review marker

- [x] **Task 3.1**: Remove the `review` keyword from the rule parser and the `SPEC_REVIEW_MALFORMED` hygiene notice, with parser and hygiene tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/unit/features/documents/test_rule_markers.py`, `packages/devkit-spec/src/devkit_spec/base/errors.py`, `packages/devkit-spec/src/devkit_spec/features/governance/usecases/hygiene.py`, `packages/devkit-spec/tests/integration/features/governance/test_hygiene.py`
  - _Requirements: AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents/test_rule_markers.py packages/devkit-spec/tests/integration/features/governance/test_hygiene.py`
- [x] **Task 3.2**: Strip the `[review]` markers from the repository's capabilities
  - **_Boundary**: `docs/capabilities/`
  - _Requirements: AC-12_
  - **Verification**: `rg -n '^[0-9]+\. \*\*[^*]+\*\*:? \[review\]' docs/capabilities` finds nothing; `uv run devkit docs evidence -n 0 --format json`

## Phase 4: Guidance

- [x] **Task 4.1**: Opt-in link guidance and removed obligations in the `docs`, `spec` and `maintenance` bundles, with guidance tests and sync outputs
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/`, `packages/devkit-catalog/src/devkit_catalog/maintenance/`, `packages/devkit-docs/tests/`, `packages/devkit-spec/tests/integration/bundles/spec/`, `packages/devkit-catalog/tests/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-13_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec packages/devkit-docs/tests/integration/bundles packages/devkit-catalog/tests/integration/bundles`; `uv run devkit sync --check`

## Phase 5: Living Spec documents

- [x] **Task 5.1**: Land the planned rules and removals in the capabilities, the ADR supersession records, glossary, architecture, package README and install guide
  - **_Boundary**: `docs/capabilities/`, `docs/decisions/`, `docs/steering/glossary.md`, `docs/architecture/ARCH-05-2-components.md`, `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`
  - _Requirements: AC-14_
  - **Verification**: `uv run devkit rules check`
