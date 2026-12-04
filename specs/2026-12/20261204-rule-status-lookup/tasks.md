---
id: TASKS-rule-status-lookup
spec: SPEC-rule-status-lookup
plan: PLAN-rule-status-lookup
---

# Task Breakdown: `SPEC-rule-status-lookup` Computed rule status from contract markers, rule lookup and per-area status report

## Phase 1: Status

- [x] **Task 1**: Status service and status in `devkit docs evidence`, with unit and integration tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/unit/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/support/`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/evidence packages/devkit-docs/tests/integration/features/evidence/test_report.py`

## Phase 2: Rule lookup

- [x] **Task 2**: Rule entrypoints service, its warning and the evidence → governance edge, with unit tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/unit/features/evidence/`, `.devkit/architecture.toml`
  - _Requirements: AC-07_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/evidence/test_entrypoints.py`
- [x] **Task 3**: `devkit docs show` use case and command, with integration tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/support/`
  - _Requirements: AC-03, AC-04, AC-05, AC-06, AC-07_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/evidence/test_show.py`
- [x] **Task 4**: End-to-end run of `devkit docs show` and the status summary
  - **_Boundary**: `packages/devkit-docs/tests/e2e/features/evidence/`
  - _Requirements: AC-08_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/e2e/features/evidence`

## Phase 3: Living Spec and guidance

- [x] **Task 5**: Living Spec, README and docs bundle guidance of the blueprint
  - **_Boundary**: `docs/capabilities/documents/`, `docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md`, `docs/steering/glossary.md`, `docs/architecture/ARCH-05-2-components.md`, `packages/devkit-docs/README.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `.devkit/installation.json` (sync output), `docs/capabilities/harness/CAP-HARN-command-mount.md` (scope extension: the subcommand catalog restates the owner CAP-DOCS-contract-evidence of devkit docs evidence and show)
  - _Requirements: AC-09_
  - **Verification**: `uv run devkit sync --check` and `uv run devkit rules check --ci --base 96da3f0d8`
