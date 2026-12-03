---
id: PLAN-contract-evidence-platform
spec: SPEC-contract-evidence-platform
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-contract-evidence-platform` Contract evidence backfill for harness, distribution and foundation package tests

## 1. Architecture Overview & Impact
- Target Area: capabilities/harness/

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `packages/devkit/tests/`
- `packages/devkit-dist/tests/`
- `packages/devkit-core/tests/`
- `packages/devkit-cli/tests/`
- `packages/devkit-mcp/tests/`
- `packages/devkit-advisory/tests/`
- `packages/devkit-catalog/tests/`
- `packages/devkit-starter/tests/`
- `tools/devkit-dev/tests/`
- `packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/agent_asset_wording/tests/`
- `packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/agent_guide_size/tests/`
- `packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/skill_document_size/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/clean_artifacts/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/file_length/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/secret_leak/tests/`
- `packages/devkit-dist/src/devkit_dist/bundles/advisory/bundle/rules/unique_code/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/command_boundary/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/heavy_imports/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/layers/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/layout/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/library_output/tests/`
- `tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/tests/`
- `tools/devkit-dev/src/devkit_dev/bundle/rules/usecase-boundaries/tests/`

### Excluded Boundaries:
- `docs/decisions/`
- `specs/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
