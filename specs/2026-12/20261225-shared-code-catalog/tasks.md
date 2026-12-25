---
id: TASKS-shared-code-catalog
spec: SPEC-shared-code-catalog
plan: PLAN-shared-code-catalog
---

# Task Breakdown: `SPEC-shared-code-catalog` Find and reuse shared code through source markers and a topic map

- [x] **Task 1**: Marker grammar and `[tool.shared]` configuration, with unit tests
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/features/shared/`, `packages/devkit-agt/tests/unit/features/shared/`, `.devkit/architecture.toml`
  - _Requirements: AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-agt/tests/unit/features/shared`
- [x] **Task 2**: `devkit shared map` with its steps, codes and mount, with integration tests
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/features/shared/`, `packages/devkit-agt/tests/integration/features/shared/`, `packages/devkit-agt/pyproject.toml`, `packages/devkit-dist/src/devkit_dist/cli.py`, `docs/capabilities/harness/CAP-HARN-shared-code.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-10_
  - **Verification**: `uv run pytest packages/devkit-agt/tests/integration/features/shared`, `just test-dist`
- [x] **Task 3**: The marker rules and `RULE-function-copy` with guides, tests and the preset `shared-code`
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/`, `packages/devkit-agt/tests/`
  - _Requirements: AC-06, AC-07, AC-08, AC-09_
  - **Verification**: `uv run pytest packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/rules`
- [x] **Task 4**: `context/shared-code.md` and the planning, implementer and session links to it
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, `packages/devkit-development/tests/`
  - _Requirements: AC-11_
  - **Verification**: `uv run devkit sync --check`, `just rules-check`
- [x] **Task 5**: Three questions in the `code-sweep` cleanup checklist
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/`
  - _Requirements: AC-12_
  - **Verification**: `uv run devkit sync --check`
- [x] **Task 6**: Merge the five groups of equal functions or give each a reason
  - **_Boundary**: `packages/devkit-development/src/`, `packages/devkit-docs/src/`, `packages/devkit-agt/src/`, `packages/devkit-dist/src/`, `libs/devkit-core/src/`, `bundles/devkit-catalog/src/devkit_catalog/cli_tool/`
  - _Requirements: AC-13_
  - **Verification**: `uv run devkit rules check`
- [x] **Task 7**: Topics, paths, preset and markers of this repository, with one marker decision per earlier consolidation
  - **_Boundary**: `.devkit/config.toml`, `libs/`, `packages/`, `extensions/devkit-viewer/frontend/src/`, `specs/2026-12/20261225-shared-code-catalog/marker-decisions.md`
  - _Requirements: AC-13_
  - **Verification**: `uv run devkit rules check`, `uv run devkit shared map --for packages/devkit-docs`
