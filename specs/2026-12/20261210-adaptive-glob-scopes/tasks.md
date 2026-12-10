---
id: TASKS-adaptive-glob-scopes
spec: SPEC-adaptive-glob-scopes
plan: PLAN-adaptive-glob-scopes
---

# Task Breakdown: `SPEC-adaptive-glob-scopes` Adaptive boundary glob scopes

## Phase 1: Implementation

- [x] **Task 1.1**: Pattern dialect helper with unit tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/utils/`,
    `packages/devkit-adaptive/tests/unit/utils/`
  - _Requirements: AC-03, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/unit/utils`
- [x] **Task 1.2**: Boundary scopes and versioned records accept patterns
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/boundary/`,
    `packages/devkit-adaptive/tests/unit/features/boundary/`,
    `packages/devkit-adaptive/tests/integration/features/boundary/`
  - _Requirements: AC-01, AC-02, AC-03, AC-05, AC-06, AC-08_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/unit/features/boundary
    packages/devkit-adaptive/tests/integration/features/boundary`
- [x] **Task 1.3**: Extension `boundary.hub_only` accepts patterns
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/extensions/models/schema.py`,
    `packages/devkit-adaptive/tests/unit/features/extensions/`,
    `packages/devkit-adaptive/tests/integration/features/extensions/`,
    `packages/devkit-adaptive/tests/integration/features/boundary/test_audit.py`
  - _Requirements: AC-04, AC-07, AC-09_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/unit/features/extensions
    packages/devkit-adaptive/tests/integration/features/boundary/test_audit.py`
- [x] **Task 1.4**: Fixture domain bundle and installed-consumer e2e cover a glob hub-only entry
  - **_Boundary**: `packages/devkit-adaptive/tests/support/fixture_domain/`,
    `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`,
    `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`
  - _Requirements: AC-01, AC-04_
  - **Verification**: `just test-e2e adaptive`
- [x] **Task 1.5**: Reference documentation of the pattern dialect
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md`,
    `docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md`, `docs/development/reference/adaptive.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08_
  - **Verification**: `uv run devkit rules check`
