---
id: TASKS-viewer-reduction
spec: SPEC-viewer-reduction
plan: PLAN-viewer-reduction
---

# Task Breakdown: `SPEC-viewer-reduction` viewer-reduction

## Wave 1
- [ ] [T-01] Remove the Planning endpoint, the `source` reads and their errors; declare direct dependencies, with tests
  - **_Boundary**: `packages/devkit-viewer/src/devkit_viewer/features/`, `packages/devkit-viewer/tests/`, `packages/devkit-viewer/pyproject.toml`
  - _Requirements: AC-01, AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-viewer/tests -q_
  - _Exit-Check: uv lock --check_
- [ ] [T-02] Remove the Living Spec book, its search, the supersession panel and the Planning overlay from the frontend, with tests
  - **_Boundary**: `packages/devkit-viewer/frontend/src/`, `packages/devkit-viewer/frontend/vite.config.ts`
  - _Requirements: AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: just viewer lint_
  - _Exit-Check: just viewer check_
  - _Exit-Check: just viewer test_
- [ ] [T-03] Rewrite the viewer's Living Spec to the kept behavior, retire the removed contracts and record the ADR
  - **_Boundary**: `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/usecases/viewer/`, `docs/ux/viewer/`, `docs/_archive/usecases/viewer/`, `docs/_archive/ux/viewer/`, `docs/decisions/2026-12/20261208-viewer-reduction.md`, `docs/decisions/2026-11/20261110-viewer-indexed-decision-supersession.md`, `docs/decisions/2026-11/20261116-internal-repository-viewer.md`, `docs/decisions/2026-11/20261102-release-handbook.md`, `docs/decisions/2026-12/20261207-living-spec-lifecycle-status.md`, `docs/development/reference/viewer.md`, `docs/architecture/ARCH-05-1-containers.md`, `README.md`, `packages/devkit-viewer/README.md`, `packages/devkit-viewer/frontend/README.md`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check --ci --base 640cebe0e_

## Wave 2
- [ ] [T-04] Apply the surviving viewer code-sweep findings to the frontend, with tests
  - **_Boundary**: `packages/devkit-viewer/frontend/src/`
  - _Requirements: AC-06, AC-07, AC-10_
  - _Depends-On: T-02_
  - _Exit-Check: just viewer lint_
  - _Exit-Check: just viewer check_
  - _Exit-Check: just viewer test_
  - _Exit-Check: uv run devkit generated check_

## Wave handoffs
