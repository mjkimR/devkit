---
id: TASKS-area-status-rollup-and-adr-traces
spec: SPEC-area-status-rollup-and-adr-traces
plan: PLAN-area-status-rollup-and-adr-traces
---

# Task Breakdown: `SPEC-area-status-rollup-and-adr-traces` Computed Area Status Rollup and ADR Outcome Traces

## Phase 1: Implementation

- [ ] **Task 1**: Decision outcome trace parser, file reader and trace state, exported from the documents feature,
  with unit and integration tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/unit/features/documents/test_traces.py`, `packages/devkit-docs/tests/integration/features/documents/test_trace_state.py`, `docs/capabilities/documents/CAP-DOCS-document-model.md`
  - _Requirements: AC-10, AC-11_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents/test_traces.py packages/devkit-docs/tests/integration/features/documents/test_trace_state.py`
- [ ] **Task 2**: `devkit.hygiene` extension `docs-adr-traces` with `DOCS_ADR_TRACE_PLANNED_STALE`, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/adr_traces.py`, `packages/devkit-docs/src/devkit_docs/base/errors.py`, `packages/devkit-docs/pyproject.toml`, `packages/devkit-docs/tests/integration/features/governance/test_adr_traces.py`, `docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md`, `docs/architecture/ARCH-05-2-components.md`
  - _Requirements: AC-12_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/governance/test_adr_traces.py`
- [ ] **Task 3**: `devkit docs area` use case and command with evidence and active-work layers, namespaces and JSON,
  with tests and the package README
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/src/devkit_docs/base/errors.py`, `packages/devkit-docs/tests/integration/features/evidence/test_area.py`, `packages/devkit-docs/README.md`, `docs/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/capabilities/documents/CAP-DOCS-namespaces.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/evidence/test_area.py`
