---
id: TASKS-area-blockers-overlay
spec: SPEC-area-blockers-overlay
plan: PLAN-area-blockers-overlay
---

# Task Breakdown: `SPEC-area-blockers-overlay` Area Blockers Overlay for devkit docs area

## Wave 1
- [x] [T-01] devkit-docs: the `devkit.docs.blockers` group contract (result model, loader, `DOCS_BLOCKERS_PARTIAL`, group-neutral `DOCS_OVERLAY_FAILED` fix) and the `area --blockers` layer, with unit and integration tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/`, `packages/devkit-docs/tests/`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/integration/features/documents -q_
- [x] [T-02] devkit-spec: the blockers provider on the shared active-work discovery, its entry point and the `scope` feature edge, with a Git fixture integration test
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/scope/`, `packages/devkit-spec/tests/`, `packages/devkit-spec/pyproject.toml`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/features/scope -q_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: uv run --frozen devkit rules check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `a6aee5b5e`; observed base `25105d350`; tasks T-01, T-02.

1. Changes by file and task. T-01: `packages/devkit-docs/src/devkit_docs/features/documents/models/blockers.py`,
   `packages/devkit-docs/src/devkit_docs/features/documents/services/blockers.py` (new),
   `packages/devkit-docs/src/devkit_docs/features/documents/__init__.py`, `packages/devkit-docs/src/devkit_docs/base/errors.py`,
   `packages/devkit-docs/src/devkit_docs/features/evidence/usecases/area.py`,
   `packages/devkit-docs/src/devkit_docs/features/evidence/cli/area.py`,
   `packages/devkit-docs/tests/support/docs_support/blockers.py`, `packages/devkit-docs/tests/unit/features/documents/test_blockers.py`,
   `packages/devkit-docs/tests/integration/features/evidence/test_area_blockers.py` (new),
   `packages/devkit-docs/tests/integration/features/evidence/test_area.py` (summary line and JSON keys gain `blockers`).
   T-02: `packages/devkit-spec/src/devkit_spec/features/scope/services/active_work.py` (shared `discover_work`),
   `packages/devkit-spec/src/devkit_spec/features/scope/services/blockers.py` (new), `packages/devkit-spec/pyproject.toml`
   (entry point), `packages/devkit-spec/tests/integration/features/scope/test_blockers.py` (new). Orchestrator, before the
   wave: `.devkit/architecture.toml` (`feature_dependencies.scope` gains `devkit_agt.features.workflow`, commit `a6aee5b5e`).
   No sync output.
2. Plan deviations and reasons. The area layer reuses `Blocker` (no separate `AreaBlocker`); a unit whose envelopes are
   unreadable still reports its dependency items, read from the anchor already loaded.
3. Checks run and results. `just lint-check` exit 0; `just check` exit 0; `just test-affected` (selection fell back to
   `mode=full`) 7984 passed, 4 skipped; `uv run --frozen devkit rules check` 0 errors; `devkit sync --check` clean;
   `devkit generated check` 0 stale. The T-01 and T-02 pytest exits are inside the full run (leaves also ran them: 764
   and 150 passed). Writer attribution came from the leaves' returns and disjoint boundaries; union inspection found
   no path outside T-01, T-02 and the orchestrator's Living Spec edits.
4. Remaining issues. None; no expected failure carried.
5. Next-wave inputs, disposition and any user question. Final wave; release to review. No user question.

### Wave 1 / attempt 2 — green

Starting HEAD `0a4843148`; observed base `25105d350`; tasks T-01, T-02 (post-review repair inside T-02's boundary).

1. Changes by file and task. T-02: `packages/devkit-spec/src/devkit_spec/features/scope/services/blockers.py` (a blank
   summary falls back to the item ID), `packages/devkit-spec/tests/integration/features/scope/test_blockers.py`
   (contract markers, untitled-feedback test), commit `484470395`. Orchestrator Living Spec and reconcile edits
   outside the leaf boundaries. No sync output.
2. Plan deviations and reasons. None beyond attempt 1.
3. Checks run and results. On `c52c5ccb0`: `just lint-check` exit 0; `just check` exit 0; `just test-affected` (fell back
   to `mode=full`) 7985 passed, 4 skipped; `devkit rules check` 0 errors; `devkit sync --check` clean;
   `devkit generated check` 0 stale.
4. Remaining issues. None; no expected failure carried.
5. Next-wave inputs, disposition and any user question. Final wave; release to the final change report. No user
   question.
