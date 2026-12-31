---
id: TASKS-working-context-host-only
spec: SPEC-working-context-host-only
plan: PLAN-working-context-host-only
---

# Task Breakdown for `SPEC-working-context-host-only`

## Wave 1

- [ ] [T-01] Runtime and store with Host isolation and version tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/services/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/models/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py`, `packages/devkit-dist/tests/unit/features/project/test_working_context.py`, `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/unit/features/project/test_working_context.py packages/devkit-dist/tests/integration/features/project/test_context_store.py_
- [ ] [T-02] Expose only personal operations and verify checkout recovery end to end
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`, `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/cli/test_context.py packages/devkit-dist/tests/e2e/cli/test_working_context.py_
- [ ] [T-03] Cut delegate note guidance and test installed Host path
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/tests/integration/bundles/test_context_retirement.py`, `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`
  - _Requirements: AC-01, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/test_working_context.py_
- [ ] [T-04] Address the compact cue to the Host and verify signal isolation
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/host/services/reminder.py`, `packages/devkit-dist/tests/integration/features/host/test_reminder.py`, `packages/devkit-dist/src/devkit_dist/bundles/context_reminder/bundle/hooks/refresh.toml`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/host/test_reminder.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base aba851cc9_
  - _Exit-Check: uv run devkit rules check_
