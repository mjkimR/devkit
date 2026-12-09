---
id: TASKS-docs-drift-sweep
spec: SPEC-docs-drift-sweep
plan: PLAN-docs-drift-sweep
---

# Task Breakdown: `SPEC-docs-drift-sweep` Documentation drift cleanup from the code-sweep docs audit

## Wave 1
- [x] [T-01] Delivery capability fixes D1, D2, D3, X1, W1, W2, W3
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-cli-and-output.md`, `docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md`, `docs/capabilities/delivery/CAP-DLV-workflow-definitions.md`, `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [x] [T-02] Help strings, comments and docstrings D4, W4, U3, X2, X4, H5
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/assignment/cli/commands.py`, `packages/devkit-spec/src/devkit_spec/base/errors.py`, `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py`, `packages/devkit-dist/src/devkit_dist/cli.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py`, `packages/devkit/src/devkit_agt/features/generated/repositories/registry.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: just lint-check_
- [x] [T-03] Runtime, cross-cutting and glossary fixes A1, A2, A3, A4, A5, A11
  - **_Boundary**: `docs/architecture/ARCH-08-cross-cutting.md`, `docs/architecture/ARCH-06-runtime-view.md`, `docs/steering/glossary.md`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/architecture docs/steering_
- [x] [T-04] Container, component and command-plugin fixes A6, A7, A8, A9, A10 and the Q-A container edges
  - **_Boundary**: `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-05-3-command-plugins.md`
  - _Requirements: AC-02, AC-03, AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/architecture_
- [x] [T-05] Development guide and README fixes R1, R4, R5, R13, R14
  - **_Boundary**: `docs/development/ci-cd.md`, `docs/development/setup.md`, `README.md`, `docs/README.md`, `docs/development/reference/README.md`
  - _Requirements: AC-02, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/development README.md docs/README.md_
- [x] [T-06] Development reference fixes R2, R3, R6, R7, R8, K1, W2, X5
  - **_Boundary**: `docs/development/reference/shared.md`, `docs/development/reference/host.md`, `docs/development/reference/distribution.md`, `docs/development/reference/gate.md`, `docs/development/reference/workflow.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/development/reference_
- [x] [T-07] Package README and install guide fixes R9, R10, R11, R12, X3
  - **_Boundary**: `packages/devkit/README.md`, `packages/devkit-docs/README.md`, `packages/devkit-dist/README.md`, `guides/install/bundle-recommendations.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: git diff --check_
- [x] [T-08] Governance, document and traceability capability fixes G1, G2, G3, G4, G5, G6
  - **_Boundary**: `docs/capabilities/governance/CAP-GOV-spec-rules.md`, `docs/capabilities/governance/CAP-GOV-rules-engine.md`, `docs/capabilities/documents/CAP-DOCS-namespaces.md`, `docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md`
  - _Requirements: AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/governance docs/capabilities/documents docs/capabilities/traceability_
- [x] [T-09] Viewer dashboard vocabularies G8, G9 with tests, CAP-VIEW G7 and UX U2
  - **_Boundary**: `packages/devkit-viewer/frontend/src/features/dashboard/`, `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/ux/viewer/UX-browse-formal-documents.md`, `packages/devkit-viewer/src/devkit_viewer/static/`
  - _Requirements: AC-06, AC-07, AC-10_
  - _Depends-On: none_
  - _Exit-Check: just viewer test_
- [x] [T-10] Distribution, generated, host capability and use case fixes H1, H2, H3, H4, H5, H6, U1
  - **_Boundary**: `docs/capabilities/distribution/CAP-DIST-content-packages.md`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md`, `docs/capabilities/generated/CAP-GEN-tracked-artifacts.md`, `docs/capabilities/host/CAP-HOST-lifecycle-observation.md`, `docs/usecases/delivery/UC-import-third-party-agent-assets.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/distribution docs/capabilities/generated docs/capabilities/host docs/usecases_
- [x] [T-11] Gate, collaboration, compact and harness capability fixes K1, K2, K3, K4, K5, K6, K7
  - **_Boundary**: `docs/capabilities/gate/CAP-GATE-commit-gates.md`, `docs/capabilities/collaboration/CAP-COLL-shared-artifacts.md`, `docs/capabilities/compact/CAP-CMP-bounded-execution.md`, `docs/capabilities/harness/CAP-HARN-command-mount.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
  - _Requirements: AC-01, AC-02, AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/gate docs/capabilities/collaboration docs/capabilities/compact docs/capabilities/harness_
- [x] [T-12] Spec bundle asset fixes S1, S2, S3, S4, S5
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/post-handoff.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/playbooks/feedback-hygiene/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposals-catalog.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_moved_target_guidance.py -q_
- [x] [T-13] Devkit and adaptive bundle asset fixes B1, B3
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/guidance/adaptive-dev-pointer.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py` (scope extension: the bundle test pins the B3 pointer literal, updated to the configuration.development.approach key)
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: git diff --check_
- [x] [T-14] Viewer dependency Q-A, its decision record and the complete verification
  - **_Boundary**: `packages/devkit-viewer/pyproject.toml`, `uv.lock`, `docs/decisions/2026-12/20261209-viewer-without-harness-dependency.md`
  - _Requirements: AC-08, AC-09, AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv lock --check_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run --frozen devkit sync --check_
  - _Exit-Check: uv run --frozen devkit generated check_
  - _Exit-Check: uv run --frozen devkit rules check --ci --base 09c091a33_
  - _Exit-Check: just test-affected --base 09c091a33_
  - _Exit-Check: just test-dist_
  - _Exit-Check: just rules-test_
  - _Exit-Check: just viewer install && just viewer lint && just viewer check && just viewer test && just viewer build_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD 9a1da8914; observed base 09c091a33; tasks T-01 to T-14.

1. Changes by file and task: T-01 the five delivery capabilities; T-02 the six help-string, comment and docstring
   modules; T-03 `ARCH-08-cross-cutting`, `ARCH-06-runtime-view` and the glossary; T-04 `ARCH-05-1-containers`,
   `ARCH-05-2-components` and `ARCH-05-3-command-plugins`; T-05 ci-cd, setup, both READMEs and the reference index;
   T-06 the shared, host, distribution, gate and workflow references; T-07 the devkit, devkit-docs and devkit-dist
   READMEs and the bundle recommendations guide; T-08 the governance, namespaces and code-entrypoints capabilities;
   T-09 the dashboard sources and tests, `CAP-VIEW-repository-viewer` and `UX-browse-formal-documents`, plus the
   orchestrator's regenerated `packages/devkit-viewer/src/devkit_viewer/static/`; T-10 the distribution, generated and
   host capabilities and the import use case; T-11 the gate, collaboration, compact and harness capabilities; T-12 the
   six spec bundle sources; T-13 the devkit and adaptive bundle sources and the scope-extension test
   `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`; T-14 the viewer pyproject, `uv.lock`
   and the new decision. Orchestrator sync output: `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: the new decision carries no `supersedes`, because `ADR-repository-viewer` is already
   wholly superseded and no in-force clause states the dependency; the viewer page build was regenerated because the
   committed build is a tracked generated artifact of the dashboard sources; the T-13 test was formatted by the
   orchestrator.
3. Checks run and results: `just lint-check` 0; `just check` 0; `uv lock --check` 0; `devkit sync --check` 0;
   `devkit rules check` 0 and `--ci --base 09c091a33` 0 (errors=0 warnings=0); the frontend check chain 0 (230 tests);
   `just test-affected --base 09c091a33` 0 (mode=full, 7891 passed, 4 skipped); `just test-dist` 0 (1406 passed);
   `just rules-test` 0 (26 rules); every leaf exit check passed. `devkit generated check` reads the committed HEAD and
   reported the uncommitted receipt stale; it reruns on this commit.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: none; this is the final declared wave. Review and reconciliation follow.
