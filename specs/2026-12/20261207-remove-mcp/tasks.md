---
id: TASKS-remove-mcp
spec: SPEC-remove-mcp
plan: PLAN-remove-mcp
---

# Task Breakdown: `SPEC-remove-mcp` Remove the MCP surface

## Wave 1
- [ ] [T-01] Delete the devkit-mcp package and its packaging, tooling and repository-level tests
  - **_Boundary**: `packages/devkit-mcp/`, `pyproject.toml`, `uv.lock`, `packages/devkit/pyproject.toml`, `scripts/_lib.sh`, `scripts/module.sh`, `scripts/affected_tests.py`, `scripts/releases/install.py`, `tests/e2e/`, `tools/devkit-dev/`, `packages/devkit/tests/integration/package/`, `packages/devkit/tests/e2e/package/`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv lock --check_
  - _Exit-Check: uv run pytest packages/devkit/tests/integration/package tools/devkit-dev -q_

## Wave 2
- [ ] [T-02] Remove MCP registration, configuration, execution binding and transport contracts from devkit-dist and devkit-core
  - **_Boundary**: `packages/devkit-dist/`, `packages/devkit-core/`, `packages/devkit-advisory/src/devkit/advisory/error.py`
  - _Requirements: AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit-dist packages/devkit-core -q -p no:randomly_
- [ ] [T-03] Remove MCP guard calls, registration sync and MCP text from devkit-agt and devkit-spec
  - **_Boundary**: `packages/devkit/src/`, `packages/devkit/README.md`, `packages/devkit/tests/integration/features/`, `packages/devkit/tests/e2e/features/`, `packages/devkit-spec/`, `packages/devkit-viewer/README.md`
  - _Requirements: AC-05, AC-06, AC-07_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit/tests/integration/features packages/devkit-spec/tests/integration -q_
- [ ] [T-04] Retire and rewrite MCP capabilities, use cases and operations; record the superseding ADR
  - **_Boundary**: `docs/capabilities/`, `docs/usecases/`, `docs/operations/`, `docs/steering/glossary.md`, `docs/decisions/`, `docs/_archive/capabilities/`, `docs/_archive/operations/`
  - _Requirements: AC-08_
  - _Depends-On: T-01_
  - _Exit-Check: uv run devkit rules check docs_
- [ ] [T-05] Rewrite architecture, development references, guides and repository documents without MCP
  - **_Boundary**: `docs/architecture/`, `docs/development/`, `guides/`, `README.md`
  - _Requirements: AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run devkit rules check docs/architecture docs/development_

## Wave handoffs
