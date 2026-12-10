---
id: TASKS-adaptive-orchestration-kernel
spec: SPEC-adaptive-orchestration-kernel
plan: PLAN-adaptive-orchestration-kernel
---

# Task Breakdown: `SPEC-adaptive-orchestration-kernel` Recast adaptive-dev as a thin orchestration kernel

Each command group's tests invoke its own click group, so `cli.py` mounts follow the feature that owns them. The
orchestrator edits `.devkit/architecture.toml` (a reserved path) after each wave's leaves return, to the features,
edges and public modules of `PLAN-adaptive-orchestration-kernel` section 1, and records it in the wave handoff.
`tests/e2e/smoke.sh` keeps calling the removed assignment command from wave 2 until T-11 updates it; it is not part of
the between-wave tier. Waves 2 and 3 were merged before wave 2's first record: removing the assignment command breaks
CLI citations in the bundle text and documents that only the rewrite tasks repair, so no wave order kept
`devkit rules check` passing between them. T-07 to T-10 start after T-04 to T-06 have returned.

## Wave 1

- [x] [T-01] Extensions feature, kernel advisory codes and the fixture domain bundle, with tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/extensions/`, `packages/devkit-adaptive/src/devkit_adaptive/base/errors.py`, `packages/devkit-adaptive/src/devkit_adaptive/cli.py`, `packages/devkit-adaptive/tests/unit/features/extensions/`, `packages/devkit-adaptive/tests/integration/features/extensions/`, `packages/devkit-adaptive/tests/support/fixture_domain/`
  - _Requirements: AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/unit/features/extensions packages/devkit-adaptive/tests/integration/features/extensions_
- [x] [T-02] devkit-docs entrypoint owner use case shared with `docs list --file`, with its capability rule
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/owners.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/browse.py`, `packages/devkit-docs/tests/integration/features/documents/test_owners.py`, `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: just test docs packages/devkit-docs/tests/integration/features/documents_
- [x] [T-03] Planned kernel capability, extension datasheet and extension use case
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md`, `docs/designs/delivery/DESIGN-adaptive-extension-schema/`, `docs/usecases/delivery/UC-extend-adaptive-development.md`
  - _Requirements: AC-20_
  - _Depends-On: none_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/integration/package/test_documented_codes.py_

## Wave 2

- [x] [T-04] Trim the assignment feature into the ledger-free boundary feature
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/assignment/`, `packages/devkit-adaptive/src/devkit_adaptive/features/boundary/`, `packages/devkit-adaptive/src/devkit_adaptive/features/__init__.py` (scope extension: its package docstring names the removed assignment feature), `packages/devkit-adaptive/src/devkit_adaptive/base/errors.py`, `packages/devkit-adaptive/src/devkit_adaptive/cli.py`, `packages/devkit-adaptive/tests/unit/features/assignment/`, `packages/devkit-adaptive/tests/unit/features/boundary/`, `packages/devkit-adaptive/tests/integration/features/assignment/`, `packages/devkit-adaptive/tests/integration/features/boundary/`
  - _Requirements: AC-10, AC-11, AC-12, AC-13, AC-15_
  - _Depends-On: T-01_
  - _Expected-Red: `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py::test_installed_adaptive_dev_without_spec` until T-11_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/unit/features/boundary packages/devkit-adaptive/tests/integration/features/boundary_
- [x] [T-05] Current-context check feature
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/context/`, `packages/devkit-adaptive/tests/unit/features/context/`, `packages/devkit-adaptive/tests/integration/features/context/`
  - _Requirements: AC-14, AC-15_
  - _Depends-On: T-01_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/integration/features/context_
- [x] [T-06] Retire the assignment capability and attention routing, and rewrite the command reference
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md`, `docs/_archive/capabilities/delivery/CAP-DLV-adaptive-assignments.md`, `docs/operations/OPS-assignment-attention-routing.md`, `docs/_archive/operations/OPS-assignment-attention-routing.md`, `docs/development/reference/adaptive.md`, `docs/development/reference/README.md` (scope extension: its index line restates the removed devkit adaptive assignment command group)
  - _Requirements: AC-20_
  - _Depends-On: T-03_
  - _Exit-Check: uv run devkit rules check docs/development/reference/adaptive.md docs/_archive/capabilities/delivery/CAP-DLV-adaptive-assignments.md docs/_archive/operations/OPS-assignment-attention-routing.md_

- [x] [T-07] Plan feature (the `plan` and `context` mounts land in T-04's `cli.py`)
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/plan/`, `packages/devkit-adaptive/tests/unit/features/plan/`, `packages/devkit-adaptive/tests/integration/features/plan/`, `packages/devkit-adaptive/tests/integration/package/test_runtime.py`
  - _Requirements: AC-02, AC-07, AC-08, AC-09_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/unit/features/plan packages/devkit-adaptive/tests/integration/features/plan packages/devkit-adaptive/tests/integration/package_
- [x] [T-08] Kernel bundle rewrite with guidance and kernel-asset tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`, `packages/devkit-adaptive/tests/integration/bundles/`, `packages/devkit-adaptive/tests/support/adaptive_behavior_scorer.py`, `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py`, `tools/devkit-dev/tests/integration/test_bundle_citations.py`
  - _Requirements: AC-01, AC-02, AC-17, AC-18_
  - _Depends-On: T-01_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/integration/bundles_
- [x] [T-09] Rewrite the adaptive development capability and its use cases
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/usecases/delivery/UC-advance-an-idea.md`, `docs/usecases/delivery/UC-extend-adaptive-development.md`, `docs/usecases/delivery/UC-import-third-party-agent-assets.md`, `docs/_archive/usecases/delivery/UC-import-third-party-agent-assets.md`, `docs/steering/glossary.md`
  - _Requirements: AC-17, AC-20_
  - _Depends-On: T-03_
  - _Exit-Check: uv run devkit rules check docs/capabilities/delivery docs/usecases/delivery docs/steering/glossary.md_
- [x] [T-10] Architecture, decisions and derived references
  - **_Boundary**: `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-05-3-command-plugins.md`, `docs/architecture/ARCH-07-deployment.md`, `docs/architecture/ARCH-08-1-agent-output.md`, `docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md`, `docs/decisions/2026-11/20261102-adaptive-development-and-research.md`, `docs/decisions/2026-11/20261106-skill-local-swarm-roles.md`, `docs/decisions/2026-11/20261106-worktree-isolated-parallel-workers.md`, `docs/decisions/2026-11/20261110-adaptive-assignment-commands.md`, `docs/decisions/2026-11/20261110-adaptive-assignment-ledger-storage.md`, `docs/decisions/2026-11/20261110-adaptive-dev-distribution.md`, `docs/decisions/2026-11/20261110-adaptive-requires-document-system.md`, `docs/decisions/2026-11/20261110-reject-adaptive-lifecycle-hooks.md`, `docs/decisions/2026-11/20261113-coordinator-led-adaptive-delegation.md`, `docs/decisions/2026-12/20261210-cli-leaf-pruning.md`, `docs/decisions/2026-12/20261210-adaptive-kernel-recast.md`, `docs/decisions/2026-12/20261210-adaptive-extension-points.md`, `docs/decisions/2026-12/20261210-adaptive-check-tiers.md`, `README.md`, `packages/devkit-adaptive/README.md`, `guides/INSTALL_GUIDE.md`, `guides/install/bundle-recommendations.md`, `guides/install/adaptive-dev-sdd-adoption.md`
  - _Requirements: AC-20_
  - _Depends-On: T-03_
  - _Exit-Check: uv run devkit rules check docs/architecture docs/decisions docs/capabilities/advisory README.md guides packages/devkit-adaptive/README.md_

## Wave 3

- [x] [T-11] Installed-consumer e2e over the fixture domain bundle, fixture coverage test and smoke wiring
  - **_Boundary**: `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`, `packages/devkit-adaptive/tests/integration/package/test_fixture_coverage.py`, `tests/e2e/smoke.sh`
  - _Requirements: AC-02, AC-19_
  - _Depends-On: T-07, T-08_
  - _Exit-Check: just test-e2e adaptive_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/integration/package_
  - _Exit-Check: just smoke_
- [x] [T-12] Activate the kernel documents and run the complete verification
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md`, `docs/designs/delivery/DESIGN-adaptive-extension-schema/`, `docs/usecases/delivery/UC-extend-adaptive-development.md`
  - _Requirements: AC-15, AC-20_
  - _Depends-On: T-07, T-09, T-10_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run devkit sync --check_
  - _Exit-Check: git diff --check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `917cb03bd`; observed base `917cb03bd`; tasks T-01, T-02, T-03.

1. Changes by file and task: T-01 `packages/devkit-adaptive/src/devkit_adaptive/features/extensions/` (new feature), `base/errors.py` (ten kernel codes added, assignment codes kept), `cli.py` (mounts `extensions`), `tests/unit/features/extensions/`, `tests/integration/features/extensions/`, `tests/support/fixture_domain/` (in-repo content package; bundle source `src/fixture_domain/bundle`). T-02 `packages/devkit-docs/src/devkit_docs/features/documents/usecases/owners.py` (new), `usecases/browse.py`, `packages/devkit-docs/tests/integration/features/documents/test_owners.py`, `docs/capabilities/documents/CAP-DOCS-document-lookup.md` (rule **Entrypoint owner query**). T-03 `docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md`, `docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md`, `docs/usecases/delivery/UC-extend-adaptive-development.md` (all `status: planned`). Orchestrator: `.devkit/architecture.toml` (feature `extensions`, edge to `devkit_dist.features.project`, public modules `devkit_adaptive.features.extensions.usecases.resolve` and `devkit_docs.features.documents.usecases.owners`); fix texts in `base/errors.py` now name commands through `devkit_command` and carry no placeholder (`test_agent_output_contract.py`). No sync output.
2. Plan deviations and reasons: `list --file` shares the owner predicate and `list_order` from the use case module rather than calling the whole use case (circular import avoided; same rule). Extension prefixes are normalized without a trailing `/`; a disabled role also leaves gate role lists; disabling a kernel role is invalid; a duplicate gate name or a kernel role ID reused is a conflict; `plan --base` keys its file `batch-<full base commit>`.
3. Checks: `just lint-check` pass; `just check` pass; `just test-affected --base 917cb03bd` 8029 passed, 4 skipped (after the fix-text repair; the first run failed two agent-output contract tests, repaired); `uv run devkit rules check` pass; `uv run devkit sync --check` pass; `git diff --check` pass. Task exits are inside the affected selection. No e2e file changed.
4. Remaining issues: none carried. T-01's scratch copy under the ignored `tmp/T-01/` stays until worktree removal.
5. Next-wave inputs: T-04 and T-05 call `ResolveExtensionsUseCase().execute(root, bundle=None)` (raises `ExtensionsRefused` with findings); T-06 points retired documents to `CAP-DLV-adaptive-kernel` rule IDs. Disposition: release wave 2.

### Wave 2 / attempt 1 — green

Starting HEAD `75b71d222`; observed base `75b71d222`; tasks T-04, T-05, T-06, T-07, T-08, T-09, T-10.

1. Changes by file and task: T-04 removes `packages/devkit-adaptive/src/devkit_adaptive/features/assignment/` and its tests, adds `features/boundary/` (snapshot, audit, clear; ledger-free) with `tests/unit/features/boundary/` and `tests/integration/features/boundary/`, edits `base/errors.py`, `cli.py` (mounts `boundary`, `context`, `plan`) and `features/__init__.py` (scope extension). T-05 adds `features/context/` and its tests. T-06 archives `CAP-DLV-adaptive-assignments` and `OPS-assignment-attention-routing` under `docs/_archive/` and rewrites `docs/development/reference/adaptive.md` and the `docs/development/reference/README.md` index line (scope extension). T-07 adds `features/plan/` and its tests and updates `tests/integration/package/test_runtime.py`. T-08 rewrites the `adaptive_dev` bundle (`bundle.toml`, `AGENTS.md`, the `adaptive-dev` skill and references, `roles/` kernel role files, `templates/current-context.md`) and deletes `subagents/`, `playbooks/`, `skills/adaptive-import/`, `skills/adaptive-dev/roles/` and `skills/adaptive-dev/references/orchestration.md` (the deletion was staged by the user after the permission refusal of worker-01 and lands in this commit), with `tests/integration/bundles/` updates. T-09 rewrites `CAP-DLV-adaptive-development`, `UC-advance-an-idea`, `UC-extend-adaptive-development`, archives `UC-import-third-party-agent-assets` and edits `docs/steering/glossary.md`. T-10 edits the listed architecture documents, decisions, `README.md`, guides and the package README. Orchestrator: `.devkit/architecture.toml` (features `boundary`, `context`, `plan`, their edges and public modules). No sync output.
2. Plan deviations and reasons: waves 2 and 3 were merged (preamble). The held state of worker-01 came from the refused deletion only; no source changed after it besides the staged deletion. Correction of worker-01's record: its `--tried` text says the emergency commit `299d41f63` skipped the commit gate's rules check with `--no-verify`; that is false, the commit passed the normal gate.
3. Checks: `just lint-check` pass; `just check` pass (exit 0); `just test-affected` (no argument; automatic `mode=full` fallback) 8164 passed, 4 skipped; `uv run devkit rules check` pass (0 errors); `uv run devkit sync --check` pass; `git diff --check` and `git diff --cached --check` pass. Task exits are inside the full selection and the full rules check. E2E not run between waves: the only e2e file in scope is the carried expected failure below.
4. Remaining issues: carried expected failures, cleared by T-11: `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py::test_installed_adaptive_dev_without_spec` (declared on T-04) and `tests/e2e/smoke.sh:317` calling `devkit adaptive assignment list` (declared in the preamble).
5. Next-wave inputs: T-11 runs every kernel command group (`boundary`, `context`, `extensions`, `plan`) against `tests/support/fixture_domain/`; T-12 activates the kernel documents and records the resolver decisions already in code (duplicate gate name and reused kernel role ID are conflicts; a disabled role leaves gate role lists; disabling a kernel role is invalid). Disposition: release wave 3.

### Wave 3 / attempt 1 — green

Starting HEAD `9010501f0`; observed base `9010501f0`; tasks T-11, T-12.

1. Changes by file and task: T-11 rewrites `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py` (installation test kept as `test_installed_adaptive_dev_without_spec`; new `test_kernel_commands_over_fixture_domain` runs every `devkit adaptive` leaf command against the installed fixture domain bundle with a project `[tool.devkit-adaptive]` table and asserts HEAD, index and status unchanged per call), adds `packages/devkit-adaptive/tests/integration/package/test_fixture_coverage.py` (schema 1 fields from the parser key tables against the fixture extension plus the e2e project table; leaf commands and tiers from the e2e call sites against the click registry) and replaces `tests/e2e/smoke.sh:317` with `devkit adaptive boundary list`. T-12 activates `CAP-DLV-adaptive-kernel`, `DESIGN-adaptive-extension-schema` and `UC-extend-adaptive-development` (`status: active`), aligns their statements with the code and writes the resolver decisions: a duplicate gate name and a reused kernel role ID are `ADAPTIVE_EXTENSION_CONFLICT`, a disabled role also leaves gate role lists, disabling a kernel role is `ADAPTIVE_EXTENSION_INVALID`. No sync output; no architecture change.
2. Plan deviations and reasons: the design's `entrypoints` gain `features/plan/` (it documents the plan changed-path file). The AC-15 state comparison in the e2e test excludes ignored files (`plan --tier batch` refreshes the ignored document index cache; AC-15 names tracked files, index and status).
3. Checks: `just lint-check` pass; `just check` pass; `just test-affected` (automatic `mode=full`) 8168 passed, 4 skipped; `just test-e2e adaptive` 4 passed; `just test adaptive packages/devkit-adaptive/tests/integration/package` 8 passed (leaf); `uv run devkit rules check` pass; `uv run devkit sync --check` pass; `git diff --check` pass. `just smoke` fails before the edited line, at the foundation-only consumer stage (`pytest -c packages/devkit-core/pyproject.toml` with `--strict-markers` reports `'contract' not found in markers`): `packages/devkit-core` and `packages/devkit-advisory` are unchanged from `main`, so the failure is pre-existing and outside this unit; the replaced line was probed (`boundary list` on a fresh repository with no commits exits 0).
4. Remaining issues: both carried expected failures cleared (`test_installed_adaptive_dev_without_spec` passes; `smoke.sh:317` no longer calls a removed command). Pre-existing smoke failure above reported to the Host.
5. Next-wave inputs: none; final wave. Disposition: review and reconcile.

### Wave 3 / attempt 2 — green

Starting HEAD `e562f4d87`; observed base `e562f4d87`; tasks T-11, T-12 (review and reconcile fixes on the final tree).

1. Changes by file and task: review-01/02 fixes in `packages/devkit-docs/src/devkit_docs/features/documents/usecases/{browse,owners}.py` and `test_owners.py` (T-02: `list --file` selects owners through `EntrypointOwnersUseCase.select`); `features/context/` and tests (T-05: hexadecimal `Source:`); `features/boundary/` and tests (T-04: literal symlink scopes, root alias for absolute scopes, ASCII record encoding, misnamed-record fix, preservation helper); `features/plan/` and tests (T-07: deleted documents, non-descendant warning); `tests/integration/features/extensions/test_bundle_mode.py` (T-01: directory under `--bundle`); bundle references `delegation.md`, `extensions.md`, `current-context.md` (T-08); documents `CAP-DLV-adaptive-kernel`, `DESIGN-adaptive-extension-schema`, `UC-extend-adaptive-development` (T-12), `CAP-DLV-adaptive-development`, `UC-advance-an-idea` (T-09), `docs/development/reference/adaptive.md` (T-06), `ARCH-05-2-components`, `ADR-adaptive-dev-distribution` (T-10); unit records. `devkit sync` wrote no tracked output.
2. Plan deviations and reasons: none beyond attempt 1.
3. Checks on `cd36121cd`: `just lint-check` pass; `just check` pass; `just test-affected` (automatic `mode=full`) 8191 passed, 4 skipped; `just test-e2e adaptive` 4 passed; `uv run devkit rules check` pass; `uv run devkit sync --check` pass; `git diff --check` pass. `just smoke` not rerun: it stops at the pre-existing foundation-only stage (`FB-smoke-foundation-stage-contract-marker`).
4. Remaining issues: no expected failure carried. `FB-builder-role-example-after-kernel-recast` and `FB-smoke-foundation-stage-contract-marker` are open for the Host.
5. Next-wave inputs: none; final wave. Disposition: final change report.
