---
id: TASKS-docs-compress-sweep
spec: SPEC-docs-compress-sweep
plan: PLAN-docs-compress-sweep
---

# Task Breakdown: `SPEC-docs-compress-sweep` Documentation compression and split from the code-sweep docs audit

Finding IDs refer to `materials/findings.md`; each finding is applied with its verifier guard.

## Wave 1

- [ ] [T-01] Adaptive bundle: C1 (with `role-overlay.md`), C2, C3, C4
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/playbooks/agent-asset-conversion/SKILL.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/playbooks/agent-asset-conversion/references/role-overlay.md`
  - _Requirements: AC-01, AC-02, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-adaptive/tests/integration/bundles -q_
- [ ] [T-02] Authoring rule guide and lost labels outside capabilities: C6, the `ARCH-08-2-resource-taxonomy` and `gate.md` labels (the root `AGENTS.md` DB17 and DB18 edits are orchestrator-owned: `AGENTS.md` is a reserved sync output)
  - **_Boundary**: `packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/skill_document_size/guide.md`, `docs/architecture/ARCH-08-2-resource-taxonomy.md`, `docs/development/reference/gate.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/architecture/ARCH-08-2-resource-taxonomy.md docs/development/reference/gate.md_
- [ ] [T-03] App UI/UX design guidance: K1, K2, K3
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/README.md`, `packages/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/skills/app-uiux-improve/SKILL.md`, `packages/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/skills/app-uiux-improve/references/design-guidance.md`, `packages/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py -q_
- [ ] [T-04] Deep research and maintenance catalog assets: K6, K7, K8
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/deep-research/`, `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/test-management/references/`, `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/review-refactor/references/applying.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles -q_
- [ ] [T-05] Spec workflows and "01 §" source docstrings: P1a, P1b, P3
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-session-feature.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md`, `packages/devkit-spec/src/devkit_spec/base/branches.py`, `packages/devkit-spec/src/devkit_spec/features/policy/repositories/branches.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/planning.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/backlog.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-spec/src/devkit_spec/features/governance/usecases/hygiene.py`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [ ] [T-06] Spec constitution, development worker and `spec` skill: P5, P6, S1, S7
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-plan/SKILL.md`
  - _Requirements: AC-02, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [ ] [T-07] Spec delegation, dispatch, backfill and screens references: S2, S3, S4, S5, S6
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/git-operator-dispatch.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-entrypoints/references/backfill.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-specify/references/screens.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [ ] [T-08] Docs bundle instructions, templates and summary rule guide: DB3 (option B), DB4, DB7, DB8, DB9, DB11
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/guide.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration -q_
- [ ] [T-09] Docs bundle seed: DB1, DB2, DB12, DB13, DB15
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/docs/`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration -q_
- [ ] [T-10] Agent guidance and work-scope registry capabilities: RC1, RC2, RC6, RC7, RC8, RC12
  - **_Boundary**: `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/harness docs/capabilities/collaboration_
- [ ] [T-11] Advisory, compact, gate, integration and command-mount capabilities: RC4, RC5, RC9, RC10, RC11, RC14, RC15
  - **_Boundary**: `docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md`, `docs/capabilities/compact/CAP-CMP-bounded-execution.md`, `docs/capabilities/gate/CAP-GATE-commit-gates.md`, `docs/capabilities/integration/CAP-INT-mcp-services.md`, `docs/capabilities/harness/CAP-HARN-command-mount.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/advisory docs/capabilities/compact docs/capabilities/gate docs/capabilities/integration docs/capabilities/harness/CAP-HARN-command-mount.md_
- [ ] [T-12] Search, traceability, viewer and worktree capabilities: RC3, RC16, RC17, RC18, RC19, RC20, RC21
  - **_Boundary**: `docs/capabilities/search/CAP-SRCH-document-search.md`, `docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md`, `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/capabilities/worktree/CAP-WT-task-worktrees.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/search docs/capabilities/traceability docs/capabilities/viewer docs/capabilities/worktree_
- [ ] [T-13] Delivery capabilities A-M and the evidence-scorer docstring: DA1-DA14, DA16, DA17
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-adaptive-assignments.md`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-cli-and-output.md`, `docs/capabilities/delivery/CAP-DLV-human-interaction.md`, `docs/capabilities/delivery/CAP-DLV-idea-discovery.md`, `docs/capabilities/delivery/CAP-DLV-maintenance-history.md`, `packages/devkit-adaptive/tests/support/adaptive_behavior_scorer.py`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-adaptive/tests/integration/bundles/test_adaptive_behavior_scorer.py -q_
- [ ] [T-14] Proposal and policy delivery capabilities: DP2, DP3, DP4, DP5, DP7, DP8, DP9, DP10, DP14 (their files)
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md`, `docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md`, `docs/capabilities/delivery/CAP-DLV-proposal-authoring.md`, `docs/capabilities/delivery/CAP-DLV-project-policy.md`, `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [ ] [T-15] Workflow and maintenance delivery capabilities: DP1, DP6, DA15, DP11, DP12, DP13, DP14 (their files), DP15, DP16
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-workflow-definitions.md`, `docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md`, `docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md`, `docs/capabilities/delivery/CAP-DLV-performance-pass.md`, `docs/capabilities/delivery/CAP-DLV-review-refactor.md`, `docs/capabilities/delivery/CAP-DLV-weekly-report.md`, `docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md`, `docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md`, `docs/capabilities/delivery/CAP-DLV-uiux-improvement.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [ ] [T-16] Documents capabilities outside the SP1 section: DG8, DG9, DG12 and DG13 (document-model), DG14-DG19, DG24
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-document-model.md`, `docs/capabilities/documents/CAP-DOCS-namespaces.md`, `docs/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/capabilities/documents/CAP-DOCS-document-search.md`, `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`, `docs/capabilities/documents/CAP-DOCS-documentation-ownership.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/documents_
- [ ] [T-17] Distribution capabilities and the bundle-source-snapshot ADR traces: DG1, DG3-DG7, DG13 (distribution), DG20, DG21, DG22, distribution lost labels
  - **_Boundary**: `docs/capabilities/distribution/`, `docs/decisions/2026-11/20261116-bundle-source-snapshots.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/distribution docs/decisions_
- [ ] [T-18] Governance capabilities: DG2, DG10, DG11, DG12 and DG13 (governance), DG23, evaluation-lifecycle lost label
  - **_Boundary**: `docs/capabilities/governance/`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/governance_

## Wave 2

- [ ] [T-21] Spec bundle splits: BS1 (`spec-orchestrate` waves), BS3 (`spec-sync` formal documents), BS4 (review-loop lens fan-out)
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/lens-fan-out.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/effort.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/`, `packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`
  - _Requirements: AC-03_
  - _Depends-On: T-06, T-07_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [ ] [T-22] Proposal rejection reference: BS6 with the hygiene advisory text
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposal-rejection.md`, `packages/devkit-spec/src/devkit_spec/features/governance/usecases/hygiene.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/playbooks/feedback-hygiene/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/SKILL.md`, `packages/devkit-spec/tests/integration/features/governance/test_hygiene.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py`
  - _Requirements: AC-03_
  - _Depends-On: T-05_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/features/governance/test_hygiene.py packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py -q_
- [ ] [T-23] App UI/UX Impeccable session reference: BS5 with K4 and K5 inside the move
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/skills/app-uiux-improve/`, `packages/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py`, `packages/devkit-catalog/tests/integration/bundles/test_impeccable_context_links.py`
  - _Requirements: AC-02, AC-03_
  - _Depends-On: T-03_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles -q_

## Wave 3

- [ ] [T-30] Capability splits: SP1 (with the DG12 count inside it), SP3, SP4 (with RC13), SP5, their inbound rewrites, and the complete verification
  - **_Boundary**: `docs/capabilities/`, `docs/usecases/`, `docs/decisions/`, `docs/development/`, `README.md`, `packages/devkit-spec/tests/`, `packages/devkit-dist/tests/`, `packages/devkit-adaptive/tests/integration/`, `packages/devkit-catalog/tests/integration/`, `packages/devkit-docs/tests/`
  - _Requirements: AC-04, AC-06_
  - _Depends-On: T-10, T-13, T-14, T-16, T-21, T-22, T-23_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run --frozen devkit sync --check_
  - _Exit-Check: uv run --frozen devkit generated check_
  - _Exit-Check: uv run --frozen devkit rules check --ci --base 6901563f6_
  - _Exit-Check: uv run --frozen devkit docs evidence --strict_
  - _Exit-Check: just test-affected --base 6901563f6_
  - _Exit-Check: just test-dist_
  - _Exit-Check: just rules-test_

## Wave handoffs
