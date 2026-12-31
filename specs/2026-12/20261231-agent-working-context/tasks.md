---
id: TASKS-agent-working-context
spec: SPEC-agent-working-context
plan: PLAN-agent-working-context
---

# Task Breakdown: `SPEC-agent-working-context` Recover each agent’s task notes after compaction

## Wave 1

- [ ] [T-01] Serialize private assignment storage and test fault and race boundaries
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py`, `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
  - _Requirements: AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/project/test_context_store.py_

- [ ] [T-02] Check binding and update evidence and test the assignment lifecycle
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/models/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/unit/features/project/test_working_context.py_

- [ ] [T-03] Expose the lazy command, migration and CLI checks
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/src/devkit_dist/cli.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`, `packages/devkit-dist/README.md`, `guides/MIGRATION.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/cli/test_context.py_
  - _Exit-Check: just test-dist_

- [ ] [T-04] Teach discovery, manual recovery and durable handoff with guidance checks
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/README.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/test_working_context.py_
  - _Exit-Check: uv run devkit sync --check_

- [ ] [T-05] Exercise independent callers and interruption in real Git worktrees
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
