---
id: TASKS-docs-drift-sweep
spec: SPEC-docs-drift-sweep
plan: PLAN-docs-drift-sweep
---

# Task Breakdown: `SPEC-docs-drift-sweep` Documentation drift cleanup from the code-sweep docs audit

## Wave 1
- [ ] [T-01] Delivery capability fixes D1, D2, D3, X1, W1, W2, W3
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-cli-and-output.md`, `docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md`, `docs/capabilities/delivery/CAP-DLV-workflow-definitions.md`, `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [ ] [T-02] Help strings, comments and docstrings D4, W4, U3, X2, X4, H5
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/features/assignment/cli/commands.py`, `packages/devkit-spec/src/devkit_spec/base/errors.py`, `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py`, `packages/devkit-dist/src/devkit_dist/cli.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py`, `packages/devkit/src/devkit_agt/features/generated/repositories/registry.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: just lint-check_
- [ ] [T-03] Runtime, cross-cutting and glossary fixes A1, A2, A3, A4, A5, A11
  - **_Boundary**: `docs/architecture/ARCH-08-cross-cutting.md`, `docs/architecture/ARCH-06-runtime-view.md`, `docs/steering/glossary.md`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/architecture docs/steering_
- [ ] [T-04] Container, component and command-plugin fixes A6, A7, A8, A9, A10 and the Q-A container edges
  - **_Boundary**: `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-05-3-command-plugins.md`
  - _Requirements: AC-02, AC-03, AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/architecture_
- [ ] [T-05] Development guide and README fixes R1, R4, R5, R13, R14
  - **_Boundary**: `docs/development/ci-cd.md`, `docs/development/setup.md`, `README.md`, `docs/README.md`, `docs/development/reference/README.md`
  - _Requirements: AC-02, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/development README.md docs/README.md_
- [ ] [T-06] Development reference fixes R2, R3, R6, R7, R8, K1, W2, X5
  - **_Boundary**: `docs/development/reference/shared.md`, `docs/development/reference/host.md`, `docs/development/reference/distribution.md`, `docs/development/reference/gate.md`, `docs/development/reference/workflow.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/development/reference_
- [ ] [T-07] Package README and install guide fixes R9, R10, R11, R12, X3
  - **_Boundary**: `packages/devkit/README.md`, `packages/devkit-docs/README.md`, `packages/devkit-dist/README.md`, `guides/install/bundle-recommendations.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: git diff --check_
- [ ] [T-08] Governance, document and traceability capability fixes G1, G2, G3, G4, G5, G6
  - **_Boundary**: `docs/capabilities/governance/CAP-GOV-spec-rules.md`, `docs/capabilities/governance/CAP-GOV-rules-engine.md`, `docs/capabilities/documents/CAP-DOCS-namespaces.md`, `docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md`
  - _Requirements: AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/governance docs/capabilities/documents docs/capabilities/traceability_
- [ ] [T-09] Viewer dashboard vocabularies G8, G9 with tests, CAP-VIEW G7 and UX U2
  - **_Boundary**: `packages/devkit-viewer/frontend/src/features/dashboard/`, `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/ux/viewer/UX-browse-formal-documents.md`, `packages/devkit-viewer/src/devkit_viewer/static/`
  - _Requirements: AC-06, AC-07, AC-10_
  - _Depends-On: none_
  - _Exit-Check: just viewer test_
- [ ] [T-10] Distribution, generated, host capability and use case fixes H1, H2, H3, H4, H5, H6, U1
  - **_Boundary**: `docs/capabilities/distribution/CAP-DIST-content-packages.md`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md`, `docs/capabilities/generated/CAP-GEN-tracked-artifacts.md`, `docs/capabilities/host/CAP-HOST-lifecycle-observation.md`, `docs/usecases/delivery/UC-import-third-party-agent-assets.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/distribution docs/capabilities/generated docs/capabilities/host docs/usecases_
- [ ] [T-11] Gate, collaboration, compact and harness capability fixes K1, K2, K3, K4, K5, K6, K7
  - **_Boundary**: `docs/capabilities/gate/CAP-GATE-commit-gates.md`, `docs/capabilities/collaboration/CAP-COLL-shared-artifacts.md`, `docs/capabilities/compact/CAP-CMP-bounded-execution.md`, `docs/capabilities/harness/CAP-HARN-command-mount.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
  - _Requirements: AC-01, AC-02, AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/gate docs/capabilities/collaboration docs/capabilities/compact docs/capabilities/harness_
- [ ] [T-12] Spec bundle asset fixes S1, S2, S3, S4, S5
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/post-handoff.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/playbooks/feedback-hygiene/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposals-catalog.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_moved_target_guidance.py -q_
- [ ] [T-13] Devkit and adaptive bundle asset fixes B1, B3
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/guidance/adaptive-dev-pointer.md`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: git diff --check_
- [ ] [T-14] Viewer dependency Q-A, its decision record and the complete verification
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
