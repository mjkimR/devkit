---
id: TASKS-maintenance-findings
spec: SPEC-maintenance-findings
plan: PLAN-maintenance-findings
---

# Task Breakdown: `SPEC-maintenance-findings` Apply the eleven maintenance sweep decisions

## Wave 1

- [x] [T-01] Apply workspace file selection to individual shared sources and verify linked markers.
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/features/shared/repositories/source.py`, `packages/devkit-agt/tests/integration/features/shared/test_map.py`, `packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/rules/shared_marker/tests/test_rule.py`, `packages/devkit-agt/src/devkit_agt/features/rules/__init__.py`, `packages/devkit-agt/src/devkit_agt/features/rules/repositories/workspace/cache.py`, `packages/devkit-agt/src/devkit_agt/features/rules/services/targets.py`, `packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/markdown_link/rule.py`, `packages/devkit-agt/tests/unit/features/rules/engine/test_targets.py` (scope extension: Host moves the AC-01 spelling helper to workspace discovery and updates its callers and test to preserve layer boundaries)
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-agt/tests/integration/features/shared/test_map.py packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/rules/shared_marker/tests_
- [x] [T-02] Reuse analysis within one choices batch and require both unresolved references.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/choices.py`, `packages/devkit-docs/tests/integration/features/documents/test_choices.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/features/documents/test_choices.py_
- [x] [T-03] Verify the index, creation and remaining reference diagnostics.
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_index.py`, `packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests/test_rule.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/features/documents/test_index.py packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests_
- [x] [T-04] Use one revision parser and the core ancestry check.
  - **_Boundary**: `packages/devkit-development/src/devkit_adaptive/features/context/repositories/git.py`, `packages/devkit-development/src/devkit_adaptive/features/context/services/staleness.py`, `packages/devkit-development/src/devkit_adaptive/utils/git.py`, `packages/devkit-development/tests/integration/features/context/test_check.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-development/tests/integration/features/context/test_check.py packages/devkit-development/tests/integration/features/plan packages/devkit-development/tests/integration/features/boundary libs/devkit-core/tests/integration/core/test_git.py_
- [x] [T-05] Correct gate and file length guidance.
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/instructions/harness-consumption.md`, `packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/file_length/guide.md`, `packages/devkit-agt/tests/integration/bundles/harness/test_bundle.py` (scope extension: Host aligns the AC-05 delivery assertion with the common Git directory)
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-agt/src/devkit_agt/bundles/harness/bundle/instructions/harness-consumption.md packages/devkit-agt/src/devkit_agt/features/rules/services/builtins/file_length/guide.md_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main_
  - _Exit-Check: uv run --frozen devkit rules check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `ef7f41175bf69edbfcf366746738c9b61813d4f1`, observed base `a377a71dd6b6d6854bea0f65d23d822f1f59dab0`.
Tasks T-01, T-02, T-03, T-04 and T-05.

1. The five leaves returned the 15 files listed in the original boundaries. The collective diff matched
   those paths before Host changes. Emulated isolation cannot attribute edits within that union.
   The Host refreshed `.devkit/installation.json` (sync output) and adjusted the T-05 consumer test.
2. The first affected run failed on the old literal path in the delivered harness guidance. The additional
   assertion now requires both the common-directory command and the configuration path for AC-05.
   No omitted or deferred deliverables.
3. All task exits passed after the correction. The four focused suites passed 38, 317, 167 and 159 tests.
   The harness bundle passed all 8. Both rule suites, lint, types, sync and 28 rules passed.
   Affected tests passed all 8,322 cases over 456 paths. No separate E2E run was required.
   All 50 paired Git outcomes matched. All 25 lookup comparisons matched including output, exits and file effects.
   With six owners and a fixed corpus on the base revision, scans fell from 720 to 120 and path visits from
   4,578 to 763. Each run used one Git child process. After warmup, five alternating local measurements
   per version on Darwin arm64 with Python 3.12.8 gave median warm times of 1,045 to 597 ms and cold times
   of 2,093 to 1,641 ms. Import and snapshot differences stayed within observed noise.
4. No unresolved issues or expected failures.
5. No further wave or user decision. Reconcile visibility and lookup guarantees after review.
