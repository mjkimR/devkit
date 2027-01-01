---
id: TASKS-agent-working-context
spec: SPEC-agent-working-context
plan: PLAN-agent-working-context
---

# Task Breakdown: `SPEC-agent-working-context` Recover each agent’s task notes after compaction

## Wave 1

- [x] [T-01] Serialize private assignment storage and test fault and race boundaries
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py`, `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
  - _Requirements: AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/project/test_context_store.py_

- [x] [T-02] Check binding and update evidence and test the assignment lifecycle
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/models/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/unit/features/project/test_working_context.py_

- [x] [T-03] Expose the lazy command, migration and CLI checks
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/src/devkit_dist/cli.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`, `packages/devkit-dist/README.md`, `guides/MIGRATION.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/cli/test_context.py_
  - _Exit-Check: just test-dist_

- [x] [T-04] Teach discovery, manual recovery and durable handoff with guidance checks
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/README.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/test_working_context.py_
  - _Exit-Check: uv run devkit sync --check_

- [x] [T-05] Exercise independent callers and interruption in real Git worktrees
  - **_Boundary**: `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base c3fef301e5efd58de4a1198691a2c5cd072885b8_
  - _Exit-Check: just test-affected --base c3fef301e5efd58de4a1198691a2c5cd072885b8 --tier e2e_
  - _Exit-Check: uv run devkit rules check_

## Wave handoffs

### Wave 1 / attempt 1 — held

Starting HEAD `7d222d9c7326046f4c15737a562426bdc2ace457`. Observed base `c3fef301e5efd58de4a1198691a2c5cd072885b8`.
Tasks T-01, T-02, T-03, T-04 and T-05.

1. Each of the five implementers returned its declared files. T-04 added `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md` within its context directory. The orchestrator updated `.devkit/installation.json` (sync output), corrected the migration example, kept the README linked to the available guide, reduced the reminder to fit the budget, repaired test typing and added a regression for a child confirming its own stop. HEAD and index matched before and after dispatch. Union inspection on the emulated host cannot attribute a sibling-path edit.
2. Manual confirmation is the only enabled route. The accepted contract and reference updates need to accompany the source because the guidance markers and advisory code checks read those documents. Automatic approval refused the document write and the narrower guidance contract request. The Host requested direct user approval. The new guide has no modeled transition. Its inventory still needs a static entry and the changed guidance and contract hashes need review.
3. Initial sync check passed. Focused tests passed (123, five unresolved contract warnings), as did the corrected lifecycle and linked tests (72), lint, types, standalone tests (1686), sync check and bundle tests after shortening the brief (824, five warnings). The full selected unit/integration run had 11472 passed, 4 skipped and 25 failures including the corrected brief budget, pending inventory and code reference. Full selected E2E had 507 passed, 13 skipped and one pending inventory failure. Working-tree rules identified migration and README citations, both corrected. No live host compaction or independent reviews ran.
4. T-03 needs the distribution reference, its runnable example and capability links. T-04 needs the guidance rules and reviewed `packages/devkit-development/tests/support/spec_support/context_spans.tsv`. T-05 needs the full combined check rerun. All five tasks await a verified green attempt. Living Spec reconciliation, independent review and final reporting remain unassigned until release. The Host owns the live comparison.
5. Hold all release. After authorization, resolve the problem record with the repair, verify the same continuation and current files, rerun all declared checks and append the next attempt. No expected failures are admitted.

### Wave 1 / attempt 2 — green

Starting HEAD `eb934b4268a0fb721f3d8fe441471a7af91fbc0a`. Observed base `c3fef301e5efd58de4a1198691a2c5cd072885b8`.
Tasks T-01, T-02, T-03, T-04 and T-05.

1. Replayed the held attempt with all five original writers stopped. All returned files and `.devkit/installation.json` (sync output) remain accounted for. HEAD and the real index stayed unchanged during verification. Union inspection cannot attribute edits between the original writers. For T-02, T-03 and T-05, adjusted the three existing lifecycle, CLI and E2E tests to use in-memory configuration, in-process Click and a real pipe in E2E respectively. Linked the CLI from `packages/devkit-dist/README.md`. The orchestrator supplied the approved T-03 and T-04 contracts, examples, navigation and inventory in `docs/behavior/capabilities/distribution/CAP-DIST-working-context.md`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/behavior/usecases/delivery/UC-route-development-intent.md`, `docs/reference/background/glossary.md`, `docs/reference/development/reference/distribution.md`, `docs/system/architecture/ARCH-05-1-containers.md`, `docs/system/architecture/ARCH-05-2-components.md`, `docs/system/architecture/ARCH-05-3-command-plugins.md`, `docs/system/domain/delivery/DOMAIN-delivery-relationships.md`, `docs/system/designs/distribution/DESIGN-working-context/design.md`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`.
2. The Host secured user approval for the files held in attempt 1. Four full-text hashes changed. The recovery guide is static because it adds no transition to the required guidance model. No new synonym required a YAML edit. The synthetic thread example exercises the explicit route. No native binding channel is enabled.
3. All declared exits passed. The five focused files passed 101 tests. The reference example returned the corrected next check without the receipt. Standalone distribution passed 1686 tests. Full affected unit and integration passed 11496 with 4 skips. Full affected E2E passed 509 with 13 skips. Each invocation used a fresh pytest directory. Lint, type checks, sync, sync check, rules and wave validation passed. The installed plugin inventory had no `context` entry.
4. No expected failures or unfinished implementation tasks. Resolution `envelopes/resolution-01.yaml` clears the contract and inventory hold. The Host owns the comparative live baseline. Neither live compaction mode was exercised here.
5. Release the combined change to independent whole-spec review, then reconciliation. No question remains.

### Wave 1 / attempt 3 — green

Starting HEAD `c2feda1cfc571f49cecf0f1a7d5c6aded4401138`. Observed base `c3fef301e5efd58de4a1198691a2c5cd072885b8`.
Tasks T-01, T-02, T-03, T-04 and T-05.

1. The orchestrator repaired T-01 in `packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py` and `packages/devkit-dist/tests/integration/features/project/test_context_store.py`. T-04 added the eight reload cases in `packages/devkit-development/tests/integration/bundles/test_working_context.py`. T-03 clarified confirmation and unsafe storage in `docs/reference/development/reference/distribution.md` and `docs/system/designs/distribution/DESIGN-working-context/design.md`. The complete approved inventory from attempt 2 remains in force, including `.devkit/installation.json` (sync output) from attempt 1. No new sync outputs or concurrent writers.
2. Review identified a Git layout that puts notes within staging reach. The regression reproduced it and the store now refuses the layout before access, including through a linked checkout. For AC-01 the development suite reuses the installed template and checks file contents across three phases in each state. The distribution suite remains standalone. No change to authority or identity requirements.
3. All exits passed on the repaired files. Focused tests 110 plus the runnable example, standalone 1687, full unit and integration 11505 passed with 4 skips, full E2E 509 passed with 13 skips. Fresh pytest directories throughout. Lint, types, sync check, rules and wave check passed. Both bare refresh and empty confirmation withheld private data with exit 2.
4. No expected failure or unresolved implementation item. The Host retains the comparative live check. Simulated callers do not establish native continuity.
5. Release to verification of the three review findings and independent reconciliation. No further wave or user question.
