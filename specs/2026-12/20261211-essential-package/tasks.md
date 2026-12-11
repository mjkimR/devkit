---
id: TASKS-essential-package
spec: SPEC-essential-package
plan: PLAN-essential-package
---

# Task Breakdown: `SPEC-essential-package` Extract devkit-essential Subagents and Core Explicit Workflow Skills

## Wave 1

- [x] [T-01] devkit-essential package with the `subagents` preset, moved from the docs bundle, and the workspace wiring
  - **_Boundary**: `packages/devkit-essential/pyproject.toml`, `packages/devkit-essential/README.md`, `packages/devkit-essential/src/devkit_essential/__init__.py`, `packages/devkit-essential/src/devkit_essential/bundles/__init__.py`, `packages/devkit-essential/src/devkit_essential/bundles/essential/__init__.py`, `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md`, `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/`, `packages/devkit-essential/tests/conftest.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_generic_subagents.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`, `packages/devkit-essential/tests/integration/bundles/essential/test_one_sync_upgrade.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/`, `packages/devkit-docs/pyproject.toml`, `packages/devkit-docs/README.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py`, `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py`, `packages/devkit-docs/tests/integration/bundles/docs/test_orchestration_skill.py`, `packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py`, `packages/devkit-catalog/pyproject.toml`, `pyproject.toml`, `uv.lock`, `scripts/_lib.sh`, `tools/devkit-dev/tests/integration/test_bundle_citations.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-11, AC-13_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-essential/tests packages/devkit-docs/tests/integration/bundles/docs tools/devkit-dev/tests/integration/test_bundle_citations.py_
- [x] [T-02] Spec bundle consumers: stance path, essential subagent source and the milestone code-sweep offer
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/milestone-completion.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/classification.md`, `packages/devkit-spec/README.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_orchestration_base.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py` (scope extension: spec role-contract test reads the generic subagents from the essential bundle after the move, AC-13)
  - _Requirements: AC-13, AC-14_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/bundles/spec/test_orchestration_base.py packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py_
- [x] [T-03] Adaptive, devkit and devkit-dist consumers of the moved assets
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/bundle.toml`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-adaptive/README.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`, `packages/devkit/tests/integration/features/workflow/test_parity.py`, `packages/devkit/tests/e2e/package/test_affected_tests.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py`, `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py` (scope extension: the installed adaptive consumer must build the devkit-essential wheel that devkit-docs now pins so the stance consumer installs, AC-13)
  - _Requirements: AC-05, AC-13_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py packages/devkit/tests/integration/features/workflow/test_parity.py packages/devkit-dist/tests/integration/features/distribution/test_config_template.py_
- [x] [T-04] Retire the catalog `maintenance` bundle and point catalog delegation at `essential`
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/`, `packages/devkit-catalog/src/devkit_catalog/design_explore/bundle/skills/design-explore/references/orchestration.md`, `packages/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/skills/app-uiux-improve/references/orchestration.md`, `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/deep-research/references/orchestration.md`, `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery/references/orchestration.md`, `packages/devkit-catalog/README.md`, `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`, `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`, `packages/devkit-catalog/tests/integration/bundles/test_verification_ownership.py`, `packages/devkit-catalog/tests/integration/bundles/test_role_worker_source.py`, `packages/devkit-catalog/tests/integration/bundles/test_design_explore.py`, `packages/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py`, `packages/devkit-catalog/tests/integration/bundles/test_deep_research.py`, `tests/e2e/smoke.sh`, `packages/devkit-catalog/tests/e2e/bundles/app_uiux_improve/test_installed_consumer.py` (scope extension: the installed catalog consumer must build the devkit-essential wheel the catalog now pins, AC-11), `packages/devkit-catalog/tests/e2e/bundles/deep_research/test_installed_consumer.py` (scope extension: the installed catalog consumer must build the devkit-essential wheel the catalog now pins, AC-11), `packages/devkit-catalog/tests/e2e/bundles/design_explore/test_installed_consumer.py` (scope extension: the installed catalog consumer must build the devkit-essential wheel the catalog now pins, AC-11), `packages/devkit-catalog/tests/e2e/bundles/pilot_debrief/test_installed_consumer.py` (scope extension: the installed catalog consumer must build the devkit-essential wheel the catalog now pins, AC-11)
  - _Requirements: AC-01, AC-11, AC-12_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-catalog/tests/integration_
- [x] [T-05] `orchestrate` skill with the embedded stance, roster, routing and `roles/code-reviewer.md`
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/`
  - _Requirements: AC-08, AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate_
- [x] [T-06] `decision-brief` skill absorbed and scrubbed, with `roles/challenger.md`
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/decision-brief/`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/decision-brief_
- [x] [T-07] `review-triage` skill absorbed and scrubbed
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/review-triage/`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/review-triage_
- [x] [T-08] `polish-skill` skill absorbed and scrubbed, scratch through `mktemp -d`
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/polish-skill/`
  - _Requirements: AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/polish-skill_
- [x] [T-09] Unified `code-sweep` skill: router and eight area references
  - **_Boundary**: `packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/`
  - _Requirements: AC-09, AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check packages/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep_
- [x] [T-10] Living Spec: distribution capabilities, the new Essential Bundle capability, the distribution reference and the ADR draft citations
  - **_Boundary**: `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`, `docs/capabilities/distribution/CAP-DIST-agent-projections.md`, `docs/capabilities/distribution/CAP-DIST-content-packages.md`, `docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md`, `docs/development/reference/distribution.md`, `docs/decisions/2026-12/20261211-essential-delegation-package.md`, `docs/decisions/2026-12/20261207-adaptive-doc-first-direction.md` (scope extension: user-granted reference repair of its CAP-HARN-agent-guidance milestone rule citation to the renamed rule with no decision change, AC-16), `docs/decisions/2026-12/20261208-orchestration-stance-as-docs-skill.md` (scope extension: user-granted reference repair of its orchestration rule citations to CAP-DIST-essential-bundle and CAP-HARN-agent-guidance with no decision change, AC-16), `docs/decisions/2026-12/20261210-maintenance-sweep.md` (scope extension: user-granted reference repair of its CAP-DLV-maintenance-sweep rule citations with no decision change, AC-16)
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/distribution docs/development/reference/distribution.md docs/decisions/2026-12/20261211-essential-delegation-package.md_
- [x] [T-11] Living Spec: docs bundle, document model, agent guidance, command design and code entrypoints
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-docs-bundle.md`, `docs/capabilities/documents/CAP-DOCS-document-model.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/harness/CAP-HARN-command-design.md`, `docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md`
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/documents docs/capabilities/harness docs/capabilities/traceability_
- [x] [T-12] Living Spec: delivery capabilities, use cases, the adaptive extension design and the adaptive reference
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-design-exploration.md`, `docs/capabilities/delivery/CAP-DLV-uiux-improvement.md`, `docs/capabilities/delivery/CAP-DLV-deep-research.md`, `docs/capabilities/delivery/CAP-DLV-idea-discovery.md`, `docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md`, `docs/usecases/governance/UC-run-a-maintenance-sweep.md`, `docs/usecases/governance/UC-keep-the-living-spec-consistent.md`, `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`, `docs/usecases/delivery/UC-extend-adaptive-development.md`, `docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md`, `docs/development/reference/adaptive.md`, `docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md` (scope extension: reference repair of its citation of the renamed CAP-HARN-agent-guidance milestone rule, AC-16)
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery docs/usecases docs/designs/delivery docs/development/reference/adaptive.md_
- [x] [T-13] Architecture pages, root README and install guides
  - **_Boundary**: `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`, `docs/architecture/ARCH-04-delivery-strategy.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/architecture/ARCH-07-deployment.md`, `README.md`, `guides/INSTALL_GUIDE.md`, `guides/install/bundle-recommendations.md`, `docs/architecture/ARCH-05-4-distribution-components.md` (scope extension: its bundle placement line named the docs bundle as the generic subagents' source, AC-16)
  - _Requirements: AC-16_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/architecture README.md guides_

## Wave 2

- [x] [T-14] Register the `skills` preset and test the five skills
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
### Wave 1 / attempt 1 — held

Starting HEAD `6e3d6b056`; observed base `34ca30aad`; tasks T-01 to T-13.

1. Changes by file and task: every leaf wrote inside its `_Boundary:` (union inspection only; emulated hosts give no
   independent writer attribution, so a sibling-path edit cannot be attributed). Not done: T-04's deletion of
   `packages/devkit-catalog/src/devkit_catalog/maintenance/`,
   `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py` and
   `packages/devkit-catalog/tests/integration/bundles/test_verification_ownership.py` (the host permission system
   refused the removal; not retried by any other route). Orchestrator: `.devkit/architecture.toml` (declares
   `devkit_essential`, drops the catalog `maintenance` data root); `.devkit/installation.json` and the managed `AGENTS.md` block (sync output);
   recorded scope extensions `test_role_contracts.py` (T-02), `CAP-DLV-backlog-and-milestones.md` (T-12),
   `ARCH-05-4-distribution-components.md` (T-13); `CAP-DIST-context-and-playbooks.md` drops its
   `UC-run-a-maintenance-sweep` link (T-10 scope); `target-docs.md` citations of removed rules made plain text.
2. Plan deviations: rule names follow spec assumption 2; `devkit add --global` is written as plain text because
   `RULE-cli-contract` refuses the not-yet-existing option; the docs `test_generic_subagents.py` keeps the doc-writer
   tests; T-07 continues a review inline after reporting a missing `reviewer`.
3. Checks on the combined tree: `just lint-check` exit 0; `just check` exit 0; `just test-affected --base 6e3d6b056`
   17 failed, 8455 passed (14 `test_role_contracts.py` failures since fixed: 71 passed), the 3 remaining caused by the
   undeleted `maintenance/` directory; `uv run devkit rules check` 10 errors: `RULE-architecture` on the undeleted
   `maintenance/` and `RULE-document-reference` on rule citations in `docs/decisions/2026-12/20261207-adaptive-doc-first-direction.md:71`,
   `docs/decisions/2026-12/20261208-orchestration-stance-as-docs-skill.md:58,60,64,68` and
   `docs/decisions/2026-12/20261210-maintenance-sweep.md:51,56`, which the payload excludes from write scope. Not run:
   smoke, `just test-dist`, catalog e2e consumer tests.
4. Remaining issues: the three deletions above (unassigned; needs Host action); the reference repair of the three
   ADRs above to their successor rule IDs (unassigned; needs Host authority over those exact files); the catalog e2e
   consumer tests (`packages/devkit-catalog/tests/e2e/bundles/*/test_installed_consumer.py`) probably need the
   devkit-essential wheel now that the catalog pins it (unassigned, unverified). No expected failures.
5. Next-wave inputs: hold. Resume after the Host resolves the problem in this turn's `worker` envelope, rerun the
   wave 1 tier and record attempt 2; then dispatch T-14.

### Wave 1 / attempt 2 — green

Starting HEAD `6e3d6b056`; observed base `34ca30aad`; tasks T-01 to T-13; verified source `1906999ca`.

1. Changes by file and task: the attempt 1 tree committed as-is; the user deleted
   `packages/devkit-catalog/src/devkit_catalog/maintenance/`,
   `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py` and `test_verification_ownership.py`
   (T-04). Recorded scope extensions: the three ADR reference repairs on T-10 (user-granted, citations only), the four
   catalog installed-consumer e2e tests on T-04 and the adaptive installed-consumer e2e test on T-03 (each now builds
   the pinned devkit-essential wheel). `envelopes/resolution-01.yaml` resolves `worker-01.yaml`.
2. Plan deviations: none beyond attempt 1's.
3. Checks on the combined tree: `just lint-check` exit 0; `just check` exit 0; the T-01 to T-04 pytest exits 348
   passed; `uv run devkit rules check` 0 errors (covers the T-05 to T-13 exits); `just test-affected --base 6e3d6b056`
   mode=full, 8461 passed, 4 skipped; `just smoke` passed; changed e2e (catalog, adaptive, docs installed consumers,
   spec package, devkit affected-tests) 169 passed after the essential wheel fix.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: release T-14.

### Wave 2 / attempt 1 — green

Starting HEAD `f5950ae68`; observed base `34ca30aad`; task T-14; verified source `4da513789`.

1. Changes by file and task: orchestrator `devkit sync` after the `bundle.toml` change updated
   `.devkit/installation.json` (sync output).
2. Plan deviations: none.
3. Checks on the final tree (every declared exit): essential tests 118 passed; `just lint-check` exit 0; `just check`
   exit 0; `just test-affected --base 34ca30aad` mode=full, 8515 passed, 4 skipped; `just test-dist` 1387 passed;
   `uv run devkit rules check` 0 errors; `uv run devkit sync --check` in sync; e2e (catalog, adaptive, docs installed
   consumers, spec package, devkit affected-tests) and essential tests 300 passed; `just smoke` passed.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: none; final wave.


### Wave 2 / attempt 2 — green

Starting HEAD `4da513789`; observed base `34ca30aad`; task T-14; verified source `020d1e076` (after code review
rounds 1-2 and reconcile checks 1-2).

1. Changes by file and task: review and reconcile fixes inside the declared boundaries (T-01, T-02, T-03, T-04,
   T-08, T-09, T-10, T-12, T-13, T-14 paths); orchestrator `devkit sync` updated `.devkit/installation.json` (sync
   output) after the classification.md change.
2. Plan deviations: none beyond the review-recorded capability precisions in `reconcile.md`.
3. Checks on the final tree (every declared exit): essential tests 122 passed; `just lint-check` exit 0; `just check`
   exit 0; `just test-affected --base 34ca30aad` mode=full, 8519 passed, 4 skipped; `just test-dist` 1387 passed;
   `uv run devkit rules check` 0 errors; `uv run devkit sync --check` in sync; e2e (catalog, adaptive, docs installed
   consumers, spec package, devkit affected-tests) 182 passed; `just smoke` passed.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: none; final wave.
