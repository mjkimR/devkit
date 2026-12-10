---
id: TASKS-cli-prune-features
spec: SPEC-cli-prune-features
plan: PLAN-cli-prune-features
---

# Task Breakdown: `SPEC-cli-prune-features` Prune feature CLI leaves: rules context, workflow checks, exec logs, docs area, docs supersession, adaptive show/return

## Wave 1
- [x] [T-01] Remove `devkit rules context` with its read-only use case, session memo and excerpt code, its tests and contract rules
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/rules/`, `packages/devkit/tests/unit/features/rules/`, `packages/devkit/tests/integration/features/rules/`, `packages/devkit/tests/e2e/features/gate/test_notice_cli.py` (scope extension: drops the removed rules context call from the CAP-GOV-rules-engine#nonblocking-consideration test), `docs/capabilities/governance/`, `docs/development/reference/rules.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: just test devkit packages/devkit/tests/unit/features/rules packages/devkit/tests/integration/features/rules packages/devkit/tests/e2e/features/gate/test_notice_cli.py_
- [x] [T-02] Remove `devkit workflow checks` and `ListChecksUseCase` with their tests and documentation
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/workflow/`, `packages/devkit/tests/unit/features/workflow/`, `packages/devkit/tests/integration/features/workflow/`, `docs/capabilities/delivery/CAP-DLV-cli-and-output.md`, `docs/capabilities/delivery/CAP-DLV-workflow-definitions.md`, `docs/development/reference/workflow.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: just test devkit packages/devkit/tests/unit/features/workflow packages/devkit/tests/integration/features/workflow_
- [x] [T-03] Remove `devkit exec logs`; the lifecycle tests read the log evidence paths from `status` and `wait`
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/isolated_execution/`, `packages/devkit/tests/unit/features/isolated_execution/`, `packages/devkit/tests/e2e/features/isolated_execution/`, `docs/capabilities/harness/CAP-HARN-isolated-execution.md`, `docs/development/reference/exec.md`, `packages/devkit/README.md`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: just test devkit packages/devkit/tests/unit/features/isolated_execution packages/devkit/tests/e2e/features/isolated_execution_
- [x] [T-04] Add `devkit docs refs --supersedes`, remove `devkit docs supersession`, and move the ADR consolidation playbook to it
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/unit/features/documents/`, `packages/devkit-docs/tests/integration/features/documents/`, `packages/devkit-docs/README.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/playbooks/adr-consolidation/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py`, `docs/capabilities/documents/`, `docs/capabilities/harness/CAP-HARN-command-mount.md`, `docs/usecases/documents/UC-find-the-right-documents.md`
  - _Requirements: AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-docs packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents_
  - _Exit-Check: just test devkit-spec packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py_
- [x] [T-05] Remove `adaptive assignment show`, fold `return` into `verify`, and update the adaptive bundle and contracts
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/assignment/`, `packages/devkit-adaptive/tests/unit/features/assignment/`, `packages/devkit-adaptive/tests/integration/features/assignment/`, `packages/devkit-adaptive/tests/integration/bundles/`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/`, `packages/devkit-adaptive/README.md`, `docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md` (scope extension: the contract defining devkit adaptive assignment whose show and return verbs AC-07 and AC-08 change), `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/development/reference/adaptive.md`, `docs/operations/OPS-assignment-attention-routing.md` (scope extension: restates CAP-DLV-adaptive-assignments show and return reads that AC-07 and AC-08 remove), `docs/usecases/delivery/UC-advance-an-idea.md` (scope extension: restates the CAP-DLV-adaptive-assignments return and show steps that AC-07 and AC-08 fold into list and verify)
  - _Requirements: AC-07, AC-08, AC-09_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-adaptive packages/devkit-adaptive/tests/unit/features/assignment packages/devkit-adaptive/tests/integration_
- [x] [T-06] Record ADR-cli-leaf-pruning (planned) with its partial-supersession statements and the earlier ADRs' pointers
  - **_Boundary**: `docs/decisions/2026-12/20261210-cli-leaf-pruning.md`, `docs/decisions/2026-11/20261113-change-scoped-rule-notices.md`, `docs/decisions/2026-11/20261106-isolated-test-runs.md`, `docs/decisions/2026-11/20261110-adaptive-assignment-commands.md`
  - _Requirements: AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/decisions_

## Wave 2
- [x] [T-07] Remove the `devkit docs area` CLI, keep its use cases and the blockers provider, and update the area documents and decisions
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/src/devkit_docs/base/errors.py`, `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/src/devkit_docs/features/documents/services/blockers.py`, `packages/devkit-docs/src/devkit_docs/features/remarks/usecases/area.py`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/unit/features/evidence/`, `packages/devkit-docs/tests/e2e/features/evidence/`, `packages/devkit-docs/README.md`, `packages/devkit-spec/pyproject.toml`, `packages/devkit-spec/src/devkit_spec/features/scope/services/blockers.py`, `packages/devkit-viewer/tests/integration/features/browse/test_area.py`, `docs/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/capabilities/documents/CAP-DOCS-namespaces.md`, `docs/capabilities/documents/CAP-DOCS-volatile-remarks.md`, `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`, `docs/capabilities/documents/CAP-DOCS-document-model.md`, `docs/decisions/2026-12/20261210-cli-leaf-pruning.md`, `docs/decisions/2026-12/20261209-area-rollup.md`, `docs/decisions/2026-12/20261209-blockers-overlay.md`, `docs/decisions/2026-12/20261209-volatile-remark-store.md`, `docs/decisions/2026-12/20261209-viewer-area-status-data-path.md`, `docs/usecases/viewer/UC-read-area-status.md`, `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `packages/devkit-viewer/README.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md`, `justfile`, `docs/development/reference/viewer.md` (scope extension: restates the CAP-VIEW-repository-viewer area endpoint object that AC-04 redefines from the removed devkit docs area command)
  - _Requirements: AC-04, AC-10_
  - _Depends-On: T-04, T-06_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 9dbccdb756566d000508749df6564962b830d893_
  - _Exit-Check: uv run --frozen devkit rules check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `f66973c2f`; observed base `main` at `9dbccdb75`; tasks T-01, T-02, T-03, T-04, T-05, T-06.

1. Changes by file and task: T-01 deleted `rules/usecases/context.py` and `rules/repositories/read_sessions.py`, removed the `context` command, `print_read_context`, `excerpts` and the `RULE_READ_SESSION_*` notices, removed the read-context tests, dropped the `rules context` call from `tests/e2e/features/gate/test_notice_cli.py`, added an unknown-command test, retired rules 3-6 of `CAP-GOV-rules-engine` and edited `docs/development/reference/rules.md`. T-02 removed `checks_cmd`, `ListChecksUseCase` and `Registry.entries()`, two hints that named the command, its tests, and the command in `CAP-DLV-cli-and-output`, `CAP-DLV-workflow-definitions` and `docs/development/reference/workflow.md`. T-03 removed the `logs` command, the `ExecutionLogs` use case and the `tail`/`lines` record fields; the lifecycle e2e tests read the `log` evidence path from `status`/`wait`; `CAP-HARN-isolated-execution` and `docs/development/reference/exec.md` follow. T-04 added `refs --supersedes` (routing to `SupersessionDocumentsUseCase`, now paged per direction), removed `supersession_cmd`, ported its tests, moved the `adr-consolidation` playbook and its pin, and edited `CAP-DOCS-document-lookup`, `CAP-DOCS-document-model`, `CAP-HARN-command-mount`, `UC-find-the-right-documents` and the devkit-docs README. T-05 removed `show` and `return` with their use cases, made `verify --status` append the `returned` and `verified` events in one ledger write (`models/values.py` `apply`, `repositories/ledger.py` list append), updated tests, `delegation.md`, `current-context.md`, the README, `CAP-DLV-adaptive-assignments` (new rule **Return with verification**) and `docs/development/reference/adaptive.md`; the orchestrator repaired `OPS-assignment-attention-routing` and `UC-advance-an-idea` under T-05's recorded scope extensions. T-06 wrote `ADR-cli-leaf-pruning` with three partial-supersession statements and the pointers in `ADR-change-scoped-rule-notices`, `ADR-isolated-test-runs` and `ADR-adaptive-assignment-commands`. Sync output (orchestrator): `.devkit/installation.json`.
2. Plan deviations and reasons: AC-01 now says the hidden `phases` and `test` stay callable, because both were hidden at baseline and never listed in group help. T-05 dropped the `--final` fallback to the invoking repository, since verification needs the assignment worktree anyway. T-04 counts rule IDs by unchanged bold names, so contract markers stay stable.
3. Checks: `just lint-check` passed; `just check` passed (pyright 0 errors); `just test-affected --base 9dbccdb75` mode=full 7995 passed, 4 skipped; leaf exits passed (rules 516, workflow 585, isolated execution unit+e2e 71, devkit-docs documents 654, post-handoff guidance 4, devkit-adaptive 108); `devkit sync --check` OK; `git diff --check` clean; `devkit rules check` 1 error: `RULE-cli-contract` on `packages/devkit/README.md:79`, a denied path the sibling unit edits.
4. Remaining issues: `packages/devkit/README.md:79` still cites `devkit rules context` (denied, sibling-owned; `RULE-cli-contract` error until it lands). Stale lines in denied paths: `docs/architecture/ARCH-05-2-components.md:212` (`docs supersession`) and `:222` (`exec logs`), `justfile:64` comment (`checks`). Expected failures: none admitted.
5. Next-wave inputs: T-07 removes the `docs area` CLI; it needs Host authority for `packages/devkit-viewer/tests/integration/features/browse/test_area.py`, whose `_cli_json` invokes `devkit docs area` in two contract tests of `CAP-VIEW-repository-viewer`, and a decision on the `CAP-VIEW-repository-viewer`, `ARCH-05-1-containers`, `ARCH-05-2-components`, `CAP-DLV-proposal-planning` and viewer README lines that name the command. T-07 is held.

### Wave 2 / attempt 1 — held

Starting HEAD `af84ea7ff`; observed base `main` at `927a5b70b` (merged at `63649c0b7`); tasks T-07.

1. Changes by file and task: T-07 deleted `features/evidence/cli/area.py` and its registration, kept `AreaListUseCase`, `AreaRollupUseCase`, the blockers loader and the devkit-spec provider with use-case wording (`base/errors.py`, `evidence/models/errors.py`, `evidence/usecases/area.py`, `documents/services/blockers.py`, `remarks/usecases/area.py`, devkit-spec `scope/services/blockers.py` and the `pyproject.toml` comment), converted the evidence area tests to use-case calls with an unknown-command test, rewrote the two viewer area tests against `AreaRollupUseCase` and `AreaUnknownError`, and updated `CAP-DOCS-document-lookup`, `CAP-DOCS-namespaces`, `CAP-DOCS-volatile-remarks`, `CAP-DOCS-document-model`, `CAP-DOCS-contract-evidence`, `CAP-VIEW-repository-viewer`, `ARCH-05-1-containers`, `ARCH-05-2-components` (also dropping `docs supersession` and `exec logs`), `CAP-DLV-proposal-planning`, `CAP-DLV-proposal-acceptance` (shared-artifact wording), `UC-read-area-status`, `docs/development/reference/viewer.md`, both READMEs and the `justfile` comment. `ADR-cli-leaf-pruning` gained four partial-supersession statements with pointers in `ADR-area-rollup`, `ADR-blockers-overlay`, `ADR-volatile-remark-store` and `ADR-viewer-area-status-data-path`. Sync output: none from this wave; the post-merge sync wrote only ignored projections.
2. Plan deviations and reasons: tests that pinned CLI-only text (area sentinel lines, stderr substrings, `--strict` exits) now assert the use case's object, notice levels and raised codes; the area rules keep their bold names and describe a library call.
3. Checks: `just lint-check` passed; `just check` passed; `devkit sync --check` OK; T-07 exits passed (devkit-docs 1124, viewer `test_area.py` 14, devkit-spec `-k blockers` 8); `devkit rules check` 0 errors on the working tree; `just test-affected --base 9dbccdb75` mode=full: 2 failed, 7920 passed, 4 skipped. The failures, `packages/devkit/tests/integration/package/test_layering.py::test_namespace_and_feature_layout` and `packages/devkit-dist/tests/unit/architecture/test_layering.py::test_package_structure`, list the directories `features/maintenance_history` and `features/shared`, which hold only ignored `__pycache__` files left in this checkout after the merge removed their sources; Git tracks no file in either. Removing them was refused by the permission system.
4. Remaining issues: the two layering failures above, environment-only; they clear once the two ignored directories are removed, or on a fresh checkout. Expected failures: none admitted.
5. Next-wave inputs: none; this is the final declared wave. A green entry follows once the layering tests pass on this checkout.

### Wave 2 / attempt 2 — green

Starting HEAD `7c4a80731`; observed base `main` at `927a5b70b` (merged at `63649c0b7`); tasks T-07.

1. Changes by file and task: no source change since attempt 1. After attempt 1, review-01 removed `area` from the devkit-docs README command list and reconcile-check-01 fixed `OPS-assignment-attention-routing`, the adaptive-dev `current-context.md`, `ADR-cli-leaf-pruning` §5 and the `packages/devkit/README.md` exec line. The user removed the two ignored `__pycache__`-only directories (`features/maintenance_history`, `features/shared`) from this checkout. Sync output: none new; `.devkit/installation.json` from Wave 1 stands.
2. Plan deviations and reasons: none beyond attempt 1.
3. Checks: `just lint-check` passed; `just check` passed; `devkit sync --check` OK; `devkit rules check --ci --base 9dbccdb75` 0 errors; `just test-affected --base 9dbccdb75` mode=full 7922 passed, 4 skipped.
4. Remaining issues: viewer source and frontend comments outside the granted scope still name `devkit docs area` (listed in `reconcile.md`). Expected failures: none.
5. Next-wave inputs: none; final declared wave complete.

