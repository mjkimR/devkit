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
- [x] [T-02] devkit-viewer server: the optional `docs` extra, the area use cases and endpoints with their errors, the import and dependency checks, the `viewer-docs` release variant, and the README (the orchestrator writes the `.devkit/architecture.toml` declarations before the wave)
  - **_Boundary**: `packages/devkit-viewer/src/devkit_viewer/features/browse/`, `packages/devkit-viewer/tests/`, `packages/devkit-viewer/pyproject.toml`, `packages/devkit-viewer/README.md`, `scripts/releases/install.py`, `uv.lock`, `packages/devkit/tests/integration/package/test_selective_releases.py` (scope extension: test mirror of scripts/releases/install.py for the viewer-docs variant, AC-10)
  - _Requirements: AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-viewer/tests packages/devkit/tests/integration/package/test_selective_releases.py -q_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: uv run --frozen devkit sync --check_
- [x] [T-03] devkit-viewer page: `areas` and `area` data source members, the Areas tab with its states and sections, the Files return to the area, tagged Vitest tests (the orchestrator regenerates the committed build in `packages/devkit-viewer/src/devkit_viewer/static/`)
  - **_Boundary**: `packages/devkit-viewer/frontend/`, `packages/devkit-docs/tests/integration/features/governance/test_ux_repository_usecases.py` (scope extension: the repository test pinning docs/usecases screen citations must list the steps of the new UC-read-area-status on UX-area-status, AC-12)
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

### Wave 2 / attempt 1 — green

Starting HEAD `08dcb9f9f`; observed base `9295951c8`; tasks T-02, T-03.

1. Changes by file and task. T-02: `packages/devkit-viewer/pyproject.toml` (extra `docs = ["devkit-docs==0.1.7"]`,
   workspace source), `packages/devkit-viewer/src/devkit_viewer/features/browse/usecases/area.py` (new),
   `packages/devkit-viewer/src/devkit_viewer/features/browse/models/errors.py`,
   `packages/devkit-viewer/src/devkit_viewer/features/browse/http/server.py`,
   `packages/devkit-viewer/tests/integration/test_imports.py`,
   `packages/devkit-viewer/tests/integration/features/browse/test_area.py` (new), `packages/devkit-viewer/README.md`,
   `scripts/releases/install.py`, `packages/devkit/tests/integration/package/test_selective_releases.py` (scope
   extension). T-03: `packages/devkit-viewer/frontend/src/api/repository.ts`, `src/api/repository.test.ts`,
   `src/testing/source.ts`, `src/features/areas/AreasView.svelte` and `AreasView.test.ts` (new), `src/SddViewer.svelte`,
   `src/SddViewer.test.ts`, `src/components/shared/NavigationRail.svelte`, `vite.config.ts`. Orchestrator: `uv.lock`
   (relock), `packages/devkit-viewer/src/devkit_viewer/static/` (`just viewer build`),
   `packages/devkit-viewer/frontend/README.md` (data source members and `areas` view),
   `packages/devkit-docs/tests/integration/features/governance/test_ux_repository_usecases.py` (scope extension on
   T-03: the repository test pinning use case screen citations lists UC-read-area-status), entrypoints restored on
   `docs/usecases/viewer/UC-read-area-status.md`. No sync output.
2. Plan deviations and reasons. `ReadAreaUseCase.execute(repo, name)` checks the name itself. The Summary heading has
   no count (its items carry the values); the install pointer shows when the unavailable message names the extra. The
   data source has no rule-ID tag: "One data source" is a bullet, not a rule. No version bump: `test_lockstep.py`
   accepts the extra's exact pin, and release metadata re-versions exact-pin dependents.
3. Checks run and results. T-02 exit pytest 164 passed; `just lint-check` exit 0; `just check` exit 0; `just viewer
   lint`, `check`, `test` (255 passed) and `build` exit 0 (`node_modules` linked from the primary checkout by
   `scripts/viewer.sh`, `just viewer install` not run); `devkit generated check` stale=0; `devkit rules check` 0
   errors; `devkit sync --check` exit 0; `just test-affected` (fell back to `mode=full`) first run 1 failed
   (`test_ux_repository_usecases.py::test_every_use_case_of_this_repository_parses`, the new use case), after the
   repair 8008 passed, 4 skipped. Writer attribution from the leaf returns and disjoint boundaries; union inspection
   found no path outside T-02, T-03 and the orchestrator edits above.
4. Remaining issues. None; no expected failure carried.
5. Next-wave inputs, disposition and any user question. Final wave; release to review. No user question.

### Wave 2 / attempt 2 — green

Starting HEAD `4bb35707b`; observed base `9295951c8`; tasks T-02, T-03 (post-review repair inside T-03's boundary).

1. Changes by file and task. T-03: `packages/devkit-viewer/frontend/src/features/areas/AreasView.svelte` (section
   counts from `summary.caps`, `docs`, `adrs`, `ops`) and `AreasView.test.ts` (summary and rows disagree), commit
   `59a77ed8e`. Orchestrator: regenerated `packages/devkit-viewer/src/devkit_viewer/static/`; Living Spec and
   reconcile wording outside the leaf boundaries (`CAP-VIEW-repository-viewer` summary and §4.6 rule 8,
   `UX-area-status` §2, `ARCH-05-2-components` §1.1, spec.md AC-13). No sync output.
2. Plan deviations and reasons. The Summary heading carries no count; list sections take the summary's count where it
   carries one (review-01).
3. Checks run and results. On `5789c5a75`: `just lint-check` exit 0; `just check` exit 0; `just viewer lint`, `check`,
   `test` (255 passed) and `build` exit 0; `devkit generated check` stale=0; `devkit rules check --ci --base 9295951c8`
   0 errors; `devkit sync --check` exit 0; `just test-affected` (fell back to `mode=full`) 8008 passed, 4 skipped.
4. Remaining issues. None; no expected failure carried.
5. Next-wave inputs, disposition and any user question. Final wave; release to the final change report. No user
   question.
