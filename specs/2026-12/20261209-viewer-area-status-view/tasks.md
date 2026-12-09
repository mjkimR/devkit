---
id: TASKS-viewer-area-status-view
spec: SPEC-viewer-area-status-view
plan: PLAN-viewer-area-status-view
---

# Task Breakdown: `SPEC-viewer-area-status-view` Viewer Area Status View

## Wave 1
- [ ] [T-01] devkit-docs evidence: `AreaRollup.to_dict`, the shared `area_names` list and `AreaListUseCase`, the read-only index load, the CLI printing `to_dict`, with the key-set pin test
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/unit/features/evidence/`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/unit/features/evidence -q_

## Wave 2
- [ ] [T-02] devkit-viewer server: the optional `docs` extra, the area use cases and endpoints with their errors, the import and dependency checks, the `viewer-docs` release variant, and the README (the orchestrator writes the `.devkit/architecture.toml` declarations before the wave)
  - **_Boundary**: `packages/devkit-viewer/src/devkit_viewer/features/browse/`, `packages/devkit-viewer/tests/`, `packages/devkit-viewer/pyproject.toml`, `packages/devkit-viewer/README.md`, `scripts/releases/install.py`, `uv.lock`, `packages/devkit/tests/integration/package/test_selective_releases.py` (scope extension: test mirror of scripts/releases/install.py for the viewer-docs variant, AC-10)
  - _Requirements: AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-viewer/tests packages/devkit/tests/integration/package/test_selective_releases.py -q_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: uv run --frozen devkit sync --check_
- [ ] [T-03] devkit-viewer page: `areas` and `area` data source members, the Areas tab with its states and sections, the Files return to the area, tagged Vitest tests and the regenerated committed build
  - **_Boundary**: `packages/devkit-viewer/frontend/`, `packages/devkit-viewer/src/devkit_viewer/static/`
  - _Requirements: AC-11, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, AC-18_
  - _Depends-On: none_
  - _Exit-Check: just viewer install && just viewer lint && just viewer check && just viewer test && just viewer build_
  - _Exit-Check: uv run --frozen devkit generated check_
