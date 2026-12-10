---
id: TASKS-cli-prune-dist
spec: SPEC-cli-prune-dist
plan: PLAN-cli-prune-dist
---

# Task Breakdown: `SPEC-cli-prune-dist` Prune devkit-dist CLI: maintenance history, shared, host status, list, recover

## Wave 1
- [ ] [T-01] Prune the devkit-dist CLI and configuration: delete the shared feature, remove `host status`, fold `list` into `status --bundles` and `recover` into `sync --recover`, pass deprecated tables through, with tests
  - **_Boundary**: `packages/devkit-dist/`
  - _Requirements: AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests -q -p no:randomly_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 9dbccdb756566d000508749df6564962b830d893_
  - _Exit-Check: just test-dist_
- [ ] [T-02] Delete the maintenance history feature from devkit-agt with its entry points, tests and test support
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/maintenance_history/`, `packages/devkit/pyproject.toml`, `packages/devkit/tests/unit/features/maintenance_history/`, `packages/devkit/tests/integration/features/maintenance_history/`, `packages/devkit/tests/integration/package/test_config_tables.py`, `packages/devkit/tests/integration/package/test_mounted_commands.py`, `packages/devkit/tests/integration/package/test_layering.py`, `packages/devkit/tests/integration/package/test_documented_codes.py`, `packages/devkit/tests/support/testsupport/layering.py`, `packages/devkit/tests/support/testsupport/history.py`, `packages/devkit/README.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit/tests/integration/package -q -p no:randomly_
- [ ] [T-03] Rewrite bundle guidance, guides and package READMEs for the remaining commands
  - **_Boundary**: `packages/devkit-catalog/README.md`, `packages/devkit-catalog/tests/integration/bundles/test_maintenance_history.py`, `packages/devkit-catalog/tests/integration/bundles/test_drift_reconciliation_playbook.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_entrypoints_shared_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_maintained_inventory.py`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/playbooks/agent-asset-conversion/references/project-bundle.md`, `guides/`
  - _Requirements: AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles packages/devkit-spec/tests/integration/bundles/spec -q -p no:randomly_
  - _Exit-Check: uv run --frozen devkit sync --check_
- [ ] [T-04] Retire the maintenance history and shared artifact documents, record the superseding ADR and rewrite the affected Living Spec
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-maintenance-history.md`, `docs/capabilities/collaboration/CAP-COLL-shared-artifacts.md`, `docs/usecases/governance/UC-record-a-maintenance-run.md`, `docs/usecases/governance/UC-find-the-latest-maintenance-run.md`, `docs/_archive/capabilities/`, `docs/_archive/usecases/`, `docs/decisions/`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/capabilities/distribution/CAP-DIST-content-packages.md`, `docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md`, `docs/capabilities/host/CAP-HOST-lifecycle-observation.md`, `docs/capabilities/worktree/CAP-WT-task-worktrees.md`, `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md`, `docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md`, `docs/capabilities/delivery/CAP-DLV-performance-pass.md`, `docs/capabilities/delivery/CAP-DLV-review-refactor.md`, `docs/capabilities/delivery/CAP-DLV-test-management.md`, `docs/capabilities/delivery/CAP-DLV-weekly-report.md`, `docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md`, `docs/capabilities/README.md`, `docs/usecases/README.md`, `docs/development/reference/README.md`, `docs/development/reference/maintenance-history.md`, `docs/development/reference/shared.md`, `docs/development/reference/host.md`, `docs/development/reference/distribution.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-3-command-plugins.md`, `docs/architecture/ARCH-06-runtime-view.md`, `docs/operations/OPS-host-hook-dispatch-routing.md`, `docs/steering/glossary.md`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check --ci_
