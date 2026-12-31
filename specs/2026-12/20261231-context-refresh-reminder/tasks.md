---
id: TASKS-context-refresh-reminder
spec: SPEC-context-refresh-reminder
plan: PLAN-context-refresh-reminder
---

# Tasks for `SPEC-context-refresh-reminder`

- [ ] **Task 1**: Ship and verify optional registration and stateless compact dispatch.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/discovery.py`, `tests/e2e/smoke.sh`, `packages/devkit-dist/pyproject.toml`, `packages/devkit-dist/README.md`, `packages/devkit-dist/src/devkit_dist/bundles/context_reminder/__init__.py`, `packages/devkit-dist/src/devkit_dist/bundles/context_reminder/bundle/bundle.toml`, `packages/devkit-dist/src/devkit_dist/bundles/context_reminder/bundle/hooks/refresh.toml`, `packages/devkit-dist/src/devkit_dist/features/host/services/reminder.py`, `packages/devkit-dist/tests/integration/features/host/test_reminder.py`, `packages/devkit-dist/tests/integration/features/distribution/test_builtin_selection.py`, `packages/devkit-agt/tests/integration/bundles/harness/test_bundle.py`
  - _Requirements: AC-01, AC-02_
  - **Verification**: Host integration tests, wheel, standalone suite and installed Codex delivery matrix.
- [ ] **Task 2**: Make lost assignments discoverable without signals under existing grants.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `.devkit/installation.json`
  - _Requirements: AC-03_
  - **Verification**: Guidance fixtures, both approach checks and manual recovery exercises.
