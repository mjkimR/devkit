---
id: TASKS-intent-applicability-and-purpose
spec: SPEC-intent-applicability-and-purpose
plan: PLAN-intent-applicability-and-purpose
---

# Implementation of `SPEC-intent-applicability-and-purpose`

## Wave 1

- [x] [T-01] Select by mode and path with route evidence and exact refinement checks.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/choice_paths.py`, `packages/devkit-docs/src/devkit_docs/features/documents/models/choices.py`, `packages/devkit-docs/tests/unit/features/documents/test_choices.py`, `packages/devkit-docs/tests/unit/features/documents/test_choice_paths.py`, `packages/devkit-docs/tests/integration/features/documents/test_choice_selection.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_choices.py packages/devkit-docs/tests/unit/features/documents/test_choice_paths.py packages/devkit-docs/tests/integration/features/documents/test_choice_selection.py_

- [x] [T-02] Trace valid purpose edges independently of the graph engine.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/purposes.py`, `packages/devkit-docs/tests/unit/features/documents/test_purposes.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_purposes.py_

- [x] [T-03] Document sourced associations and optional discovery in the shipped guidance.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/intent-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/intent.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`
  - _Requirements: AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py_

- [x] [T-04] Expose explained pages through the use case and CLI and test complete examples.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py`, `packages/devkit-docs/tests/integration/features/documents/test_choices.py`, `packages/devkit-docs/tests/e2e/features/documents/test_choices.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents packages/devkit-docs/tests/e2e/features/documents_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main_
  - _Exit-Check: just test-affected --base main --tier e2e_
  - _Exit-Check: uv run devkit rules check --staged_

## Wave handoffs

### Wave 1 / attempt 1 — held

Starting HEAD `5414ef62e7310656f4870b4099a6987aa1d49def`. Observed base `c2827249ebb474e7a81271f782fd376f0b3573fd`. Tasks T-01, T-02 and T-03.

1. Each task wrote its declared files. Sync wrote `.devkit/installation.json` (sync output).
2. Guidance and CLI need one release. Merge the waves under the task planning rule and keep the four original file assignments.
3. All 83 exit tests, lint, types and 5,737 affected tests passed. No E2E file changed. Two `RULE-cli-contract` errors in the guidance named the absent flags.
4. T-04 supplies the CLI cited by T-03. No expected test failures.
5. Keep the work uncommitted for the combined attempt. Run T-04 against the finished service interfaces before rechecking every exit.

### Wave 1 / attempt 2 — green

Starting HEAD `5414ef62e7310656f4870b4099a6987aa1d49def`. Observed base `c2827249ebb474e7a81271f782fd376f0b3573fd`. Tasks T-01, T-02, T-03 and T-04.

1. T-01 through T-04 each edited its declared files. T-03 generated `.devkit/installation.json` (sync output). Emulated isolation checked the union, HEAD and index. Individual writer attribution rests on agent reports.
2. Merged the waves as the CLI contract requires the flags alongside the guidance. T-04 used the verified service interfaces after all other writers stopped. The combined graph preserves all checks.
3. All declared checks passed on staged tree `263e14375743b86b69700ad6d6067b06a1b65106`. 83 focused tests, 1,431 document tests, 5,767 affected and 124 E2E passed. Lint, types, sync and all 27 rules passed. Graph schema SHA-256 stayed `0e5e1263aff071b7a702cb29c9750fb1208319150d62cb3d344bafe2dcc03925`.
4. No remaining issues or carried failures.
5. Ready for independent review. No open questions.

### Wave 1 / attempt 3 — green

Starting HEAD `2ea73b95b38e4037735ff68fe14cb121794fe671`. Observed base `c2827249ebb474e7a81271f782fd376f0b3573fd`. Tasks T-01, T-02, T-03 and T-04.

1. T-01 changed the choice model, service and selection tests to preserve route status. T-02 shares the visible Purpose heading pattern and tests indentation. T-04 preserves owner occurrences until validation and tests duplicates. T-03 unchanged.
2. Expose reason status so a planned route to a live target remains distinguishable. Count only current adoption proofs for a current refinement.
3. At tree `b1c1eda9a26ab007ec5199389b45bb6eb12bfae0`, lint, types, sync, rules, 86 focused tests, 1,436 document tests, 5,772 affected tests and 124 E2E tests passed. The developer checked all three review cases in their original task scopes.
4. No remaining issues or carried failures.
5. Record re-verification against the committed fixes. No question.
