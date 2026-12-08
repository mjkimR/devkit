---
id: TASKS-remove-overall-refactor
spec: SPEC-remove-overall-refactor
plan: PLAN-remove-overall-refactor
---

# Task Breakdown: `SPEC-remove-overall-refactor` Remove the overall-refactor task kind and widen moonshot returns

Orchestrator-owned outputs (outside every leaf boundary): the tracked files `devkit sync` writes after the bundle
changes, recorded in the wave handoff. The orchestrator runs the final check set of AC-10 on the combined tree.

## Wave 1
- [ ] [T-01] Remove the `sdd-overall-refactor` workflow source and its `bundle.toml` asset and preset entry; drop it from the workflow tests and add a test that no `spec` bundle source names the removed task kind
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-overall-refactor.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`, `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py`
  - _Requirements: AC-01, AC-02, AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py -q_
- [ ] [T-02] Drop the task kind from the `spec` constitution, the `spec` skill start table, the classification reference and the `spec-next` workflow signals, routing multi-area behavior-preserving changes by the ordinary criteria
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/classification.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/workflow-signals.md.jinja`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [ ] [T-03] Widen the `moonshot` contract to at least one complete design plus unlimited further alternatives, variants or ideas, with its test, and classify Planning divergences per design and per idea
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`
  - _Requirements: AC-08, AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py -q_
- [ ] [T-04] Route review-refactor work items through the repository workflow, compress its execution sections under their existing headings and drop the task-kind integration wording, with a contract test
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/review-refactor/references/applying.md`, `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/review-refactor/SKILL.md`, `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles -q_
- [ ] [T-05] Reword performance-pass override 3 without the removed task kind
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/performance-pass/references/changes.md`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles/test_bundles.py -q_
- [ ] [T-06] Update the delivery capabilities: workflow rules, catalog and stages; review-refactor route and application rules; performance-pass routing; moonshot divergence routing
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-review-refactor.md`, `docs/capabilities/delivery/CAP-DLV-performance-pass.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`
  - _Requirements: AC-06, AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [ ] [T-07] Update the routing use case, the guidance workflow list, the moonshot projection rule and the documents that restate the removed route
  - **_Boundary**: `docs/usecases/delivery/UC-route-development-intent.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/distribution/CAP-DIST-agent-projections.md`, `docs/architecture/ARCH-04-delivery-strategy.md` (scope extension: its constitution section restates the overall-refactor task kind of CAP-DLV-delivery-workflows#one-definition-per-classification, which this task removes), `docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md` (scope extension: its main flow and scenarios restate the direct-mode parallel application of CAP-DLV-review-refactor#direct-mode, which this spec retires), `docs/capabilities/distribution/CAP-DIST-content-packages.md` (scope extension: its maintenance bundle paragraph restates the direct-mode application of CAP-DLV-review-refactor#direct-mode, which this spec retires)
  - _Requirements: AC-06, AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/usecases docs/capabilities/harness docs/capabilities/distribution docs/architecture_
- [ ] [T-08] Record the two decisions as new ADRs superseding in part `ADR-delivery-classification`, `ADR-review-refactor-application`, `ADR-performance-pass` and `ADR-brief-only-moonshot-subagent`, each superseded ADR gaining one "Superseded in part" line
  - **_Boundary**: `docs/decisions/2026-12/20261208-remove-overall-refactor.md`, `docs/decisions/2026-12/20261208-moonshot-design-plus-ideas.md`, `docs/decisions/2026-11/20261102-delivery-classification.md`, `docs/decisions/2026-11/20261102-review-refactor-application.md`, `docs/decisions/2026-11/20261102-performance-pass.md`, `docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`
  - _Requirements: AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/decisions_

## Wave handoffs
