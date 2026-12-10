---
id: TASKS-bundle-guidance-dedup
spec: SPEC-bundle-guidance-dedup
plan: PLAN-bundle-guidance-dedup
---

# Task Breakdown: `SPEC-bundle-guidance-dedup` Deduplicate bundle guidance across bundles

## Wave 1
- [ ] [T-01] devkit and harness bundles: one owner per rule, `content-snapshot` as a playbook, `resource-kinds` folded into `in-repo-bundle`, with tests and reference docs
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/`, `packages/devkit/src/devkit_agt/bundles/harness/bundle/`, `packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py`, `packages/devkit/tests/integration/bundles/harness/test_bundle.py`, `guides/install/existing-repository.md`, `docs/development/reference/distribution.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py packages/devkit/tests/integration/bundles/harness/test_bundle.py_
  - _Exit-Check: uv run --frozen devkit bundle validate packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle_
- [ ] [T-02] Generated guidance block: one managed-files line and a shorter bundle line, with tests and the capability
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/guidance_block.py`, `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`, `packages/devkit-dist/tests/integration/features/distribution/test_guidance_fragments.py`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
  - _Requirements: AC-02, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py packages/devkit-dist/tests/integration/features/distribution/test_guidance_fragments.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: uv run --frozen devkit sync --check_
- [ ] [T-03] spec bundle: one owner each for the Codex sandbox rule, scope-extension format, accept/handoff sequence, playbook guard and envelope kinds; generic classification and isolated-execution text, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec_
- [ ] [T-04] docs bundle: one owner each for supersession, retire/archive, summary, steering and reference mechanics, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/tests/`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/bundles/docs packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py_
- [ ] [T-05] maintenance sweep: delegate link and CLI checks to `devkit rules check`, with tests
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/references/docs-drift.md`, `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py_
- [ ] [T-06] starter and app-uiux-improve: drop the duplicate `review` skill and move the human usage guide out of the bundle tree, with tests and docs
  - **_Boundary**: `packages/devkit-starter/src/devkit_starter/bundle/`, `packages/devkit-starter/README.md`, `packages/devkit-starter/tests/integration/bundles/test_resources.py`, `packages/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/README.md`, `guides/bundles/app-uiux-improve.md`, `packages/devkit-catalog/README.md`, `packages/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py`, `packages/devkit-catalog/tests/e2e/bundles/app_uiux_improve/test_installed_consumer.py`, `docs/capabilities/delivery/CAP-DLV-uiux-improvement.md`, `docs/architecture/ARCH-05-2-components.md`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-starter/tests packages/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py packages/devkit-catalog/tests/e2e/bundles/app_uiux_improve/test_installed_consumer.py_

## Wave handoffs
