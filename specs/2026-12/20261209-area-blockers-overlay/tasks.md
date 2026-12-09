---
id: TASKS-area-blockers-overlay
spec: SPEC-area-blockers-overlay
plan: PLAN-area-blockers-overlay
---

# Task Breakdown: `SPEC-area-blockers-overlay` Area Blockers Overlay for devkit docs area

## Wave 1
- [ ] [T-01] devkit-docs: the `devkit.docs.blockers` group contract (result model, loader, `DOCS_BLOCKERS_PARTIAL`, group-neutral `DOCS_OVERLAY_FAILED` fix) and the `area --blockers` layer, with unit and integration tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/`, `packages/devkit-docs/tests/`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/integration/features/documents -q_
- [ ] [T-02] devkit-spec: the blockers provider on the shared active-work discovery, its entry point and the `scope` feature edge, with a Git fixture integration test
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/scope/`, `packages/devkit-spec/tests/`, `packages/devkit-spec/pyproject.toml`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/features/scope -q_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: uv run --frozen devkit rules check_

## Wave handoffs
