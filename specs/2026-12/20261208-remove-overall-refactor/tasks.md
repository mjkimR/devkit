---
id: TASKS-remove-overall-refactor
spec: SPEC-remove-overall-refactor
plan: PLAN-remove-overall-refactor
---

# Task Breakdown: `SPEC-remove-overall-refactor` Remove the overall-refactor task kind and widen moonshot returns

Orchestrator-owned outputs (outside every leaf boundary): the tracked files `devkit sync` writes after the bundle
changes, recorded in the wave handoff. The orchestrator runs the final check set of AC-10 on the combined tree.

## Wave 1
- [x] [T-01] Remove the `sdd-overall-refactor` workflow source and its `bundle.toml` asset and preset entry; drop it from the workflow tests and add a test that no `spec` bundle source names the removed task kind
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-overall-refactor.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`, `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py`
  - _Requirements: AC-01, AC-02, AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py -q_
- [x] [T-02] Drop the task kind from the `spec` constitution, the `spec` skill start table, the classification reference and the `spec-next` workflow signals, routing multi-area behavior-preserving changes by the ordinary criteria
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/classification.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/workflow-signals.md.jinja`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [x] [T-03] Widen the `moonshot` contract to at least one complete design plus unlimited further alternatives, variants or ideas, with its test, and classify Planning divergences per design and per idea
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md` (scope extension: its moonshot constraint restates the single-design return of CAP-DIST-agent-projections#moonshot-subagent, which this task widens), `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja` (scope extension: its moonshot step restates the single-design return of CAP-DIST-agent-projections#moonshot-subagent, which this task widens)
  - _Requirements: AC-08, AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py -q_
- [x] [T-04] Route review-refactor work items through the repository workflow, compress its execution sections under their existing headings and drop the task-kind integration wording, with a contract test
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/review-refactor/references/applying.md`, `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/review-refactor/SKILL.md`, `packages/devkit-catalog/tests/integration/bundles/test_bundles.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles -q_
- [x] [T-05] Reword performance-pass override 3 without the removed task kind
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/performance-pass/references/changes.md`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles/test_bundles.py -q_
- [x] [T-06] Update the delivery capabilities: workflow rules, catalog and stages; review-refactor route and application rules; performance-pass routing; moonshot divergence routing
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-review-refactor.md`, `docs/capabilities/delivery/CAP-DLV-performance-pass.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`
  - _Requirements: AC-06, AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [x] [T-07] Update the routing use case, the guidance workflow list, the moonshot projection rule and the documents that restate the removed route
  - **_Boundary**: `docs/usecases/delivery/UC-route-development-intent.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/distribution/CAP-DIST-agent-projections.md`, `docs/architecture/ARCH-04-delivery-strategy.md` (scope extension: its constitution section restates the overall-refactor task kind of CAP-DLV-delivery-workflows#one-definition-per-classification, which this task removes), `docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md` (scope extension: its main flow and scenarios restate the direct-mode parallel application of CAP-DLV-review-refactor#direct-mode, which this spec retires), `docs/capabilities/distribution/CAP-DIST-content-packages.md` (scope extension: its maintenance bundle paragraph restates the direct-mode application of CAP-DLV-review-refactor#direct-mode, which this spec retires), `docs/usecases/governance/UC-speed-up-selected-slow-operations.md` (scope extension: its supporting actor, step 8 and extension 8b restate the fresh reviewer and self-review fallback of CAP-DLV-review-refactor#review-report-and-integration, which this spec drops)
  - _Requirements: AC-06, AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/usecases docs/capabilities/harness docs/capabilities/distribution docs/architecture_
- [x] [T-08] Record the two decisions as new ADRs superseding in part `ADR-delivery-classification`, `ADR-review-refactor-application`, `ADR-performance-pass` and `ADR-brief-only-moonshot-subagent`, each superseded ADR gaining one "Superseded in part" line
  - **_Boundary**: `docs/decisions/2026-12/20261208-remove-overall-refactor.md`, `docs/decisions/2026-12/20261208-moonshot-design-plus-ideas.md`, `docs/decisions/2026-11/20261102-delivery-classification.md`, `docs/decisions/2026-11/20261102-review-refactor-application.md`, `docs/decisions/2026-11/20261102-performance-pass.md`, `docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`
  - _Requirements: AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/decisions_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `0ddccebfd`; observed base `7336943f8`; tasks T-01, T-02, T-03, T-04, T-05, T-06, T-07, T-08 (eight
concurrent `implementer` leaves, Claude Code emulated; attribution by literal path assignment, union inspection only).

1. Changes by file and task: T-01 deleted `workflows/sdd-overall-refactor.md`, edited `bundle.toml`,
   `test_workflows.py` (five workflows, new bundle scan test) and `test_effort_procedure.py`. T-02 edited
   `AGENTS.md.jinja`, `skills/spec/SKILL.md.jinja`, `skills/spec/references/classification.md` and
   `skills/spec-next/references/workflow-signals.md.jinja`. T-03 edited `subagents/moonshot.md`,
   `test_moonshot_subagent.py` and `skills/spec/references/planning.md`. T-04 edited `review-refactor/references/applying.md`
   and `test_bundles.py` (`SKILL.md` unchanged). T-05 edited `performance-pass/references/changes.md`. T-06 edited
   `CAP-DLV-delivery-workflows`, `CAP-DLV-review-refactor`, `CAP-DLV-performance-pass` and `CAP-DLV-proposal-planning`.
   T-07 edited `UC-route-development-intent`, `CAP-HARN-agent-guidance`, `CAP-DIST-agent-projections`,
   `ARCH-04-delivery-strategy`, `UC-review-and-refactor-accumulated-slop` and `CAP-DIST-content-packages`. T-08 added
   `docs/decisions/2026-12/20261208-remove-overall-refactor.md` and `docs/decisions/2026-12/20261208-moonshot-design-plus-ideas.md`
   and one "Superseded in part" line in each of the four superseded ADRs. Orchestrator: `devkit sync` wrote the tracked
   `.devkit/installation.json` (sync output); `devkit generated regen devkit-receipt` left it unchanged.
2. Plan deviations and reasons: `CAP-DLV-review-refactor` retires `#direct-mode` and adds `#branch-and-edits`, which
   keeps the "No governance relaxation" and "Unrelated changes" sub-items; `CAP-DLV-delivery-workflows` §2 counts five
   definitions; `CAP-DLV-proposal-planning#moonshot-record` counts across every design and idea (AC-09);
   `CAP-DIST-agent-projections` moonshot intro paragraph reworded beside its rule; `UC-review-and-refactor-accumulated-slop`
   gains a no-workflow extension and scenario and renumbers its scenarios, `UC-route-development-intent` renumbers
   scenarios 8-15 to 7-14 (no citation of the numbers exists); performance-pass override 3 says "the workflow the
   decision round routed it to" as plan §3.3 states.
3. Checks: `just lint-check` pass; `just check` pass; `uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec packages/devkit-docs/tests/integration/bundles/docs packages/devkit-catalog/tests/integration/bundles -q -p no:randomly`
   936 passed; `uv run --frozen devkit rules check --ci --base 7336943f8` 0 errors; `uv run --frozen devkit sync --check`
   OK; `uv run --frozen devkit workflow show sdd-overall-refactor` exits 2 `WORKFLOW_NOT_FOUND`. `devkit generated check`
   compares at HEAD and runs after this commit with the final check set.
4. Remaining issues: none. `CAP-DLV-performance-pass#parallel-edits`, performance-pass override 2 and
   `UC-speed-up-selected-slow-operations` keep parallel isolated-checkout edit tasks as performance-pass's own
   permission (Decision 5 keeps performance-pass otherwise unchanged).
5. Next-wave inputs: none; whole-spec `code-reviewer`, reconciliation and the final check set follow.
