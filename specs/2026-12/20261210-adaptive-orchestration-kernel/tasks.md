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
the between-wave tier.

## Wave 1

- [ ] [T-01] Extensions feature, kernel advisory codes and the fixture domain bundle, with tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/extensions/`, `packages/devkit-adaptive/src/devkit_adaptive/base/errors.py`, `packages/devkit-adaptive/src/devkit_adaptive/cli.py`, `packages/devkit-adaptive/tests/unit/features/extensions/`, `packages/devkit-adaptive/tests/integration/features/extensions/`, `packages/devkit-adaptive/tests/support/fixture_domain/`
  - _Requirements: AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/unit/features/extensions packages/devkit-adaptive/tests/integration/features/extensions_
- [ ] [T-02] devkit-docs entrypoint owner use case shared with `docs list --file`, with its capability rule
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/owners.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/browse.py`, `packages/devkit-docs/tests/integration/features/documents/test_owners.py`, `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: just test docs packages/devkit-docs/tests/integration/features/documents_
- [ ] [T-03] Planned kernel capability, extension datasheet and extension use case
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md`, `docs/designs/delivery/DESIGN-adaptive-extension-schema/`, `docs/usecases/delivery/UC-extend-adaptive-development.md`
  - _Requirements: AC-20_
  - _Depends-On: none_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/integration/package/test_documented_codes.py_

## Wave 2

- [ ] [T-04] Trim the assignment feature into the ledger-free boundary feature
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/assignment/`, `packages/devkit-adaptive/src/devkit_adaptive/features/boundary/`, `packages/devkit-adaptive/src/devkit_adaptive/base/errors.py`, `packages/devkit-adaptive/src/devkit_adaptive/cli.py`, `packages/devkit-adaptive/tests/unit/features/assignment/`, `packages/devkit-adaptive/tests/unit/features/boundary/`, `packages/devkit-adaptive/tests/integration/features/assignment/`, `packages/devkit-adaptive/tests/integration/features/boundary/`
  - _Requirements: AC-10, AC-11, AC-12, AC-13, AC-15_
  - _Depends-On: T-01_
  - _Expected-Red: `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py::test_installed_adaptive_dev_without_spec` until T-11_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/unit/features/boundary packages/devkit-adaptive/tests/integration/features/boundary_
- [ ] [T-05] Current-context check feature
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/context/`, `packages/devkit-adaptive/tests/unit/features/context/`, `packages/devkit-adaptive/tests/integration/features/context/`
  - _Requirements: AC-14, AC-15_
  - _Depends-On: T-01_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/integration/features/context_
- [ ] [T-06] Retire the assignment capability and attention routing, and rewrite the command reference
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md`, `docs/_archive/capabilities/delivery/CAP-DLV-adaptive-assignments.md`, `docs/operations/OPS-assignment-attention-routing.md`, `docs/_archive/operations/OPS-assignment-attention-routing.md`, `docs/development/reference/adaptive.md`, `docs/development/reference/README.md` (scope extension: its index line restates the removed devkit adaptive assignment command group)
  - _Requirements: AC-20_
  - _Depends-On: T-03_
  - _Exit-Check: uv run devkit rules check docs/development/reference/adaptive.md docs/_archive/capabilities/delivery/CAP-DLV-adaptive-assignments.md docs/_archive/operations/OPS-assignment-attention-routing.md_

## Wave 3

- [ ] [T-07] Plan feature and the final command mounts
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/plan/`, `packages/devkit-adaptive/src/devkit_adaptive/cli.py`, `packages/devkit-adaptive/tests/unit/features/plan/`, `packages/devkit-adaptive/tests/integration/features/plan/`, `packages/devkit-adaptive/tests/integration/package/test_runtime.py`
  - _Requirements: AC-02, AC-07, AC-08, AC-09_
  - _Depends-On: T-02, T-04, T-05_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/unit/features/plan packages/devkit-adaptive/tests/integration/features/plan packages/devkit-adaptive/tests/integration/package_
- [ ] [T-08] Kernel bundle rewrite with guidance and kernel-asset tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`, `packages/devkit-adaptive/tests/integration/bundles/`, `packages/devkit-adaptive/tests/support/adaptive_behavior_scorer.py`, `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_formal_document_lifecycle_scenarios.py`, `tools/devkit-dev/tests/integration/test_bundle_citations.py`
  - _Requirements: AC-01, AC-02, AC-17, AC-18_
  - _Depends-On: T-04, T-05_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/integration/bundles_
- [ ] [T-09] Rewrite the adaptive development capability and its use cases
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/usecases/delivery/UC-advance-an-idea.md`, `docs/usecases/delivery/UC-extend-adaptive-development.md`, `docs/usecases/delivery/UC-import-third-party-agent-assets.md`, `docs/_archive/usecases/delivery/UC-import-third-party-agent-assets.md`, `docs/steering/glossary.md`
  - _Requirements: AC-17, AC-20_
  - _Depends-On: T-03, T-06_
  - _Exit-Check: uv run devkit rules check docs/capabilities/delivery docs/usecases/delivery docs/steering/glossary.md_
- [ ] [T-10] Architecture, decisions and derived references
  - **_Boundary**: `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-05-3-command-plugins.md`, `docs/architecture/ARCH-07-deployment.md`, `docs/architecture/ARCH-08-1-agent-output.md`, `docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md`, `docs/decisions/2026-11/20261102-adaptive-development-and-research.md`, `docs/decisions/2026-11/20261106-skill-local-swarm-roles.md`, `docs/decisions/2026-11/20261106-worktree-isolated-parallel-workers.md`, `docs/decisions/2026-11/20261110-adaptive-assignment-commands.md`, `docs/decisions/2026-11/20261110-adaptive-assignment-ledger-storage.md`, `docs/decisions/2026-11/20261110-adaptive-dev-distribution.md`, `docs/decisions/2026-11/20261110-adaptive-requires-document-system.md`, `docs/decisions/2026-11/20261110-reject-adaptive-lifecycle-hooks.md`, `docs/decisions/2026-11/20261113-coordinator-led-adaptive-delegation.md`, `docs/decisions/2026-12/20261210-cli-leaf-pruning.md`, `docs/decisions/2026-12/20261210-adaptive-kernel-recast.md`, `docs/decisions/2026-12/20261210-adaptive-extension-points.md`, `docs/decisions/2026-12/20261210-adaptive-check-tiers.md`, `README.md`, `packages/devkit-adaptive/README.md`, `guides/INSTALL_GUIDE.md`, `guides/install/bundle-recommendations.md`, `guides/install/adaptive-dev-sdd-adoption.md`
  - _Requirements: AC-20_
  - _Depends-On: T-03, T-06_
  - _Exit-Check: uv run devkit rules check docs/architecture docs/decisions docs/capabilities/advisory README.md guides packages/devkit-adaptive/README.md_

## Wave 4

- [ ] [T-11] Installed-consumer e2e over the fixture domain bundle, fixture coverage test and smoke wiring
  - **_Boundary**: `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`, `packages/devkit-adaptive/tests/integration/package/test_fixture_coverage.py`, `tests/e2e/smoke.sh`
  - _Requirements: AC-02, AC-19_
  - _Depends-On: T-07, T-08_
  - _Exit-Check: just test-e2e adaptive_
  - _Exit-Check: just test adaptive packages/devkit-adaptive/tests/integration/package_
  - _Exit-Check: just smoke_
- [ ] [T-12] Activate the kernel documents and run the complete verification
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md`, `docs/designs/delivery/DESIGN-adaptive-extension-schema/`, `docs/usecases/delivery/UC-extend-adaptive-development.md`
  - _Requirements: AC-15, AC-20_
  - _Depends-On: T-07, T-09, T-10_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run devkit sync --check_
  - _Exit-Check: git diff --check_
