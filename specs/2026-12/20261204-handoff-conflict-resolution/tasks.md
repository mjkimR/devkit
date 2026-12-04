---
id: TASKS-handoff-conflict-resolution
spec: SPEC-handoff-conflict-resolution
plan: PLAN-handoff-conflict-resolution
---

# Task Breakdown: `SPEC-handoff-conflict-resolution` Settle handoff reference-rewrite conflicts at integration without a manual base merge

## Phase 1: Implementation

- [x] **Task 1.1**: Classifier, use case and `settle-conflicts` command, with unit and integration tests
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/features/proposals/, packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py, packages/devkit-spec/tests/unit/features/proposals/test_conflict_classifier.py, packages/devkit-spec/tests/integration/features/proposals/test_settle_conflicts.py
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-08_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/unit/features/proposals/test_conflict_classifier.py packages/devkit-spec/tests/integration/features/proposals/test_settle_conflicts.py`

- [x] **Task 1.2**: Recovery guidance, capability contract and package README
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/references/recovery.md.jinja, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/post-handoff.md, packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py, docs/capabilities/delivery/CAP-DLV-proposal-handoff.md, packages/devkit-spec/README.md, .devkit/installation.json (sync output)
  - _Requirements: AC-07_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py` and `uv run devkit sync --check`
