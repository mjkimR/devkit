---
id: TASKS-polish-skill-verification
spec: SPEC-polish-skill-verification
plan: PLAN-polish-skill-verification
---

# Task Breakdown

- [ ] **Task 1**: Implement the review, comparison and probe guidance with contract tests and capability wording.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/polish-skill/`, `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`, `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`
- [ ] **Task 2**: Supply the read-only inspection helper, usage guidance and fixture tests.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/polish-skill/`, `bundles/devkit-essential/tests/integration/bundles/essential/test_polish_check.py`
  - _Requirements: AC-04_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_polish_check.py`
