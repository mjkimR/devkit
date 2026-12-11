---
id: TASKS-essential-package
spec: SPEC-essential-package
plan: PLAN-essential-package
---

# Task Breakdown: `SPEC-essential-package` Extract devkit-essential Subagents and Core Explicit Workflow Skills

## Wave 1

- [ ] [T-01] devkit-essential package with the `subagents` preset, moved from the docs bundle, and the workspace wiring
  - **_Boundary**: `packages/devkit-essential/pyproject.toml`, `packages/devkit-essential/README.md`, `packages/devkit-essential/src/devkit_essential/__init__.py`, `packages/devkit-essential/src/devkit_essential/bundles/__init__.py`, `packages/devkit-essential/src/devkit_essential/bundles/essential/__init__.py`, `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md`, `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/`, `packages/devkit-essential/tests/conftest.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_one_sync_upgrade.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/`, `packages/devkit-docs/pyproject.toml`, `packages/devkit-docs/README.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py`, `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py`, `packages/devkit-docs/tests/integration/bundles/docs/test_orchestration_skill.py`, `packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py`, `packages/devkit-catalog/pyproject.toml`, `pyproject.toml`, `uv.lock`, `scripts/_lib.sh`, `tools/devkit-dev/tests/integration/test_bundle_citations.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-11, AC-13_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-essential/tests packages/devkit-docs/tests/integration/bundles/docs tools/devkit-dev/tests/integration/test_bundle_citations.py_
- [ ] [T-02] Spec bundle consumers: stance path, essential subagent source and the milestone code-sweep offer
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/milestone-completion.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/classification.md`, `packages/devkit-spec/README.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_orchestration_base.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`
  - _Requirements: AC-13, AC-14_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/bundles/spec/test_orchestration_base.py packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py_
- [ ] [T-03] Adaptive, devkit and devkit-dist consumers of the moved assets
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/bundle.toml`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-adaptive/README.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`, `packages/devkit/tests/integration/features/workflow/test_parity.py`, `packages/devkit/tests/e2e/package/test_affected_tests.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py`
  - _Requirements: AC-05, AC-13_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py packages/devkit/tests/integration/features/workflow/test_parity.py packages/devkit-dist/tests/integration/features/distribution/test_config_template.py_
- [ ] [T-04] Retire the catalog `maintenance` bundle and point catalog delegation at `essential`
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/`, `packages/devkit-catalog/src/devkit_catalog/design_explore/bundle/skills/design-explore/references/orchestration.md`, `packages/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/skills/app-uiux-improve/references/orchestration.md`, `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/deep-research/references/orchestration.md`, `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery/references/orchestration.md`, `packages/devkit-catalog/README.md`, `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`, `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`, `packages/devkit-catalog/tests/integration/bundles/test_verification_ownership.py`, `packages/devkit-catalog/tests/integration/bundles/test_role_worker_source.py`, `packages/devkit-catalog/tests/integration/bundles/test_design_explore.py`, `packages/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py`, `packages/devkit-catalog/tests/integration/bundles/test_deep_research.py`, `tests/e2e/smoke.sh`
  - _Requirements: AC-01, AC-11, AC-12_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-catalog/tests/integration_
- [ ] [T-05] `orchestrate` skill with the embedded stance, roster, routing and `roles/code-reviewer.md`
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/`
  - _Requirements: AC-08, AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate_
- [ ] [T-06] `decision-brief` skill absorbed and scrubbed, with `roles/challenger.md`
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/decision-brief/`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/decision-brief_
- [ ] [T-07] `review-triage` skill absorbed and scrubbed
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/review-triage/`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/review-triage_
- [ ] [T-08] `polish-skill` skill absorbed and scrubbed, scratch through `mktemp -d`
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/polish-skill/`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/polish-skill_
- [ ] [T-09] Unified `code-sweep` skill: router and eight area references
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/`
  - _Requirements: AC-09, AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep_
- [ ] [T-10] Living Spec: distribution capabilities, the new Essential Bundle capability, the distribution reference and the ADR draft citations
  - **_Boundary**: `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`, `docs/capabilities/distribution/CAP-DIST-agent-projections.md`, `docs/capabilities/distribution/CAP-DIST-content-packages.md`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md`, `docs/development/reference/distribution.md`, `docs/decisions/2026-12/20261211-essential-delegation-package.md`
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/distribution docs/development/reference/distribution.md docs/decisions/2026-12/20261211-essential-delegation-package.md_
- [ ] [T-11] Living Spec: docs bundle, document model, agent guidance, command design and code entrypoints
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-docs-bundle.md`, `docs/capabilities/documents/CAP-DOCS-document-model.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/harness/CAP-HARN-command-design.md`, `docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md`
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/documents docs/capabilities/harness docs/capabilities/traceability_
- [ ] [T-12] Living Spec: delivery capabilities, use cases, the adaptive extension design and the adaptive reference
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-design-exploration.md`, `docs/capabilities/delivery/CAP-DLV-uiux-improvement.md`, `docs/capabilities/delivery/CAP-DLV-deep-research.md`, `docs/capabilities/delivery/CAP-DLV-idea-discovery.md`, `docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md`, `docs/usecases/governance/UC-run-a-maintenance-sweep.md`, `docs/usecases/governance/UC-keep-the-living-spec-consistent.md`, `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`, `docs/usecases/delivery/UC-extend-adaptive-development.md`, `docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md`, `docs/development/reference/adaptive.md`
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery docs/usecases docs/designs/delivery docs/development/reference/adaptive.md_
- [ ] [T-13] Architecture pages, root README and install guides
  - **_Boundary**: `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`, `docs/architecture/ARCH-04-delivery-strategy.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-07-deployment.md`, `README.md`, `guides/INSTALL_GUIDE.md`, `guides/install/bundle-recommendations.md`
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/architecture README.md guides_

## Wave 2

- [ ] [T-14] Register the `skills` preset and test the five skills
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `packages/devkit-essential/tests/integration/bundles/essential/test_skills_preset.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`
  - _Requirements: AC-01, AC-07, AC-08, AC-09, AC-10, AC-15_
  - _Depends-On: T-01, T-05, T-06, T-07, T-08, T-09_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 34ca30aade526687cec653ba30e0c7286464a1a3_
  - _Exit-Check: just test-dist_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: uv run --frozen devkit sync --check_

## Wave handoffs
