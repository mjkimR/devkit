---
id: TASKS-viewer-area-status-view
spec: SPEC-viewer-area-status-view
plan: PLAN-viewer-area-status-view
---

# Task Breakdown: `SPEC-viewer-area-status-view` Viewer Area Status View

## Wave 1
- [x] [T-01] devkit-docs evidence: `AreaRollup.to_dict`, the shared `area_names` list and `AreaListUseCase`, the read-only index load, the CLI printing `to_dict`, with the key-set pin test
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
- [ ] [T-03] devkit-viewer page: `areas` and `area` data source members, the Areas tab with its states and sections, the Files return to the area, tagged Vitest tests (the orchestrator regenerates the committed build in `packages/devkit-viewer/src/devkit_viewer/static/`)
  - **_Boundary**: `packages/devkit-viewer/frontend/`
  - _Requirements: AC-11, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, AC-18_
  - _Depends-On: none_
  - _Exit-Check: just viewer install && just viewer lint && just viewer check && just viewer test && just viewer build_
  - _Exit-Check: uv run --frozen devkit generated check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `2ecf3b24f`; observed base `9295951c8`; tasks T-01.

1. Changes by file and task. T-01: `packages/devkit-docs/src/devkit_docs/features/evidence/usecases/area.py`
   (`AreaRollup.to_dict`, `area_names`, `AreaListUseCase`, `read_only` load, shared `_load` and `_selected`),
   `packages/devkit-docs/src/devkit_docs/features/evidence/cli/area.py` (JSON prints `to_dict`),
   `packages/devkit-docs/tests/integration/features/evidence/test_area_shared.py` (new). Orchestrator, outside leaf
   boundaries: `.devkit/architecture.toml` (`devkit_viewer` dependency `devkit_docs`, `browse` edge
   `devkit_docs.features.evidence`, public module `devkit_docs.features.evidence.usecases.area`); Living Spec drafts in
   `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/usecases/viewer/UC-read-area-status.md`,
   `docs/ux/viewer/UX-area-status.md`, `docs/steering/ux-objects.md`, `docs/architecture/ARCH-05-1-containers.md`,
   `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-07-deployment.md`,
   `docs/development/reference/viewer.md`, trace repair in `docs/decisions/2026-12/20261209-viewer-area-status-data-path.md`.
   No sync output.
2. Plan deviations and reasons. The selection passes `index.root` as `cwd` under `all_namespaces` (ignored by `select`
   there), so the rollup never reads `Path.cwd()`. The historical-only area in the test is a terminal-status document.
   `UC-read-area-status` lists its entrypoints once wave 2 creates them.
3. Checks run and results. T-01 exit (evidence pytest) 195 passed; `just lint-check` exit 0; `just check` exit 0;
   `devkit rules check` 0 errors; `devkit sync --check` exit 0. Affected tests: the changed modules are imported only by
   `devkit_docs.cli` and the evidence tests, all inside the exit run. Writer attribution from the leaf return and the
   disjoint boundary; union inspection found no other path.
4. Remaining issues. None; no expected failure carried.
5. Next-wave inputs, disposition and any user question. Release wave 2 (T-02, T-03) on the signatures above. No user
   question.
