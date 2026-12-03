---
id: TASKS-contract-evidence-platform
spec: SPEC-contract-evidence-platform
plan: PLAN-contract-evidence-platform
---
# Task Breakdown: `SPEC-contract-evidence-platform` Contract evidence backfill for harness, distribution and foundation package tests

## Phase 1: Contract markers per owned test partition

- [x] **Task 1.1**: Mark the `devkit-catalog` bundle tests that verify a DLV rule
  - **_Boundary**: packages/devkit-catalog/tests/
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-catalog/tests --collect-only -q`
- [x] **Task 1.2**: Mark the catalog and `devkit-dev` rule tests and the `devkit-dev` tool tests
  - **_Boundary**: tools/devkit-dev/tests/, packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/command_boundary/tests/, packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/heavy_imports/tests/, packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/layers/tests/, packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/layout/tests/, packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/library_output/tests/, tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/tests/, tools/devkit-dev/src/devkit_dev/bundle/rules/usecase-boundaries/tests/, .devkit/installation.json (sync output)
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest tools/devkit-dev packages/devkit-catalog/src --collect-only -q`
- [x] **Task 1.3**: Mark the `devkit-dist` tests and the `unique_code` rule tests
  - **_Boundary**: packages/devkit-dist/tests/, packages/devkit-dist/src/devkit_dist/bundles/advisory/bundle/rules/unique_code/tests/, .devkit/installation.json (sync output)
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-dist --collect-only -q`; `just test-dist`
- [x] **Task 1.4**: Mark the `devkit-agt` rules, gate, generated, package and bundle tests and its in-source rule tests
  - **_Boundary**: packages/devkit/tests/, packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/agent_asset_wording/tests/, packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/agent_guide_size/tests/, packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/skill_document_size/tests/, packages/devkit/src/devkit_agt/features/rules/services/builtins/clean_artifacts/tests/, packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/tests/, packages/devkit/src/devkit_agt/features/rules/services/builtins/file_length/tests/, packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests/, packages/devkit/src/devkit_agt/features/rules/services/builtins/secret_leak/tests/
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit --collect-only -q`
- [x] **Task 1.5**: Mark the `devkit-agt` workflow, worktree, integration, compact, isolated execution and maintenance history tests
  - **_Boundary**: packages/devkit/tests/
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit/tests --collect-only -q`
- [x] **Task 1.6**: Mark the `devkit-core`, `devkit-cli`, `devkit-mcp`, `devkit-advisory` and `devkit-starter` tests
  - **_Boundary**: packages/devkit-core/tests/, packages/devkit-cli/tests/, packages/devkit-mcp/tests/, packages/devkit-advisory/tests/, packages/devkit-starter/tests/
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-core packages/devkit-cli packages/devkit-mcp packages/devkit-advisory packages/devkit-starter --collect-only -q`

## Phase 2: Evidence measurement

- [ ] **Task 2.1**: Measure the before and after evidence counts and the unverified rules
  - **_Boundary**: specs/2026-12/20261203-contract-evidence-platform/
  - _Requirements: AC-01, AC-04_
  - **Verification**: `uv run devkit docs evidence -n 0 --format json`; `devkit docs evidence --area <value>` and `devkit docs evidence <CAP ID>` per owned area and capability
