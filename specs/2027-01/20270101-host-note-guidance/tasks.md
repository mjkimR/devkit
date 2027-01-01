---
id: TASKS-host-note-guidance
spec: SPEC-host-note-guidance
plan: PLAN-host-note-guidance
---

# Task Breakdown: `SPEC-host-note-guidance` Guide Hosts through note corrections and recovery

## Implementation

- [ ] **Task 1**: Describe changes, diagnose invalid fields and route ambiguous or absent lookups. Pin partial restore behavior.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/src/devkit_dist/features/project/models/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`, `docs/behavior/capabilities/distribution/CAP-DIST-working-context.md`, `docs/reference/development/reference/distribution.md`, `docs/reference/development/reference/working-context.md`, `docs/system/designs/distribution/DESIGN-working-context/design.md`
  - _Requirements: AC-01, AC-02, AC-04_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/integration/cli/test_context.py`
- [ ] **Task 2**: Route Host recovery and per-note corrections, test installed guidance and trim the two historical EOFs.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `.devkit/installation.json` (sync output), `specs/2026-12/20261231-agent-working-context/spec.md`, `specs/2026-12/20261231-context-corrections/spec.md`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/behavior/usecases/delivery/UC-route-development-intent.md`
  - _Requirements: AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_working_context.py`
- [ ] **Task 3**: Exercise removal before and after receipt changes and document per-checkout verification.
  - **_Boundary**: `packages/devkit-dist/tests/integration/features/host/test_reminder.py`, `docs/reference/development/reference/host.md`, `guides/MIGRATION.md`
  - _Requirements: AC-05_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/integration/features/host/test_reminder.py`
