---
id: TASKS-viewer-reduction
spec: SPEC-viewer-reduction
plan: PLAN-viewer-reduction
---

# Task Breakdown: `SPEC-viewer-reduction` viewer-reduction

## Wave 1
- [x] [T-01] Remove the Planning endpoint, the `source` reads and their errors; declare direct dependencies, with tests
  - **_Boundary**: `packages/devkit-viewer/src/devkit_viewer/features/`, `packages/devkit-viewer/tests/`, `packages/devkit-viewer/pyproject.toml`
  - _Requirements: AC-01, AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-viewer/tests -q_
  - _Exit-Check: uv lock --check_
- [x] [T-02] Remove the Living Spec book, its search, the supersession panel and the Planning overlay from the frontend, with tests
  - **_Boundary**: `packages/devkit-viewer/frontend/src/`, `packages/devkit-viewer/frontend/vite.config.ts`
  - _Requirements: AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: just viewer lint_
  - _Exit-Check: just viewer check_
  - _Exit-Check: just viewer test_
- [x] [T-03] Rewrite the viewer's Living Spec to the kept behavior, retire the removed contracts and record the ADR
  - **_Boundary**: `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/usecases/viewer/`, `docs/ux/viewer/`, `docs/_archive/usecases/viewer/`, `docs/_archive/ux/viewer/`, `docs/decisions/2026-12/20261208-viewer-reduction.md`, `docs/decisions/2026-11/20261110-viewer-indexed-decision-supersession.md`, `docs/decisions/2026-11/20261116-internal-repository-viewer.md`, `docs/decisions/2026-11/20261102-release-handbook.md`, `docs/decisions/2026-12/20261207-living-spec-lifecycle-status.md`, `docs/development/reference/viewer.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/steering/ux-objects.md`, `README.md`, `packages/devkit-viewer/README.md`, `packages/devkit-viewer/frontend/README.md`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check --ci --base 640cebe0e_

## Wave 2
- [x] [T-04] Apply the surviving viewer code-sweep findings to the frontend, with tests
  - **_Boundary**: `packages/devkit-viewer/frontend/src/`
  - _Requirements: AC-06, AC-07, AC-10_
  - _Depends-On: T-02_
  - _Exit-Check: just viewer lint_
  - _Exit-Check: just viewer check_
  - _Exit-Check: just viewer test_
  - _Exit-Check: uv run devkit generated check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `90dde9ea6`; observed base `640cebe0e`; tasks T-01, T-02, T-03.

1. Changes by file and task:
   T-01: deleted `packages/devkit-viewer/src/devkit_viewer/features/browse/repositories/planning.py` and
   `packages/devkit-viewer/tests/integration/features/browse/test_planning.py`; edited `usecases/read.py`,
   `models/errors.py`, `http/server.py`, `tests/integration/features/browse/test_server.py` (404 and ignored `source`
   test), `packages/devkit-viewer/pyproject.toml` (`devkit-dist`, `devkit-advisory`). Orchestrator output: `uv.lock`
   (only the `devkit-viewer` entry).
   T-02: deleted `frontend/src/api/planning.ts`, `api/planning.test.ts`, `features/document/SupersessionSummary.svelte`,
   `SupersessionSummary.test.ts`, `supersession.ts`, `supersession.test.ts`; edited `frontend/vite.config.ts` (13 retired
   tags out) and 24 files under `frontend/src/` (Read tab handbook-only with view id `read`, Proposals/Specs-only
   `KnowledgeViews`, overlay and supersession removed, kept-rule tests moved to Files, Specs or modules).
   T-03: rewrote `CAP-VIEW-repository-viewer`, `UC-read-formal-document`, `UX-browse-formal-documents`,
   `docs/development/reference/viewer.md`, both viewer READMEs and `ARCH-05-1-containers` section 2.6; retired and moved
   `UC-read-decision-supersession`, `UX-decision-supersession`, `UX-view-decision` under `docs/_archive/`; created
   `ADR-viewer-reduction`; superseded `ADR-viewer-indexed-decision-supersession`; added partial-supersession lines to
   `ADR-internal-repository-viewer` and `ADR-release-handbook`; repaired the retired-rule citation in
   `ADR-living-spec-lifecycle-status`; orchestrator repaired `docs/steering/ux-objects.md` rows naming removed surfaces.
2. Plan deviations and reasons: `uv.lock` was rewritten by the first `uv run` of T-01 (automatic relock); kept because
   `uv lock --check` passes, so it equals the orchestrator's relock. `docs/steering/ux-objects.md` added to T-03's
   boundary (a viewer-describing document in the payload's docs scope, reported by the leaf). Handbook staleness note
   points to Files instead of the book. `#independent-detail` names role artifacts only, matching the code.
3. Checks on the combined tree: `uv run --frozen pytest packages/devkit-viewer/tests -q` 131 passed; `uv lock --check`
   exit 0; `uv run devkit rules check` (working tree) 0 errors; `just viewer lint` exit 0; `just viewer check` 0 errors
   0 warnings; `just viewer test` 23 files, 224 tests passed; `rg` for retired rule IDs outside history: none. The
   `--ci` rules check reads only the committed tree and runs again after this commit.
4. Remaining issues: none for wave 1. Union inspection cannot attribute an edit by one leaf to a sibling's admitted
   path; every changed path lies in exactly one task boundary or is an orchestrator output.
5. Next-wave inputs: T-04 applies V1-V7, V9, V11-V13 on the wave 1 tree (`BundleHeader` `view` prop and the
   `SddViewer` `content` local remain for V13/V3; the Dashboard sr-only block remains for V9). Release T-04.

### Wave 2 / attempt 1 — green

Starting HEAD `c5107144f`; observed base `640cebe0e`; task T-04.

1. Changes by file and task (T-04, all under `packages/devkit-viewer/frontend/src/`): V1 `SddViewer.svelte` theme
   prop without default, tests in `App.test.ts` and `SddViewer.test.ts`; V2 `api/documents.ts`; V3 `SddViewer.svelte`,
   `features/document/DocumentViewer.svelte`; V4 `decodeBlobBytes`/`decodeBlobText` in `api/repository.ts` used by
   `api/documents.ts`, `api/artifacts.ts`, `SddViewer.svelte`; V5 `api/roadmap.ts` with a test in `api/roadmap.test.ts`;
   V6 `isProposalPath`/`isFeedbackPath` in `api/identity.ts` used by `api/roadmap.ts`, `features/dashboard/loading.ts`,
   `features/dashboard/dashboard.ts`, `features/knowledge/KnowledgeViews.svelte`; V7 `readBlobs` in `api/repository.ts`
   used by `api/milestones.ts`, `features/dashboard/loading.ts`, `api/roadmap.ts`; V9
   `features/dashboard/DashboardView.svelte` and its test; V11 typed `api/repository.ts` and fixture shapes in seven
   test files; V12 `api/roadmap.ts`, `features/dashboard/dashboard.ts`; V13 `features/knowledge/BundleHeader.svelte`.
   Orchestrator output: `packages/devkit-viewer/src/devkit_viewer/static/` (`index.html`, page JS and CSS chunks)
   by `uv run devkit generated regen viewer-assets`.
2. Plan deviations and reasons: `scanDocuments` and `repositoryImages` keep their own queues (mixed tree/blob jobs;
   per-image byte budget), and `textBytes` keeps its BOM-preserving decode; `references.ts` keeps its bundle-anchor
   regex (not a proposal predicate); the roadmap loader uses continuous workers of six instead of fixed batches.
3. Checks on the combined tree: `just viewer lint` exit 0; `just viewer check` 0 errors 0 warnings; `just viewer test`
   23 files, 227 tests passed; `uv run devkit generated regen viewer-assets` regenerated 1; `uv run devkit generated
   check` reads the committed tree and runs after this commit.
4. Remaining issues: none.
5. Next-wave inputs: none; whole-spec review follows.

