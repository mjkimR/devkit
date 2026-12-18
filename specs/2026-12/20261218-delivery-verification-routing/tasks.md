---
id: TASKS-delivery-verification-routing
spec: SPEC-delivery-verification-routing
plan: PLAN-delivery-verification-routing
---

# Task Breakdown: `SPEC-delivery-verification-routing` Verify delegated work and route delivery requests consistently

## Wave 1

- [x] [T-01] Compare support snapshots including the real index
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_support_index.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_support_index.py_
  - _Exit-Check: just lint-check_

- [x] [T-02] Clarify committed worker validation
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/worker.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_scope_extension_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_worker_validation_guidance.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_worker_validation_guidance.py_
  - _Exit-Check: just check_

- [x] [T-03] Report and review residual handoff targets
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/residual.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/post-handoff.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`, `packages/devkit-spec/tests/integration/features/proposals/test_handoff_residual.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py_
  - _Exit-Check: just test-affected --base a1d1de043_

- [x] [T-04] Pin idle ranking inputs
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_unit_dependency_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_next_snapshot.py`, `packages/devkit-spec/tests/e2e/package/test_package.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_unit_dependency_guidance.py_
  - _Exit-Check: uv run devkit rules check_

- [x] [T-05] Route explicit playbook requests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/playbooks.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`, `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/playbook_skill.py`, `packages/devkit-dist/tests/integration/features/distribution/test_playbook_get.py`, `packages/devkit-dist/tests/integration/features/distribution/test_playbooks.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py_
  - _Exit-Check: uv run devkit sync --check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `fcad3964b6ae1f9c2b17efba814b4f38ca5aa991`, observed base `a1d1de0430418df58cc7e4957d477d272b9b5b09`.
Tasks T-01, T-02, T-03, T-04, T-05.

1. Changed files
   - T-01: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_support_index.py`
   - T-02: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/worker.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_scope_extension_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_worker_validation_guidance.py`
   - T-03: `packages/devkit-spec/src/devkit_spec/features/proposals/services/residual.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/post-handoff.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`, `packages/devkit-spec/tests/integration/features/proposals/test_handoff_residual.py`
   - T-04: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_unit_dependency_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_next_snapshot.py`, `packages/devkit-spec/tests/e2e/package/test_package.py`
   - T-05: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/playbooks.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`, `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/playbook_skill.py`, `packages/devkit-dist/tests/integration/features/distribution/test_playbook_get.py`, `packages/devkit-dist/tests/integration/features/distribution/test_playbooks.py`
   - Orchestrator `.devkit/installation.json` (sync output).
2. T-04 also updates the authorized E2E packaging expectation because it required a live list.
   The Host authorized a sequencing note in `DESIGN-proposal-handoff` at reconciliation.
   Concurrent emulated leaves returned matching files. HEAD and the index stayed unchanged.
   Union inspection cannot independently attribute edits within another leaf's paths.
3. Targeted tests passed (48), affected tests passed (3912, one skipped), E2E passed (96).
   Lint, types, working-tree rules, asset hygiene and sync passed.
   T-01 showed identical trees before the new index check. T-03 reproduced seven missing-review failures before the fix.
4. No remaining issues or deferred items.
5. Final wave ready for independent review. No open questions.

### Wave 1 / attempt 2 — green

Starting HEAD `77996fc1acae1e703c0a99bc3424cce64b812517`, observed base `a1d1de0430418df58cc7e4957d477d272b9b5b09`.
Tasks T-01, T-02, T-03, T-04, T-05.

1. T-03 changed `packages/devkit-spec/src/devkit_spec/features/proposals/services/residual.py` and
   `packages/devkit-spec/tests/integration/features/proposals/test_handoff_residual.py`.
2. Repaired the review finding in the original boundary. No new interfaces or changes to rewrite policy.
3. One new regression failed on the previous scanner and passed with all four target lines after the repair.
   Repeated the targeted exits, lint, types, affected tests including E2E, rules, asset hygiene and sync successfully.
4. No outstanding work or deferred items.
5. Return to review for verification of the correction.

### Wave 1 / attempt 3 — green

Starting HEAD `14696fbbb58f8c552cc805fc86aa8f00ab4e909b`, observed base `a1d1de0430418df58cc7e4957d477d272b9b5b09`.
Tasks T-01, T-02, T-03, T-04, T-05.

1. T-03 changed `packages/devkit-spec/src/devkit_spec/features/proposals/services/residual.py` and
   `packages/devkit-spec/tests/integration/features/proposals/test_handoff_residual.py`.
   The orchestrator also corrected `CAP-DLV-delivery-roles` in the authorized reconciliation targets.
2. Returned to build verification for the escaped bracket finding. The complete and incomplete label checks
   now use the same escape grammar.
3. Reproduced the missing line 13, then passed the expanded test and all declared exits. The affected selection
   included E2E and documentation changes via `--tier all`.
4. No unresolved implementation gaps or deferred work.
5. Fresh review of the repaired range.

### Wave 1 / attempt 4 — green

Starting HEAD `e16764adae1be1996b6c9a3f50e7b43411594607`, observed base `a1d1de0430418df58cc7e4957d477d272b9b5b09`.
Tasks T-01, T-02, T-03, T-04, T-05.

1. T-03 changed `packages/devkit-spec/src/devkit_spec/features/proposals/services/residual.py` and
   `packages/devkit-spec/tests/integration/features/proposals/test_handoff_residual.py`.
2. Read definition destinations independently of titles and joined lines within each fenced paragraph
   to retain the correct line for continued examples. The automatic rewrite policy is unchanged.
3. Reproduced five missing lines, then passed the expanded regression, 120 definition combinations and
   eight fenced variations. All declared exits passed, including the affected selection with E2E via `--tier all`.
4. No unresolved implementation gaps or deferred work.
5. Verify review corrections and finish reconciliation.
