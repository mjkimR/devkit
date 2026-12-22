---
id: TASKS-review-triage-loop
spec: SPEC-review-triage-loop
plan: PLAN-review-triage-loop
---

# Tasks for SPEC-review-triage-loop

- [x] **Task 1**: Separate orchestration from review and cover the explicit fix loop with contract tests.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/review-triage/`, `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests`
- [x] **Task 2**: Verify invocation examples and the published write boundary.
  - **_Boundary**: `bundles/devkit-essential/README.md`, `guides/install/bundle-recommendations.md`, `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`, `docs/decisions/2026-12/20261212-essential-review-p3.md`, `docs/decisions/2026-12/20261222-review-triage-loop.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run devkit rules check`
