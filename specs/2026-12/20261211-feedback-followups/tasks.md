---
id: TASKS-feedback-followups
spec: SPEC-feedback-followups
plan: PLAN-feedback-followups
---

# Task Breakdown: `SPEC-feedback-followups` Feedback follow-ups of the 2026-12-11 batch

## Wave 1

- [ ] [T-01] Wording fixes: devkit-dist test docstring, milestone `sweep` mentions and the spec-sync waiver example
  - **_Boundary**: `packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py`, `docs/roadmap/MS-living-spec-status-simplification.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md`, `specs/2026-12/20261211-essential-package/feedback/dist-test-docstring-names-docs-bundle.md`, `specs/2026-12/20261211-essential-package/feedback/roadmap-names-retired-sweep-playbook.md`, `specs/2026-12/20261211-essential-package/feedback/reconcile-waiver-key-unnamed.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py -q_
  - _Exit-Check: uv run --frozen devkit rules check_
- [ ] [T-02] Workspace dependency closure in `distsupport.wheels`, its integration test, and the six installed-consumer tests naming only the packages under test
  - **_Boundary**: `packages/devkit-dist/tests/support/distsupport/wheels.py`, `packages/devkit-dist/tests/integration/features/distribution/test_wheel_closure.py`, `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`, `packages/devkit-catalog/tests/e2e/bundles/design_explore/test_installed_consumer.py`, `packages/devkit-catalog/tests/e2e/bundles/deep_research/test_installed_consumer.py`, `packages/devkit-catalog/tests/e2e/bundles/app_uiux_improve/test_installed_consumer.py`, `packages/devkit-catalog/tests/e2e/bundles/pilot_debrief/test_installed_consumer.py`, `packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py`, `specs/2026-12/20261211-essential-package/feedback/e2e-wheel-lists-miss-new-pins.md`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution/test_wheel_closure.py -q_
  - _Exit-Check: just test-affected --tier e2e_
  - _Exit-Check: just test-dist_
- [ ] [T-03] `devkit spec proposal new --with-target-docs` adds `target-docs.md` to an existing bundle, with tests, capability and reference wording
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_scaffold.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_cli.py`, `docs/capabilities/delivery/CAP-DLV-proposal-authoring.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposals-catalog.md`, `specs/2026-12/20261211-review-plan-completeness/feedback/target-docs-scaffold-for-existing-proposal.md`
  - _Requirements: AC-06, AC-07, AC-08, AC-09, AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/features/proposals -q_
  - _Exit-Check: uv run --frozen devkit rules check_
- [ ] [T-04] User-global advisory ADR, supersession notice and dispatch ADR wording
  - **_Boundary**: `docs/decisions/2026-12/20261211-user-global-advisory-invocation.md`, `docs/decisions/2026-10/20261022-keep-uv-run-as-the-agent-facing-devkit-invocation.md`, `docs/decisions/2026-12/20261211-global-tool-dispatch-invocation.md`, `docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md`, `docs/development/reference/distribution.md`, `specs/2026-12/20261211-dist-global-scope/feedback/global-scope-adr-follow-up.md`, `specs/2026-12/20261211-dispatch-package/feedback/dispatch-adr-global-advisory-exception.md`
  - _Requirements: AC-11, AC-12_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run --frozen devkit sync --check_
  - _Exit-Check: just test-affected_

## Wave handoffs
