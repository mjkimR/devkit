---
id: TASKS-worker-inspect-scope-add
spec: SPEC-worker-inspect-scope-add
plan: PLAN-worker-inspect-scope-add
---

# Task Breakdown: `SPEC-worker-inspect-scope-add` Additive scope paths for devkit spec worker inspect

## Phase 1: Implementation

- [x] **Task 1**: Add the additive `--scope-add` input to worker inspection with its input-error contract and tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/worker/cli/commands.py`, `packages/devkit-spec/src/devkit_spec/features/worker/usecases/inspect.py`, `packages/devkit-spec/tests/integration/features/worker/test_worker_inspect.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run --frozen pytest packages/devkit-spec/tests/integration/features/worker`

- [x] **Task 2**: Point Host wave validation guidance, the capability and the README at `--scope-add` and resolve the source feedback
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/worker.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `packages/devkit-spec/README.md`, `specs/2026-12/20261210-cli-prune-features/feedback/wave-sync-output-fails-worker-inspect-scope.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-05, AC-06_
  - **Verification**: `uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`, `uv run --frozen devkit sync --check`, `uv run --frozen devkit rules check`
