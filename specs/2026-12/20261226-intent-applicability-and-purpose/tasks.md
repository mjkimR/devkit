---
id: TASKS-intent-applicability-and-purpose
spec: SPEC-intent-applicability-and-purpose
plan: PLAN-intent-applicability-and-purpose
---

# Implementation of `SPEC-intent-applicability-and-purpose`

## Wave 1

- [ ] [T-01] Select by mode and path with route evidence and exact refinement checks.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/choice_paths.py`, `packages/devkit-docs/src/devkit_docs/features/documents/models/choices.py`, `packages/devkit-docs/tests/unit/features/documents/test_choices.py`, `packages/devkit-docs/tests/unit/features/documents/test_choice_paths.py`, `packages/devkit-docs/tests/integration/features/documents/test_choice_selection.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_choices.py packages/devkit-docs/tests/unit/features/documents/test_choice_paths.py packages/devkit-docs/tests/integration/features/documents/test_choice_selection.py_

- [ ] [T-02] Trace valid purpose edges independently of the graph engine.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/purposes.py`, `packages/devkit-docs/tests/unit/features/documents/test_purposes.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_purposes.py_

- [ ] [T-03] Document sourced associations and optional discovery in the shipped guidance.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/intent-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/intent.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`
  - _Requirements: AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py_

## Wave 2

- [ ] [T-04] Expose explained pages through the use case and CLI and test complete examples.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py`, `packages/devkit-docs/tests/integration/features/documents/test_choices.py`, `packages/devkit-docs/tests/e2e/features/documents/test_choices.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents packages/devkit-docs/tests/e2e/features/documents_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main_
  - _Exit-Check: just test-affected --base main --tier e2e_
  - _Exit-Check: uv run devkit rules check --staged_
