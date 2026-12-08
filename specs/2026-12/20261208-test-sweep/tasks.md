---
id: TASKS-test-sweep
spec: SPEC-test-sweep
plan: PLAN-test-sweep
---

# Task Breakdown: `SPEC-test-sweep` Test suite cleanup from the code-sweep tests audit

## Wave 1

- [x] [T-01] X1 shared git isolation (`coresupport.git`), core and dist conftests on it, F8.7 ceiling, pytest `pythonpath` entries
  - **_Boundary**: `packages/devkit-core/tests/support/coresupport/`, `packages/devkit-core/tests/conftest.py`, `packages/devkit-core/tests/integration/core/test_git.py`, `packages/devkit-core/tests/integration/core/test_git_helpers.py`, `packages/devkit-dist/tests/integration/adapters/conftest.py`, `packages/devkit-dist/tests/integration/features/project/conftest.py`, `pyproject.toml`, `packages/devkit-core/pyproject.toml`, `packages/devkit-dist/pyproject.toml`, `packages/devkit/pyproject.toml`, `packages/devkit-spec/pyproject.toml`, `packages/devkit-docs/pyproject.toml`, `packages/devkit-adaptive/pyproject.toml`, `packages/devkit-catalog/pyproject.toml`, `packages/devkit-viewer/pyproject.toml`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-core/tests packages/devkit-dist/tests/integration/adapters packages/devkit-dist/tests/integration/features/project_
- [x] [T-02] X8 `distsupport.bundle_text` reader factory; the docs and spec copies bind to it
  - **_Boundary**: `packages/devkit-dist/tests/support/distsupport/bundle_text.py`, `packages/devkit-docs/tests/support/docs_support/bundle_text.py`, `packages/devkit-spec/tests/support/spec_support/bundle_text.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-docs/tests/integration/bundles packages/devkit-spec/tests/integration/bundles_
- [x] [T-03] X4 session `synced_template` and `committed_synced_template` (F4.2, F5.13, F4b.1) after F4.1's copy-before-write
  - **_Boundary**: `packages/devkit-spec/tests/support/spec_support/delivery.py`, `packages/devkit-spec/tests/conftest.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py packages/devkit-spec/tests/integration/features/delivery_
- [x] [T-04] X5 content-addressed wheel cache with F2.1 session release template, F2.2 call-time builder and F2.3 release helpers
  - **_Boundary**: `packages/devkit-dist/tests/support/distsupport/wheels.py`, `scripts/releases/prepare.py`, `packages/devkit/tests/support/testsupport/releases.py`, `packages/devkit/tests/integration/package/test_selective_releases.py`, `packages/devkit/tests/integration/package/test_release_cycles.py`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit/tests/integration/package/test_selective_releases.py packages/devkit/tests/integration/package/test_release_cycles.py_
- [x] [T-05] X2 `testsupport.integration` shared conftest body with F3.1's clock-free fake budget
  - **_Boundary**: `packages/devkit/tests/support/testsupport/integration.py`, `packages/devkit/tests/e2e/features/integration/conftest.py`, `packages/devkit/tests/integration/features/integration/conftest.py`, `packages/devkit/tests/integration/features/integration/test_pull_request.py`, `packages/devkit/tests/integration/features/integration/test_cli.py`
  - _Requirements: AC-03, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit/tests/integration/features/integration packages/devkit/tests/e2e/features/integration_
- [x] [T-06] F1.2, F1.5 and F1.6 (:160, :321) through one poll helper in the isolated execution lifecycle tests
  - **_Boundary**: `packages/devkit/tests/e2e/features/isolated_execution/test_lifecycle.py`
  - _Requirements: AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit/tests/e2e/features/isolated_execution/test_lifecycle.py_
- [x] [T-07] F1.1 root `Workspace` memo, F1.4 non-autouse worktree template, F1.8 exit 2
  - **_Boundary**: `packages/devkit/tests/e2e/package/test_affected_tests.py`, `packages/devkit/tests/e2e/features/worktree/test_lifecycle.py`, `packages/devkit/tests/e2e/features/gate/test_hooks.py`
  - _Requirements: AC-02, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit/tests/e2e/package/test_affected_tests.py packages/devkit/tests/e2e/features/worktree/test_lifecycle.py packages/devkit/tests/e2e/features/gate/test_hooks.py_
- [x] [T-08] F2.4 frozen `uv run`, F3.2 `STOP_GRACE`, X7 date in the agt workflow handoff test
  - **_Boundary**: `packages/devkit/tests/integration/package/test_version_script.py`, `packages/devkit/tests/integration/features/gate/test_registry_and_runner.py`, `packages/devkit/tests/integration/features/workflow/test_handoff.py`
  - _Requirements: AC-03, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit/tests/integration/package/test_version_script.py packages/devkit/tests/integration/features/gate/test_registry_and_runner.py packages/devkit/tests/integration/features/workflow/test_handoff.py_
- [x] [T-09] F6.1 patch the commands module, F6.2 one real put plus direct envelopes
  - **_Boundary**: `packages/devkit-dist/tests/integration/features/distribution/test_cli_contract.py`, `packages/devkit-dist/tests/integration/features/shared/test_shared.py`
  - _Requirements: AC-01, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-dist/tests/integration/features/distribution/test_cli_contract.py packages/devkit-dist/tests/integration/features/shared/test_shared.py_
- [x] [T-10] F5.7 and F5.8 removals in the spec formal lifecycle scenarios
  - **_Boundary**: `packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py_
- [x] [T-11] F5.1, F5.2 and F5.3 removals in the SDD baseline scenarios
  - **_Boundary**: `packages/devkit-spec/tests/e2e/bundles/spec/test_sdd_baseline_scenarios.py`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/e2e/bundles/spec/test_sdd_baseline_scenarios.py_
- [x] [T-12] F4.4 in-process read-access cases, F4a.1 and F4a.2 collection assertions
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/scope/test_read_access.py`, `packages/devkit-spec/tests/integration/features/scope/test_collection.py`, `packages/devkit-spec/tests/support/spec_support/scope_read_access.py`
  - _Requirements: AC-01, AC-02, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/features/scope_
- [x] [T-13] F4.5 with F4.6 wave pilot, F4b.9, F4b.10 and F4b.11 worker helper
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/worker/test_wave_pilot.py`, `packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py`, `packages/devkit-spec/tests/integration/features/worker/test_scope_extensions.py`, `packages/devkit-spec/tests/integration/features/worker/test_worker_inspect.py`, `packages/devkit-spec/tests/support/spec_support/worker.py`
  - _Requirements: AC-02, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/features/worker_
- [x] [T-14] F4a.4 and F4a.5 tier moves, F5.16 boundary extension assertions
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/entrypoints/test_derive.py`, `packages/devkit-spec/tests/integration/features/entrypoints/test_apply.py`, `packages/devkit-spec/tests/integration/features/entrypoints/test_cli.py`, `packages/devkit-spec/tests/unit/features/entrypoints/`, `packages/devkit-docs/tests/unit/utils/test_paths.py`
  - _Requirements: AC-02, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/features/entrypoints packages/devkit-spec/tests/unit/features/entrypoints packages/devkit-docs/tests/unit/utils/test_paths.py_
- [x] [T-15] F4b.6, F4b.7, F4b.8, F4b.12, F4b.13 and F4b.15's proposals tests
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/proposals/test_decomposition_fixture.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_accept.py`, `packages/devkit-spec/tests/integration/features/proposals/test_settle_conflicts.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_cli.py`, `packages/devkit-spec/tests/integration/features/proposals/test_binding_guidance.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_report.py`, `packages/devkit-spec/tests/unit/features/proposals/test_binding_guidance.py`, `packages/devkit-spec/tests/unit/features/proposals/test_proposal_report.py`, `packages/devkit-spec/tests/unit/features/delivery/test_proposal_report.py` (scope extension: the moved advisory test mirrors its source in the delivery feature cli per ARCH-05-2-components)
  - _Requirements: AC-02, AC-03, AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/features/proposals packages/devkit-spec/tests/unit/features/proposals_
- [x] [T-16] F5.14 plan-accept table row, F5.15 in-process spec-new tests out of e2e
  - **_Boundary**: `packages/devkit-spec/tests/e2e/features/delivery/test_plan_accept_cli.py`, `packages/devkit-spec/tests/e2e/features/proposals/test_spec_new.py`, `packages/devkit-spec/tests/integration/features/proposals/test_spec_new.py`, `packages/devkit-spec/tests/unit/features/proposals/test_spec_new.py`
  - _Requirements: AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/e2e/features/delivery/test_plan_accept_cli.py packages/devkit-spec/tests/e2e/features/proposals/test_spec_new.py packages/devkit-spec/tests/integration/features/proposals/test_spec_new.py_
- [x] [T-17] F4.8, F4b.5, F4b.14 and F4b.15's approval error modes
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/policy/test_cli_policy.py`, `packages/devkit-spec/tests/integration/features/delivery/test_handoff.py`, `packages/devkit-spec/tests/integration/features/delivery/test_spec_initialization.py`, `packages/devkit-spec/tests/integration/features/delivery/test_session_units.py`, `packages/devkit-spec/tests/integration/features/delivery/test_approval_error_modes.py`, `packages/devkit-spec/tests/unit/features/delivery/test_approval_error_modes.py`, `packages/devkit-spec/tests/unit/base/test_approval_error_modes.py` (scope extension: the moved error-mode tests exercise only devkit_spec base errors, whose unit tests mirror base per ARCH-05-2-components)
  - _Requirements: AC-02, AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/features/policy packages/devkit-spec/tests/integration/features/delivery/test_handoff.py packages/devkit-spec/tests/integration/features/delivery/test_spec_initialization.py packages/devkit-spec/tests/unit/features/delivery_
- [x] [T-18] F7.1, F7.2, F7.3 and the X7 kind table date
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_formal_kinds.py`, `packages/devkit-docs/tests/unit/features/documents/test_memo.py`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/integration/features/documents/test_status_overlay.py`, `packages/devkit-docs/tests/integration/features/governance/test_kind_table.py`, `packages/devkit-docs/tests/support/docs_support/sources.py`, `packages/devkit-docs/tests/support/docs_support/active_work.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-docs/tests/integration/features/documents packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/integration/features/governance packages/devkit-docs/tests/unit/features/documents_
- [x] [T-19] F8.1 exact findings in the devkit-dev rule tests
  - **_Boundary**: `tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/tests/test_rule.py`, `tools/devkit-dev/src/devkit_dev/bundle/rules/usecase-boundaries/tests/test_rule.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/tests tools/devkit-dev/src/devkit_dev/bundle/rules/usecase-boundaries/tests_
- [x] [T-20] F9.2, F9.3 and F9.8 viewer tests
  - **_Boundary**: `packages/devkit-viewer/tests/integration/features/browse/test_server.py`, `packages/devkit-viewer/tests/integration/features/browse/test_worktree.py`, `packages/devkit-viewer/tests/integration/features/browse/test_namespace_roadmap.py`, `packages/devkit-viewer/tests/integration/features/browse/test_cli.py`
  - _Requirements: AC-02, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-viewer/tests/integration/features/browse_
- [x] [T-21] F9.5 promise flushing and F9.6 frozen formal reading fixtures
  - **_Boundary**: `packages/devkit-viewer/frontend/src/SddViewer.test.ts`, `packages/devkit-viewer/frontend/src/features/knowledge/FormalReading.test.ts`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: just viewer test_

## Wave 2

- [x] [T-22] F5.9 before F5.12, F5.10 one outcome, F5.11 and F5.12 module templates in the delivery integration e2e
  - **_Boundary**: `packages/devkit-spec/tests/e2e/features/delivery/test_integration.py`
  - _Requirements: AC-02, AC-04_
  - _Depends-On: T-03_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/e2e/features/delivery/test_integration.py_
- [x] [T-23] X11a: F4b.2 fold, F4b.3 `make_repo`, F4b.4 onto the merged test with F4b.15's handoff error modes
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/delivery/test_handoff_commit.py`, `packages/devkit-spec/tests/integration/features/delivery/test_handoff_error_modes.py`, `packages/devkit-spec/tests/unit/features/delivery/test_handoff_error_modes.py`, `packages/devkit-spec/tests/unit/base/test_handoff_error_modes.py` (scope extension: the moved error-mode tests exercise only devkit_spec base errors, whose unit tests mirror base per ARCH-05-2-components)
  - _Requirements: AC-04, AC-06, AC-07_
  - _Depends-On: T-03_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/features/delivery/test_handoff_commit.py packages/devkit-spec/tests/integration/features/delivery/test_handoff_error_modes.py packages/devkit-spec/tests/unit/features/delivery/test_handoff_error_modes.py_
- [x] [T-24] X3 `docs_support.formal_lifecycle` harness for the spec, adaptive and SDD baseline scenarios (F5.4, F5.5a, F5.6, F9.1)
  - **_Boundary**: `packages/devkit-docs/tests/support/docs_support/formal_lifecycle.py`, `packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py`, `packages/devkit-spec/tests/e2e/bundles/spec/test_sdd_baseline_scenarios.py`, `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: T-01, T-10, T-11_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py packages/devkit-spec/tests/e2e/bundles/spec/test_sdd_baseline_scenarios.py packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py_
- [x] [T-25] F4.7 drops only the status echo, reading through the shared bundle text reader
  - **_Boundary**: `packages/devkit-spec/tests/integration/bundles/spec/test_handoff_language.py`
  - _Requirements: AC-02_
  - _Depends-On: T-02_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/bundles/spec/test_handoff_language.py_
- [x] [T-26] F7.4 docs guidance through `text()`/`assert_rule`; docs installed consumer on the wheel cache
  - **_Boundary**: `packages/devkit-docs/tests/integration/bundles/docs/test_style_source_guidance.py`, `packages/devkit-docs/tests/integration/bundles/docs/test_supersession_guidance.py`, `packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py`
  - _Requirements: AC-02, AC-04_
  - _Depends-On: T-02, T-04_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-docs/tests/integration/bundles/docs packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py_
- [x] [T-27] F9.4 catalog rule assertions; catalog installed consumers on the wheel cache
  - **_Boundary**: `packages/devkit-catalog/tests/integration/bundles/test_verification_ownership.py`, `packages/devkit-catalog/tests/integration/bundles/test_maintenance_history.py`, `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`, `packages/devkit-catalog/tests/e2e/bundles/design_explore/test_installed_consumer.py`, `packages/devkit-catalog/tests/e2e/bundles/app_uiux_improve/test_installed_consumer.py`, `packages/devkit-catalog/tests/e2e/bundles/deep_research/test_installed_consumer.py`
  - _Requirements: AC-02, AC-04_
  - _Depends-On: T-02, T-04_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-catalog/tests/integration/bundles packages/devkit-catalog/tests/e2e/bundles_
- [x] [T-28] F9.4 adaptive term checks, F9.7 required instruction subset; adaptive installed consumer on the wheel cache
  - **_Boundary**: `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py`, `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`
  - _Requirements: AC-02, AC-04_
  - _Depends-On: T-02, T-04_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py_
- [x] [T-29] F8.2 exact findings, F8.5 git env and X7 date in the docs rule tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/decision_supersession/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/code_entrypoints/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/steering_documents/tests/test_rule.py`
  - _Requirements: AC-02, AC-03, AC-05_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules_
- [x] [T-30] F8.2 exact findings and F8.5 git env in the spec rule tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/task_coverage/tests/test_rule.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/reconcile_contract/tests/test_rule.py`
  - _Requirements: AC-02, AC-05_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/task_coverage/tests packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/reconcile_contract/tests_
- [x] [T-32] F1.3 time only the lock wait in the base-advance lock test
  - **_Boundary**: `packages/devkit/tests/e2e/features/integration/test_base_advance.py`
  - _Requirements: AC-02, AC-03_
  - _Depends-On: T-05_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit/tests/e2e/features/integration/test_base_advance.py_

## Wave 3

- [x] [T-31] X1 rollout: package root conftests activate `coresupport.git` isolation for their local git helpers
  - **_Boundary**: `packages/devkit/tests/conftest.py`, `packages/devkit-spec/tests/conftest.py`, `packages/devkit-docs/tests/conftest.py`, `packages/devkit-viewer/tests/conftest.py`, `packages/devkit-adaptive/tests/conftest.py`, `packages/devkit-catalog/tests/conftest.py`, `tools/devkit-dev/tests/conftest.py`
  - _Requirements: AC-05, AC-08_
  - _Depends-On: T-04, T-05, T-06, T-07, T-08, T-09, T-12, T-13, T-14, T-15, T-16, T-17, T-18, T-19, T-20, T-21, T-22, T-23, T-24, T-25, T-26, T-27, T-28, T-29, T-30, T-32_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run --frozen devkit sync --check_
  - _Exit-Check: uv run --frozen devkit generated check_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: uv run --frozen devkit rules check --ci --base 144d24b6a_
  - _Exit-Check: just viewer test_
  - _Exit-Check: just test all --durations=15_
  - _Exit-Check: just test-dist_
  - _Exit-Check: just rules-test_
  - _Exit-Check: just test-e2e_

## Wave handoffs
### Wave 1 / attempt 1 — held

Starting HEAD `ccfa66ac7`; observed base `144d24b6a`; tasks T-01 to T-21.

1. Changes by file and task: T-01 to T-04 and T-06 to T-21 committed in `a839ba408`; T-05
   (`packages/devkit/tests/support/testsupport/integration.py`, both `features/integration/conftest.py`,
   `test_pull_request.py`; `test_cli.py` unchanged) committed with this entry. Leaf returns are in
   `scratch/briefs/returns.md`. Orchestrator additions: root `[tool.pyright] extraPaths` gains
   `./packages/devkit-core/tests/support` so pyright resolves `coresupport`, and the `devkit sync` output
   `.devkit/installation.json`.
2. Plan deviations: T-13's F4b.9 assertion pins each corruption case's contracted failure (Hold line, invalid-entry
   error, failed `git show`) per the replay procedure's "any failed Git command ... hold" contract; no product change.
3. Checks: each leaf's exit check passed (T-13 after repair). The wave check tier (lint, type, affected tests) was
   not run: the harness ended the turn before it could run.
4. Remaining issues: F1.1 select-equivalence recheck on a quiet tree pending; no expected failures.
5. Next-wave inputs: hold. Resume by running the wave 1 tier and recording a new attempt.

### Wave 1 / attempt 2 — green

Starting HEAD `5190d7613`; observed base `144d24b6a`; tasks T-01 to T-21.

1. Changes by file and task: unchanged from attempt 1 (`a839ba408`, `98ceeac3c`); this entry adds no source change.
   The `devkit sync` output `.devkit/installation.json` (sync output) and the root `[tool.pyright] extraPaths`
   entry stay as recorded there. Unit records: `spec.md` and `plan.md` record the Host decisions below; T-32 (F1.3)
   joins wave 2 and T-31 depends on it.
2. Plan deviations: the root pyright `extraPaths` entry is inside T-01's declared `pyproject.toml` scope by Host
   authority (declared-scope note in `plan.md`). T-13's F4b.9 assertions pin each corruption case's current failure
   by Host decision; the replay script's traceback instead of `Hold:` is recorded as feedback
   (`feedback/wave-replay-traceback-on-corrupt-history.md`). F1.3 joins decision 2 by Host ruling.
3. Checks on the combined tree at `5190d7613`: `just lint-check` exit 0; `just check` exit 0 (0 errors);
   `just test-affected --base ccfa66ac7 --tier unit-integration` exit 0 (mode=full, 7894 passed, 4 skipped);
   the 8 e2e files the wave changed (`uv run --frozen pytest -n auto`) 299 passed; T-19's exit 73 passed;
   `just viewer test` 229 passed; the declared exits of T-01 to T-18 and T-20 lie inside the full affected run.
   `scratch/T-07/compare.py` on the quiet tree: identical selections fresh and memoized (fresh 23.8 s, memo 2x 3.6 s).
4. Remaining issues: none; no expected failures carried.
5. Next-wave inputs: release wave 2 (T-22 to T-30, T-32).

### Wave 2 / attempt 1 — green

Starting HEAD `5e76b3c38`; observed base `144d24b6a`; tasks T-22 to T-30 and T-32.

1. Changes by file and task: T-22 `packages/devkit-spec/tests/e2e/features/delivery/test_integration.py`; T-23
   `test_handoff_commit.py`, deleted integration `test_handoff_error_modes.py`, added unit
   `tests/unit/features/delivery/test_handoff_error_modes.py`; T-24 added `docs_support/formal_lifecycle.py`, the spec
   formal lifecycle and SDD baseline scenarios and the adaptive formal lifecycle scenarios; T-25
   `test_handoff_language.py`; T-26 the two docs guidance tests and the docs installed consumer; T-27 the three catalog
   integration bundle tests and the three catalog installed consumers; T-28 `test_adaptive_dev_documents.py` and the
   adaptive installed consumer; T-29 the seven docs rule tests; T-30 the two spec rule tests; T-32
   `test_base_advance.py`. Orchestrator: `packages/devkit-spec/pyproject.toml` pytest `pythonpath` gains
   `../devkit-docs/tests/support` (T-01's declared pyproject scope, plan section 2's X3 support path) so a spec-only
   run imports `docs_support`; `devkit sync` output `.devkit/installation.json` (sync output).
2. Plan deviations: T-24 drops the adaptive copy's two F5.8-class tautologies (a hash echo of text the test just
   wrote, an `exec` of the test's own source) and its unread observation log while merging into the shared harness,
   the same items decision 3's F5.8 removed from the spec copy; adaptive keeps one parameter
   (`designs-DESIGN-design-docs`). Rule tests that ship in bundles use a local `GIT_*` filter instead of
   `coresupport.git`, because consumer projects do not have repository test support. T-27 and T-28 split into
   integration and e2e leaves with disjoint files. T-30 pins only the rule's own prefix of a PyYAML error message.
3. Checks on the combined tree: every leaf's exit passed (T-22 23, T-23 18, T-24 13, T-25 3, T-26 100, T-27 112 and 3,
   T-28 11 and 1, T-29 72, 155 and 106, T-30 87, T-32 40); `just lint-check` exit 0; `just check` exit 0;
   `just test-affected --base 5e76b3c38 --tier unit-integration` exit 0 (mode=full, 7891 passed, 4 skipped); the 10
   e2e files the wave changed 81 passed; `devkit sync --check` exit 0. Flake loops: T-32 lock test 20/20, T-29
   `spec_format` date nodes 20/20 each.
4. Remaining issues: none; no expected failures carried.
5. Next-wave inputs: release wave 3 (T-31).

### Wave 3 / attempt 1 — green

Starting HEAD `95dca4e08`; observed base `144d24b6a`; tasks T-31.

1. Changes by file and task: T-31 `packages/devkit/tests/conftest.py`, `packages/devkit-spec/tests/conftest.py`,
   `packages/devkit-docs/tests/conftest.py` and `packages/devkit-viewer/tests/conftest.py` import
   `coresupport.git.isolated_git`; new `packages/devkit-adaptive/tests/conftest.py`,
   `packages/devkit-catalog/tests/conftest.py` and `tools/devkit-dev/tests/conftest.py` do the same. Unit records:
   `materials/measurements.md` gains the after run and the per-test delta; feedback
   `feedback/isolated-cleanup-retry-load-flake.md`. No sync output changed.
2. Plan deviations: T-31 ran as two leaves with disjoint conftests. Rule tests under `src/` stay outside the conftest
   trees, since they ship to consumers.
3. Checks on the final tree: `just lint-check`, `just check`, `uv run --frozen devkit sync --check`,
   `uv run --frozen devkit generated check`, `uv run --frozen devkit rules check` and
   `uv run --frozen devkit rules check --ci --base 144d24b6a` each exit 0; `just viewer test` 229 passed;
   `just test all --durations=15` 8307 passed, 17 skipped, 160.6 s wall (baseline 8324 passed, 17 skipped, 207.5 s);
   `just test-dist` 1406 passed; `just rules-test` 26 of 26 rules passed; `just test-e2e` 416 passed, 13 skipped.
   The -17 is accounted test by test in `materials/measurements.md`. Flake loops, 20 runs each, all 20 of 20: the
   isolated execution lifecycle file, the base-advance lock test, the integration pull-request and CLI files, the gate
   interrupted run, the workflow handoff ask flow, the three proposal handoff merge tests, the kind table file, the
   `spec_format` rule tests and the two viewer frontend files.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: none; final declared wave complete.

### Wave 3 / attempt 2 — green

Starting HEAD `b5384e4f1`; observed base `144d24b6a`; tasks T-31 with the review-01 fixes.

1. Changes by file and task: review-01 fixes in admitted scopes. `coresupport/git.py` adds the session-scoped
   `isolated_git_session`, imported beside `isolated_git` in the ten conftests that import it (T-01, T-31);
   `FakeGitHub` moves from `test_pull_request.py` to `testsupport/integration.py`, and `test_cli.py` imports it from
   there (T-05); the `test_wave_recovery.py` comment states what the corruption cases pin (T-13); the wheel cache
   identity covers the build environment and relative working directory (T-04); the devkit-spec and devkit-viewer
   pyright `extraPaths` match their pytest `pythonpath` (T-01); three moved unit tests mirror their sources under
   `tests/unit/base/` and `tests/unit/features/delivery/` (T-15, T-17, T-23 scope extensions); `plan.md` states the
   bounded adaptive evidence narrowing; `materials/measurements.md` records this run.
2. Plan deviations: the three relocations are recorded scope extensions on their owning boundaries.
3. Checks on the final tree: `just lint-check`, `just check`, `uv run --frozen devkit sync --check`,
   `uv run --frozen devkit generated check`, `uv run --frozen devkit rules check` and
   `uv run --frozen devkit rules check --ci --base 144d24b6a` each exit 0; `just viewer test` 229 passed;
   `just test all --durations=15` 8307 passed, 17 skipped, 150.1 s wall; `just test-dist` 1406 passed;
   `just rules-test` 26 of 26; `just test-e2e` 416 passed, 13 skipped; collected 8324 IDs. Flake loops after the
   fixes: the integration pull-request and CLI files 20 of 20 each; the other loops of attempt 1 cover files the fixes
   did not change.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: none; final declared wave complete.
