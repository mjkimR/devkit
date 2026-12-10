---
id: TASKS-cli-prune-dist
spec: SPEC-cli-prune-dist
plan: PLAN-cli-prune-dist
---

# Task Breakdown: `SPEC-cli-prune-dist` Prune devkit-dist CLI: maintenance history, shared, host status, list, recover

## Wave 1
- [x] [T-01] Prune the devkit-dist CLI and configuration: delete the shared feature, remove `host status`, fold `list` into `status --bundles` and `recover` into `sync --recover`, pass deprecated tables through, with tests
  - **_Boundary**: `packages/devkit-dist/`, `.devkit/installation.json` (sync output), `README.md` (scope extension: the quick start restates the removed `devkit list` command that AC-06 replaces with `devkit status --bundles`), `packages/devkit/tests/integration/package/test_agent_output_contract.py` (scope extension: its read-only command list runs the `devkit host status` command that AC-05 removes), `packages/devkit/tests/integration/bundles/harness/test_bundle.py` (scope extension: its fresh-sync test reads the bundle listing through `devkit list`, which AC-06 replaces with `devkit status --bundles`)
  - _Requirements: AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests -q -p no:randomly_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 9dbccdb756566d000508749df6564962b830d893_
  - _Exit-Check: just test-dist_
- [x] [T-02] Delete the maintenance history feature from devkit-agt with its entry points, tests and test support
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/maintenance_history/`, `packages/devkit/pyproject.toml`, `packages/devkit/tests/unit/features/maintenance_history/`, `packages/devkit/tests/integration/features/maintenance_history/`, `packages/devkit/tests/integration/package/test_config_tables.py`, `packages/devkit/tests/integration/package/test_mounted_commands.py`, `packages/devkit/tests/integration/package/test_layering.py`, `packages/devkit/tests/integration/package/test_documented_codes.py`, `packages/devkit/tests/support/testsupport/layering.py`, `packages/devkit/tests/support/testsupport/history.py`, `packages/devkit/README.md`, `.devkit/architecture.toml`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit/tests/integration/package -q -p no:randomly_
- [x] [T-03] Rewrite bundle guidance, guides and package READMEs for the remaining commands
  - **_Boundary**: `packages/devkit-catalog/README.md`, `packages/devkit-catalog/tests/integration/bundles/test_maintenance_history.py`, `packages/devkit-catalog/tests/integration/bundles/test_drift_reconciliation_playbook.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_entrypoints_shared_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_maintained_inventory.py`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/playbooks/agent-asset-conversion/references/project-bundle.md`, `guides/`
  - _Requirements: AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles packages/devkit-spec/tests/integration/bundles/spec -q -p no:randomly_
  - _Exit-Check: uv run --frozen devkit sync --check_
- [x] [T-04] Retire the maintenance history and shared artifact documents, record the superseding ADR and rewrite the affected Living Spec
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-maintenance-history.md`, `docs/capabilities/collaboration/CAP-COLL-shared-artifacts.md`, `docs/usecases/governance/UC-record-a-maintenance-run.md`, `docs/usecases/governance/UC-find-the-latest-maintenance-run.md`, `docs/_archive/capabilities/`, `docs/_archive/usecases/`, `docs/decisions/`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/capabilities/distribution/CAP-DIST-content-packages.md`, `docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md`, `docs/capabilities/host/CAP-HOST-lifecycle-observation.md`, `docs/capabilities/worktree/CAP-WT-task-worktrees.md`, `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md`, `docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md`, `docs/capabilities/delivery/CAP-DLV-performance-pass.md`, `docs/capabilities/delivery/CAP-DLV-review-refactor.md`, `docs/capabilities/delivery/CAP-DLV-test-management.md`, `docs/capabilities/delivery/CAP-DLV-weekly-report.md`, `docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md`, `docs/capabilities/README.md`, `docs/usecases/README.md`, `docs/development/reference/README.md`, `docs/development/reference/maintenance-history.md`, `docs/development/reference/shared.md`, `docs/development/reference/host.md`, `docs/development/reference/distribution.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-3-command-plugins.md`, `docs/architecture/ARCH-06-runtime-view.md`, `docs/operations/OPS-host-hook-dispatch-routing.md`, `docs/steering/glossary.md`, `docs/capabilities/distribution/CAP-DIST-workspace-ownership.md` (scope extension: its reserved harness tables restate the `[maintenance]` reservation of CAP-DIST-sync-and-transactions that AC-09 removes)
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check --ci_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD 5a3b7e868, observed base 9dbccdb75, tasks T-01, T-02, T-03 and T-04, each a separate implementer leaf
in the shared checkout; `.devkit/architecture.toml`, the sync and the recorded scope extensions by the orchestrator.

1. Changes:
   - T-01: deleted `devkit_dist.features.shared` and its tests; removed `list`, `recover` and `shared` from the
     built-in commands, `maintenance` from `HARNESS_COMMANDS` and `devkit host status`; added `devkit status --bundles`
     and `devkit sync --recover`; `DEPRECATED_TABLES` pass-through with `ConfigTableDeprecatedNotice`
     (`CONFIG_TABLE_DEPRECATED`) in `features/project`; dropped `[shared]` and `maintenance` from templates, runtime
     tables and the effective configuration; hints now name `status --bundles`, `sync --recover` and `devkit status`;
     `consumption.md` and `packages/devkit-dist/README.md` rewritten; tests moved and added for AC-01 to AC-07.
     Orchestrator: root `README.md`, `test_agent_output_contract.py` and the harness `test_bundle.py` (scope
     extensions), and a class-level `fix` on the notice for the agent-output contract.
   - T-02: deleted `devkit_agt.features.maintenance_history`, its tests and `testsupport/history.py`; removed both
     `maintenance` entry points; updated the package tests and `packages/devkit/README.md` (also its `rules context`
     sentence).
   - T-03: removed the spec-orchestrate "Shared artifacts" section and repinned its tests; renamed the catalog test to
     `test_drift_reconciliation_playbook.py` without the history test; `devkit status --bundles` in the catalog README,
     the adaptive project-bundle reference and the guides; an upgrade line in `guides/INSTALL_GUIDE.md`.
   - T-04: retired CAP-DLV-maintenance-history, CAP-COLL-shared-artifacts, UC-record-a-maintenance-run and
     UC-find-the-latest-maintenance-run to `docs/_archive/`; deleted the maintenance history and shared references;
     added `ADR-prune-dist-cli-surface` with pointer lines in the superseded ADRs; rewrote the affected capabilities,
     architecture, operations, references and glossary. Orchestrator: `CAP-DIST-workspace-ownership` (scope extension).
   - Orchestrator: `.devkit/architecture.toml` (the `shared` and `maintenance_history` features, edges and public
     modules, and the stale `devkit_dist.features.shared` edges of the spec `proposals` and `delivery` features);
     `uv sync --frozen`; `devkit sync` (sync output: `.devkit/installation.json`).
2. Deviations: T-04 deleted the whole "Optional maintenance history" sections of four maintenance capabilities
   (they held only the retired rule and citations) and also added pointer lines to ADR-internal-repository-viewer and
   ADR-remove-unused-cli-options-without-shims, whose statements named the removed commands. T-03 kept
   `test_entrypoints_shared_guidance.py` as a negative guard instead of deleting it. Union inspection cannot attribute
   an edit one leaf made in a sibling's path; every changed path lies inside the admitted union.
3. Checks on the final combined tree: `just lint-check` pass; `just check` pass; `uv run --frozen devkit rules check`
   0 errors; `uv run --frozen devkit sync --check` OK; `git diff --check` clean; `just test-affected --base
   9dbccdb756566d000508749df6564962b830d893` (mode=full): first run 4 failed (removed commands in two package tests
   and the notice contract), fixed, rerun 7918 passed, 4 skipped; `just test-dist` 1373 passed;
   `pytest packages/devkit-dist/tests/e2e` 2 passed, 12 skipped (standalone cases, run by `test-dist`).
4. Remaining: `just smoke` not run (wheel build; CI runs it). No expected failures carried.
5. Next-wave inputs: none; review follows.
