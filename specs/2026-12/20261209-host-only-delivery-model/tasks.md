---
id: TASKS-host-only-delivery-model
spec: SPEC-host-only-delivery-model
plan: PLAN-host-only-delivery-model
---

# Task Breakdown: `SPEC-host-only-delivery-model` Retire the Host-less pipeline topology

## Wave 1
- [ ] [T-01] Collapse the 9 branched spec bundle templates to plain Markdown with the local text, and drop the environment parametrization and cloud-only tests of the spec bundle tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/completion.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/completion.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/git-policy.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/git-policy.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/references/recovery.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/references/recovery.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review-proposal/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review-proposal/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/workflow-signals.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/workflow-signals.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`, `packages/devkit-spec/tests/integration/bundles/spec/`, `packages/devkit-spec/tests/support/spec_support/`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [ ] [T-02] Plan acceptance drops the environment digest and `accept` keeps only its `--direct` forms, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/delivery/`, `packages/devkit-spec/src/devkit_spec/features/proposals/`, `packages/devkit-spec/src/devkit_spec/features/policy/services/config.py`, `packages/devkit-spec/src/devkit_spec/base/errors.py`, `packages/devkit-spec/README.md`, `packages/devkit-spec/tests/integration/features/`, `packages/devkit-spec/tests/integration/package/test_help_and_notices.py`, `packages/devkit-spec/tests/unit/`, `packages/devkit-spec/tests/e2e/`
  - _Requirements: AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/features packages/devkit-spec/tests/integration/package/test_help_and_notices.py packages/devkit-spec/tests/unit packages/devkit-spec/tests/e2e/features/delivery -q_
- [ ] [T-03] Catalog playbooks drop external-runner wording and keep the unattended boundary
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/review-refactor/SKILL.md`, `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/performance-pass/SKILL.md`, `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/test-management/SKILL.md`, `packages/devkit-catalog/README.md`, `packages/devkit-catalog/tests/integration/bundles/test_bundles.py` (scope extension: the playbook guidance test pins the external-runner phrase this task rewords)
  - _Requirements: AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles/test_bundles.py -q_
- [ ] [T-04] Guides, development references and the devkit bundle consumption instruction drop the cloud setup, the flags, the `[execution]` key and the old mode name
  - **_Boundary**: `guides/INSTALL_GUIDE.md`, `guides/install/new-repository.md`, `guides/install/existing-repository.md`, `guides/install/verification-ownership.md`, `docs/development/reference/distribution.md`, `docs/development/ci-cd.md`, `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md`
  - _Requirements: AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check guides docs/development packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md_

## Wave 2
- [ ] [T-05] Spec bundle guidance assumes a Host: runner, Cloud Agent and Hub-invocation text removed, the mode renamed `orchestrated`, Planning acceptance named `accept-plan`, with guidance tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, `packages/devkit-spec/tests/integration/bundles/spec/`
  - _Requirements: AC-08, AC-10_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
  - _Exit-Check: uv run --frozen devkit sync --check_
- [ ] [T-06] devkit-dist removes the execution render dimension: flags, config keys, resolver, `config show` field and receipt writing, with a tolerant receipt reader, and tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/`, `packages/devkit-dist/tests/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: T-01, T-02, T-04_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests -q_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
- [ ] [T-07] Architecture names two modes and autohub only as a toolchain consumer
  - **_Boundary**: `docs/architecture/ARCH-04-delivery-strategy.md`, `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`, `docs/architecture/ARCH-04-2-delivery-policy.md`
  - _Requirements: AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check docs/architecture_
- [ ] [T-08] Superseded and affected decisions get pointer lines, wording and name repairs
  - **_Boundary**: `docs/decisions/2026-11/20261102-orchestration-workers.md`, `docs/decisions/2026-10/20261022-proposal-acceptance.md`, `docs/decisions/2026-10/20261022-configuration-language-and-rendering.md`, `docs/decisions/2026-11/20261102-delivery-classification.md`, `docs/decisions/2026-11/20261110-verification-execution-ownership.md`, `docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md`, `docs/decisions/2026-11/20261102-retire-native-approval-and-moved-ownership-clauses.md`, `docs/decisions/2026-11/20261102-local-and-pull-request-integration.md`, `docs/decisions/2026-11/20261102-test-selection-and-ci.md`, `docs/decisions/2026-12/20261207-spec-worktree-orchestrator.md`, `docs/decisions/2026-11/20261102-delivery-approval-and-lifecycle-authority.md`, `docs/decisions/2026-12/20261209-retire-host-less-topology.md`, `docs/decisions/2026-12/20261209-remove-execution-render-dimension.md`
  - _Requirements: AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check docs/decisions_
- [ ] [T-09] Acceptance capabilities name `accept-plan` as the Planning route and drop the `cloud-pr` route and runner clauses
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
  - _Requirements: AC-07, AC-09_
  - _Depends-On: T-02_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [ ] [T-10] Other delivery capabilities drop `cloud-pr`, Cloud Agent and external-runner wording and rename the mode
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-project-policy.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-performance-pass.md`, `docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md`, `docs/capabilities/delivery/CAP-DLV-review-refactor.md`, `docs/capabilities/delivery/CAP-DLV-workflow-definitions.md`
  - _Requirements: AC-08, AC-09_
  - _Depends-On: T-03_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [ ] [T-11] Distribution, harness, worktree and integration capabilities drop the render dimension and rename the mode
  - **_Boundary**: `docs/capabilities/distribution/CAP-DIST-agent-projections.md`, `docs/capabilities/distribution/CAP-DIST-content-packages.md`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/capabilities/distribution/CAP-DIST-manifest-spec.md`, `docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md`, `docs/capabilities/distribution/CAP-DIST-workspace-ownership.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/worktree/CAP-WT-task-worktrees.md`, `docs/capabilities/integration/CAP-INT-mcp-services.md`
  - _Requirements: AC-01, AC-04, AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities_
- [ ] [T-12] Use cases and the glossary follow the acceptance fold, the mode rename and the render removal
  - **_Boundary**: `docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md`, `docs/usecases/governance/UC-speed-up-selected-slow-operations.md`, `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`, `docs/usecases/delivery/UC-drive-development-to-integration.md`, `docs/steering/glossary.md`
  - _Requirements: AC-07, AC-09_
  - _Depends-On: T-02_
  - _Exit-Check: uv run --frozen devkit rules check docs/usecases docs/steering/glossary.md_
  - _Exit-Check: uv run --frozen devkit docs list --strict_
