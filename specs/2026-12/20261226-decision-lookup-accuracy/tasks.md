---
id: TASKS-decision-lookup-accuracy
spec: SPEC-decision-lookup-accuracy
plan: PLAN-decision-lookup-accuracy
---

# [TASKS-decision-lookup-accuracy] Correct decision lookup

- [x] **Task 1** Reproduce invalid inheritance, missing owners and unchecked citations with regression tests.
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`, `tools/devkit-dev/tests/integration/test_bundle_citations.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: Run both integration files with pytest and confirm failures against the feedback.
- [x] **Task 2** Validate typed adoptions while preserving independent links and declarations.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/models/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/choices.py`, `packages/devkit-docs/tests/integration/features/documents/test_choices.py`
  - _Requirements: AC-01, AC-04_
  - **Verification**: Run the choice suite including strict CLI and show comparisons.
- [x] **Task 3** Connect both source guides to their owners and check project Intent references.
  - **_Boundary**: `docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md`, `docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md`, `.devkit/config.toml`, `tools/devkit-dev/tests/integration/test_bundle_citations.py`, `packages/devkit-agt/tests/e2e/package/test_affected_tests.py`
  - _Requirements: AC-02, AC-03_
  - **Verification**: Verify the paths via `docs list --file` and check both valid and invalid citations.
