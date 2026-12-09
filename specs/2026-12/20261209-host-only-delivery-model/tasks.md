---
id: TASKS-host-only-delivery-model
spec: SPEC-host-only-delivery-model
plan: PLAN-host-only-delivery-model
---

# Task Breakdown: `SPEC-host-only-delivery-model` Retire the Host-less pipeline topology

## Wave 1
- [x] [T-01] Collapse the 9 branched spec bundle templates to plain Markdown with the local text, and drop the environment parametrization and cloud-only tests of the spec bundle tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/completion.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/completion.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/git-policy.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/git-policy.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/references/recovery.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/references/recovery.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review-proposal/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review-proposal/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/workflow-signals.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/workflow-signals.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`, `packages/devkit-spec/tests/integration/bundles/spec/`, `packages/devkit-spec/tests/support/spec_support/`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/usecases/delivery/UC-drive-development-to-integration.md`, `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [x] [T-02] Plan acceptance drops the environment digest and `accept` keeps only its `--direct` forms, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/delivery/`, `packages/devkit-spec/src/devkit_spec/features/proposals/`, `packages/devkit-spec/src/devkit_spec/features/policy/services/config.py`, `packages/devkit-spec/src/devkit_spec/base/errors.py`, `packages/devkit-spec/README.md`, `packages/devkit-spec/tests/integration/features/`, `packages/devkit-spec/tests/integration/package/test_help_and_notices.py`, `packages/devkit-spec/tests/unit/`, `packages/devkit-spec/tests/e2e/`
  - _Requirements: AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/features packages/devkit-spec/tests/integration/package/test_help_and_notices.py packages/devkit-spec/tests/unit packages/devkit-spec/tests/e2e/features/delivery -q_
- [x] [T-03] Catalog playbooks drop external-runner wording and keep the unattended boundary
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/review-refactor/SKILL.md`, `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/performance-pass/SKILL.md`, `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/test-management/SKILL.md`, `packages/devkit-catalog/README.md`, `packages/devkit-catalog/tests/integration/bundles/test_bundles.py` (scope extension: the playbook guidance test pins the external-runner phrase this task rewords)
  - _Requirements: AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles/test_bundles.py -q_
- [x] [T-04] Guides, development references and the devkit bundle consumption instruction drop the cloud setup, the flags, the `[execution]` key and the old mode name
  - **_Boundary**: `guides/INSTALL_GUIDE.md`, `guides/install/new-repository.md`, `guides/install/existing-repository.md`, `guides/install/verification-ownership.md`, `docs/development/reference/distribution.md`, `docs/development/ci-cd.md`, `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md`
  - _Requirements: AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check guides docs/development packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md_

## Wave 2
- [x] [T-05] Spec bundle guidance assumes a Host: runner, Cloud Agent and Hub-invocation text removed, the mode renamed `orchestrated`, Planning acceptance named `accept-plan`, with guidance tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, `packages/devkit-spec/tests/integration/bundles/spec/`
  - _Requirements: AC-08, AC-10_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
  - _Exit-Check: uv run --frozen devkit sync --check_
- [x] [T-06] devkit-dist removes the execution render dimension: flags, config keys, resolver, `config show` field and receipt writing, with a tolerant receipt reader, and tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/`, `packages/devkit-dist/tests/`, `packages/devkit/tests/integration/features/worktree/test_local_config.py` (scope extension: Host-granted fixture-only repair, the local config fixtures wrote the removed [execution] table), `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests/test_rule.py` (scope extension: Host-granted fixture-only repair, the template fixture named the removed execution.environment variable)
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: T-01, T-02, T-04_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests -q_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
- [x] [T-07] Architecture names two modes and autohub only as a toolchain consumer
  - **_Boundary**: `docs/architecture/ARCH-04-delivery-strategy.md`, `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`, `docs/architecture/ARCH-04-2-delivery-policy.md`
  - _Requirements: AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check docs/architecture_
- [x] [T-08] Superseded and affected decisions get pointer lines, wording and name repairs
  - **_Boundary**: `docs/decisions/2026-11/20261102-orchestration-workers.md`, `docs/decisions/2026-10/20261022-proposal-acceptance.md`, `docs/decisions/2026-10/20261022-configuration-language-and-rendering.md`, `docs/decisions/2026-11/20261102-delivery-classification.md`, `docs/decisions/2026-11/20261110-verification-execution-ownership.md`, `docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md`, `docs/decisions/2026-11/20261102-retire-native-approval-and-moved-ownership-clauses.md`, `docs/decisions/2026-11/20261102-local-and-pull-request-integration.md`, `docs/decisions/2026-11/20261102-test-selection-and-ci.md`, `docs/decisions/2026-12/20261207-spec-worktree-orchestrator.md`, `docs/decisions/2026-11/20261102-delivery-approval-and-lifecycle-authority.md`, `docs/decisions/2026-12/20261209-retire-host-less-topology.md`, `docs/decisions/2026-12/20261209-remove-execution-render-dimension.md`
  - _Requirements: AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check docs/decisions_
- [x] [T-09] Acceptance capabilities name `accept-plan` as the Planning route and drop the `cloud-pr` route and runner clauses
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
  - _Requirements: AC-07, AC-09_
  - _Depends-On: T-02_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [x] [T-10] Other delivery capabilities drop `cloud-pr`, Cloud Agent and external-runner wording and rename the mode
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-project-policy.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-performance-pass.md`, `docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md`, `docs/capabilities/delivery/CAP-DLV-review-refactor.md`, `docs/capabilities/delivery/CAP-DLV-workflow-definitions.md`
  - _Requirements: AC-08, AC-09_
  - _Depends-On: T-03_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [x] [T-11] Distribution, harness, worktree and integration capabilities drop the render dimension and rename the mode
  - **_Boundary**: `docs/capabilities/distribution/CAP-DIST-agent-projections.md`, `docs/capabilities/distribution/CAP-DIST-content-packages.md`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/capabilities/distribution/CAP-DIST-manifest-spec.md`, `docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md`, `docs/capabilities/distribution/CAP-DIST-workspace-ownership.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/worktree/CAP-WT-task-worktrees.md`, `docs/capabilities/integration/CAP-INT-mcp-services.md`
  - _Requirements: AC-01, AC-04, AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities_
- [x] [T-12] Use cases and the glossary follow the acceptance fold, the mode rename and the render removal
  - **_Boundary**: `docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md`, `docs/usecases/governance/UC-speed-up-selected-slow-operations.md`, `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`, `docs/usecases/delivery/UC-drive-development-to-integration.md`, `docs/steering/glossary.md`
  - _Requirements: AC-07, AC-09_
  - _Depends-On: T-02_
  - _Exit-Check: uv run --frozen devkit rules check docs/usecases docs/steering/glossary.md_
  - _Exit-Check: uv run --frozen devkit docs list --strict_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `4fa557d39`; observed base `main` at `e22a3fed7` (merged at `720b782d3`); tasks T-01, T-02, T-03, T-04.

1. Changes by file and task: T-01 turned the 9 branched spec bundle templates (`completion.md`, `git-policy.md`, `spec-integrate/SKILL.md`, `spec-integrate/references/recovery.md`, `spec-review-proposal/SKILL.md`, `spec-orchestrate/SKILL.md`, `spec-next/references/workflow-signals.md`, `subagents/planning-worker.md`, `subagents/development-worker.md`) into plain Markdown byte-identical to the former local render, pointed `bundle.toml` at the two subagent files, removed the environment parametrization from 20 spec bundle tests and deleted `test_cloud_guidance.py` (its local-only assertions moved to `test_proposal_review_report_guidance.py` and `test_entrypoints_shared_guidance.py`); it also repaired the `.md.jinja` entrypoints of 5 docs. T-02 dropped the environment from the `accept-plan` digest and its stale messages, added `DirectAcceptProposalUseCase` so `accept` without `--direct` is `SPEC_PROPOSAL_ACCEPT_REFUSED` with an `accept-plan` fix, updated `errors.py`, `scaffold.py`, `proposals.py`, `README.md`, the policy help text and the tests. T-03 replaced "an external runner naming" with "a scheduled trigger naming" in the performance-pass and review-refactor playbooks and their catalog test. T-04 removed the INSTALL_GUIDE cloud setup and its links, the flags and `[execution]` key from `docs/development/reference/distribution.md` and `consumption.md`, and renamed the mode in `verification-ownership.md` and `ci-cd.md`. Sync output (orchestrator): `.devkit/installation.json`.
2. Plan deviations and reasons: the `.md.jinja` entrypoints of `CAP-DLV-delivery-roles`, `CAP-DLV-delivery-workflows`, `CAP-DLV-proposal-planning`, `UC-drive-development-to-integration` and `UC-plan-and-hand-off-a-proposal` broke `RULE-code-entrypoints`; the orchestrator repaired them under T-01, whose boundary now names them (all declared write scope). T-02 put the refusal in a new use case so the adapter calls a use case, and also dropped "environment" from the before-merge stale message. T-03 left `test-management/SKILL.md` and `packages/devkit-catalog/README.md` unchanged: their "runner" means a test runner.
3. Checks: ruff check and format check on `packages` passed; the wave exits (`pytest` on spec bundle tests, spec features, help test, unit and delivery e2e, and catalog `test_bundles.py`) 1883 passed; `devkit rules check` 0 errors after the entrypoint repair; `just check` passed (pyright 0 errors); `just test-affected` mode=partial 2292 passed; `devkit sync --check` OK. `devkit generated check` reports `.devkit/installation.json` stale against the uncommitted tree only; it is rerun after the commit.
4. Remaining issues: `docs/proposals/PROP-host-proactive-guidance/proposal.md` names a renamed `.md.jinja` path as plain text (denied path, for the Host). Expected failures: none.
5. Next-wave inputs: wave 2 dispatches T-05 to T-12; T-05 updates `test_scope_extension_guidance.py` cloud phrases together with the wording; T-06 keeps the `environment` argument of the test-support bundle reader accepted and ignored.

### Wave 2 / attempt 1 — held

Starting HEAD `2fdf66ee8`; observed base `main` at `e22a3fed7` (merged at `720b782d3`); tasks T-05, T-06, T-07, T-08, T-09, T-10, T-11, T-12.

1. Changes by file and task: T-05 removed the Runner notes, the runner text of the review feedback breakpoint and the PR-ready runner binding from `sdd-spec-feature.md` (one executor sentence declares `lint-ci-clean` and `merged` with `--given`), removed Cloud Agent, cloud-run, autohub, Work Plan Item and Hub-invocation wording across the spec bundle, renamed the mode `orchestrated` and named `accept-plan` as the Planning gate in `sdd-proposal.md`, `proposals-catalog.md`, `worker-records.md` and `templates/proposal.md`, with absence and wording tests. T-06 removed `--cloud/--local`, the `[execution]` keys, `resolve_execution_environment`, the `config show` field, the environment render input, digest and status finding from devkit-dist; the receipt reader tolerates `execution_environment` (`local`/`cloud`) and marks it as a legacy key so sync rewrites the receipt and `--locked` reports `RECEIPT_STALE`; tests `test_template_rendering.py` (replacing `test_execution_rendering.py`) and `test_legacy_receipt_key.py` cover AC-01 to AC-04. T-07 rewrote `ARCH-04-delivery-strategy`, `ARCH-04-1-ecosystem-boundaries` and `ARCH-04-2-delivery-policy`. T-08 made the ADR wording and name repairs (the three pointer lines already existed). T-09, T-10 and T-11 applied the target capability edits; T-12 the use cases and glossary. Sync output (orchestrator): `.devkit/installation.json` (drops `execution_environment`).
2. Plan deviations and reasons: T-06 added a non-comparing `legacy_keys` receipt field so an old receipt is rewritten by plain sync (AC-01, Assumption 2); T-09 also dropped "environment" from `CAP-DLV-proposal-acceptance` §4.7 and the runner parentheticals of `CAP-DLV-delivery-workflows` §4.3-§4.4; T-10 changed "runners" to "executors" in `CAP-DLV-workflow-definitions`; T-11 also dropped environment wording around sync journal and status in `CAP-DIST-sync-and-transactions`.
3. Checks: ruff check and format check passed; `just check` passed (pyright 0 errors); `devkit rules check` 0 errors; `devkit docs list --strict` exit 0; `devkit sync --check` OK; `just test-affected` mode=full: 3 failed, 7858 passed, 4 skipped. Leaf exits: spec bundle tests 653 passed, devkit-dist tests 1399 passed, `just test-dist` 1413 passed. Managed workflows `wc -w`: `sdd-spec-feature.md` 1405 to 1350, `sdd-session-feature.md` 1156 to 1115, `sdd-proposal.md` 1288 to 1281, `sdd-session-bugfix.md` 626 to 621, `sdd-spec-bugfix.md` 1039 unchanged.
4. Remaining issues: `packages/devkit/tests/integration/features/worktree/test_local_config.py::test_copy_before_setup_and_independent_snapshot`, `::test_copy_failure_retains_checkout_without_setup` and `::test_copy_rejects_symlinked_destination_parent_before_setup` fail with `CONFIG_LOCAL_KEY_FORBIDDEN` because their fixtures write `[execution]` into `config.local.toml`; that path is outside this unit's write scope. `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests/test_rule.py:198` still uses `{{ execution.environment }}` as a fixture string (passes; outside scope). Expected failures: none admitted.
5. Next-wave inputs: held for Host authority over the two paths above; after re-fixturing them (for example `[presentation]` with `language = "ko"`), rerun the final tier and record attempt 2.

### Wave 2 / attempt 2 — green

Starting HEAD `5417e9fa5`; observed base `main` at `e22a3fed7` (merged at `720b782d3`); tasks T-05, T-06, T-07, T-08, T-09, T-10, T-11, T-12.

1. Changes by file and task: T-06 (recovery, Host-granted fixture-only scope recorded as scope extensions on its `_Boundary:`): `packages/devkit/tests/integration/features/worktree/test_local_config.py` writes `[presentation]` `language` instead of the removed `[execution]` table, keeping each test's intent; `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests/test_rule.py` uses `{{ vars.example }}` as its template fixture. The wave 2 attempt 1 changes stand unchanged. Sync output: none new (`.devkit/installation.json` unchanged).
2. Plan deviations and reasons: none beyond attempt 1; the two fixture paths are a Host recovery grant for worker-01's problem, resolved by `resolution-01.yaml`.
3. Checks: ruff check and format check on `packages` passed; `just check` passed (pyright 0 errors); `just test-affected` mode=full 7861 passed, 4 skipped; `just test-dist` 1413 passed; `devkit sync --check` OK; `devkit rules check` 0 errors; `devkit generated check` stale=0 at `988b0156c`; `devkit docs list --strict` exit 0; every declared exit of waves 1 and 2 is covered by these runs. AC-05 search: only `receipt.py` matches.
4. Remaining issues: none. Expected failures: none.
5. Next-wave inputs: final declared wave; review-refine follows.

### Wave 2 / attempt 3 — green

Starting HEAD `c5d7a1bcb`; observed base `main` at `e22a3fed7` (merged at `720b782d3`); tasks T-05, T-06, T-07, T-08, T-09, T-10, T-11, T-12 (review-refine and living-spec-draft fixes on the final wave).

1. Changes by file and task: review-01 fixes at `3fea366aa`: T-07 `ARCH-04-delivery-strategy` flowchart labels and `ARCH-04-1-ecosystem-boundaries` Host row and devkit-spec restricted actions; T-08 the "Installation guides distinguish cloud setup" clause added to the supersession enumerations of `ADR-remove-execution-render-dimension` and `ADR-configuration-language-and-rendering`, and a historical note in `ADR-delivery-approval-and-lifecycle-authority`; T-11 the `CAP-HARN-agent-guidance` `spec-review-proposal` row and the `CAP-DIST-sync-and-transactions` upgrade statements; T-12 the glossary **Host** entry; T-02 `packages/devkit-spec/tests/integration/features/delivery/test_plan_accept_snapshot.py` (AC-06); T-05 `packages/devkit-spec/tests/integration/bundles/spec/test_maintained_inventory.py` (environment-free maintained bundle audit). reconcile-check-01 fix at `b2388347c`: T-11 the `CAP-DIST-manifest-spec` summary. Sync output: none.
2. Plan deviations and reasons: the ADR supersession enumeration repair is recorded in `reconcile.md`; the promoted ADR's Consequences are unchanged (reference-repair scope), the upgrade friction is stated in its owner capability.
3. Checks at `2d4bcfdad`: ruff check and format check passed; `just check` passed; `just test-affected` mode=full 7867 passed, 4 skipped; `just test-dist` 1413 passed; `devkit sync --check` OK; `devkit rules check` 0 errors; `devkit generated check` stale=0; `devkit docs list --strict` exit 0.
4. Remaining issues: none. Expected failures: none.
5. Next-wave inputs: final declared wave; the final change report follows.
