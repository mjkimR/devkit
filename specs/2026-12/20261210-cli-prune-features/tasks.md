---
id: TASKS-cli-prune-features
spec: SPEC-cli-prune-features
plan: PLAN-cli-prune-features
---

# Task Breakdown: `SPEC-cli-prune-features` Prune feature CLI leaves: rules context, workflow checks, exec logs, docs area, docs supersession, adaptive show/return

## Wave 1
- [ ] [T-01] Remove `devkit rules context` with its read-only use case, session memo and excerpt code, its tests and contract rules
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/rules/`, `packages/devkit/tests/unit/features/rules/`, `packages/devkit/tests/integration/features/rules/`, `packages/devkit/tests/e2e/features/gate/test_notice_cli.py` (scope extension: drops the removed rules context call from the CAP-GOV-rules-engine#nonblocking-consideration test), `docs/capabilities/governance/CAP-GOV-rules-engine.md`, `docs/development/reference/rules.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: just test devkit packages/devkit/tests/unit/features/rules packages/devkit/tests/integration/features/rules packages/devkit/tests/e2e/features/gate/test_notice_cli.py_
- [ ] [T-02] Remove `devkit workflow checks` and `ListChecksUseCase` with their tests and documentation
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/workflow/`, `packages/devkit/tests/unit/features/workflow/`, `packages/devkit/tests/integration/features/workflow/`, `docs/capabilities/delivery/CAP-DLV-cli-and-output.md`, `docs/capabilities/delivery/CAP-DLV-workflow-definitions.md`, `docs/development/reference/workflow.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: just test devkit packages/devkit/tests/unit/features/workflow packages/devkit/tests/integration/features/workflow_
- [ ] [T-03] Remove `devkit exec logs`; the lifecycle tests read the log evidence paths from `status` and `wait`
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/isolated_execution/`, `packages/devkit/tests/unit/features/isolated_execution/`, `packages/devkit/tests/e2e/features/isolated_execution/`, `docs/capabilities/harness/CAP-HARN-isolated-execution.md`, `docs/development/reference/exec.md`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: just test devkit packages/devkit/tests/unit/features/isolated_execution packages/devkit/tests/e2e/features/isolated_execution_
- [ ] [T-04] Add `devkit docs refs --supersedes`, remove `devkit docs supersession`, and move the ADR consolidation playbook to it
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/unit/features/documents/`, `packages/devkit-docs/tests/integration/features/documents/`, `packages/devkit-docs/README.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/playbooks/adr-consolidation/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py`, `docs/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/capabilities/documents/CAP-DOCS-document-model.md`, `docs/capabilities/harness/CAP-HARN-command-mount.md`, `docs/usecases/documents/UC-find-the-right-documents.md`
  - _Requirements: AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-docs packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents_
  - _Exit-Check: just test devkit-spec packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py_
- [ ] [T-05] Remove `adaptive assignment show`, fold `return` into `verify`, and update the adaptive bundle and contracts
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/assignment/`, `packages/devkit-adaptive/tests/unit/features/assignment/`, `packages/devkit-adaptive/tests/integration/features/assignment/`, `packages/devkit-adaptive/tests/integration/bundles/`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/`, `packages/devkit-adaptive/README.md`, `docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md` (scope extension: the contract defining devkit adaptive assignment whose show and return verbs AC-07 and AC-08 change), `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/development/reference/adaptive.md`
  - _Requirements: AC-07, AC-08, AC-09_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-adaptive packages/devkit-adaptive/tests/unit/features/assignment packages/devkit-adaptive/tests/integration_
- [ ] [T-06] Record ADR-cli-leaf-pruning (planned) with its partial-supersession statements and the earlier ADRs' pointers
  - **_Boundary**: `docs/decisions/2026-12/20261210-cli-leaf-pruning.md`, `docs/decisions/2026-11/20261113-change-scoped-rule-notices.md`, `docs/decisions/2026-11/20261106-isolated-test-runs.md`, `docs/decisions/2026-11/20261110-adaptive-assignment-commands.md`
  - _Requirements: AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/decisions_

## Wave 2
- [ ] [T-07] Remove the `devkit docs area` CLI, keep its use cases and the blockers provider, and update the area documents and decisions
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/src/devkit_docs/base/errors.py`, `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/src/devkit_docs/features/documents/services/blockers.py`, `packages/devkit-docs/src/devkit_docs/features/remarks/usecases/area.py`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/unit/features/evidence/`, `packages/devkit-docs/tests/e2e/features/evidence/`, `packages/devkit-docs/README.md`, `packages/devkit-spec/pyproject.toml`, `packages/devkit-spec/src/devkit_spec/features/scope/services/blockers.py`, `packages/devkit-viewer/tests/integration/features/browse/test_area.py`, `docs/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/capabilities/documents/CAP-DOCS-namespaces.md`, `docs/capabilities/documents/CAP-DOCS-volatile-remarks.md`, `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`, `docs/capabilities/documents/CAP-DOCS-document-model.md`, `docs/decisions/2026-12/20261210-cli-leaf-pruning.md`, `docs/decisions/2026-12/20261209-area-rollup.md`, `docs/decisions/2026-12/20261209-blockers-overlay.md`, `docs/decisions/2026-12/20261209-volatile-remark-store.md`, `docs/decisions/2026-12/20261209-viewer-area-status-data-path.md`, `docs/usecases/viewer/UC-read-area-status.md`
  - _Requirements: AC-04, AC-10_
  - _Depends-On: T-04, T-06_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 9dbccdb756566d000508749df6564962b830d893_
  - _Exit-Check: uv run --frozen devkit rules check_
