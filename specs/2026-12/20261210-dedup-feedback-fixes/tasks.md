---
id: TASKS-dedup-feedback-fixes
spec: SPEC-dedup-feedback-fixes
plan: PLAN-dedup-feedback-fixes
---

# Task Breakdown: `SPEC-dedup-feedback-fixes` Resolve the bundle-guidance-dedup feedback

## Phase 1: Implementation

- [x] **Task 1**: Report an override whose asset moved to another kind or path as `OVERRIDE_ORPHANED`, with tests and the Living Spec rows
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/`, `packages/devkit-dist/tests/integration/features/distribution/`, `docs/capabilities/distribution/CAP-DIST-workspace-ownership.md`, `docs/domain/distribution/DOMAIN-override-lifecycle.md`, `docs/development/reference/distribution.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_override_orphaned.py packages/devkit-dist/tests/integration/features/distribution/test_subagent_move.py`
- [ ] **Task 2**: Drop `related` from the summary and steering rules, with a test and the `CAP-GOV-spec-rules` sentence
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_summary.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/steering_documents.py`, `packages/devkit-docs/tests/integration/bundles/docs/test_rule_guide_ownership.py`, `docs/capabilities/governance/CAP-GOV-spec-rules.md`
  - _Requirements: AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_rule_guide_ownership.py`
- [ ] **Task 3**: Describe both kinds of guides in the root README, and resolve the source feedback (the unit directory holds the reconcile records)
  - **_Boundary**: `README.md`, `specs/2026-12/20261210-bundle-guidance-dedup/feedback/`, `specs/2026-12/20261210-dedup-feedback-fixes/`
  - _Requirements: AC-06, AC-07_
  - **Verification**: `uv run devkit rules check`
