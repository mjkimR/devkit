---
id: TASKS-working-context-host-only
spec: SPEC-working-context-host-only
plan: PLAN-working-context-host-only
---

# Task Breakdown for `SPEC-working-context-host-only`

## Wave 1

- [x] [T-01] Runtime and store with Host isolation and version tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/services/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/models/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py`, `packages/devkit-dist/tests/unit/features/project/test_working_context.py`, `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/unit/features/project/test_working_context.py packages/devkit-dist/tests/integration/features/project/test_context_store.py_
- [x] [T-02] Expose only personal operations and verify checkout recovery end to end
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`, `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/cli/test_context.py packages/devkit-dist/tests/e2e/cli/test_working_context.py_
- [x] [T-03] Cut delegate note guidance and test installed Host path
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/tests/integration/bundles/test_context_retirement.py`, `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`
  - _Requirements: AC-01, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/test_working_context.py_
- [x] [T-04] Address the compact cue to the Host and verify signal isolation
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/host/services/reminder.py`, `packages/devkit-dist/tests/integration/features/host/test_reminder.py`, `packages/devkit-dist/src/devkit_dist/bundles/context_reminder/bundle/hooks/refresh.toml`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/host/test_reminder.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base aba851cc9_
  - _Exit-Check: uv run devkit rules check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD d7ead5d11d49bcc8f69aba75e923dcbe23a702e7. Base milestone/agent-working-context at aba851cc9a58fd27a023af72f6331889335c9a7e. T-01, T-02, T-03, T-04.

1. T-01 through T-04 stayed within the declared paths. The Host refreshed .devkit/installation.json (sync output). Return lists and the union matched. Union inspection cannot attribute edits within a sibling's boundary.
2. The Host brought forward the documentation changes in plan section 2 because CLI contract checks rejected references to the removed command. The Host updated the reviewed harness contract digest in T-03's inventory. The hook registration was unchanged.
3. Combined focused checks passed 238 tests. Lint, types, 29 rules, affected tests with full fallback (11557 passed, 4 skipped) and E2E (512 passed, 13 skipped) passed. A separate Git fixture on the native thread recovered two notes and excluded another caller. No declared checks omitted.
4. No remaining failures or unassigned deliverables.
5. Ready for independent review. No next wave.
