---
id: TASKS-wave-verification-tiers
spec: SPEC-wave-verification-tiers
plan: PLAN-wave-verification-tiers
---

# Task Breakdown: `SPEC-wave-verification-tiers` Finer wave splits and tiered verification between waves

One wave of disjoint leaves; it is the final wave, so its exits include the complete verification (AC-12 on T-01,
the owner of the code output).

## Wave 1
- [x] [T-01] Journal reader, graph validator and recovery script admit `red` and `_Expected-Red:`
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/entrypoints/repositories/bundle.py`, `packages/devkit-spec/src/devkit_spec/features/worker/services/wave_graph.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/recovery.md`, `packages/devkit-spec/tests/unit/features/entrypoints/test_wave_reader.py`, `packages/devkit-spec/tests/unit/features/worker/test_wave_graph.py`, `packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py`, `packages/devkit-spec/tests/integration/features/worker/test_wave_check.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-12_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/unit/features/entrypoints/test_wave_reader.py packages/devkit-spec/tests/unit/features/worker/test_wave_graph.py packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py packages/devkit-spec/tests/integration/features/worker/test_wave_check.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 5808bdec9_
- [x] [T-02] Delivery workflow rules and the ADR's rule citations
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/decisions/2026-12/20261208-wave-check-tiers.md`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check --ci --base 5808bdec9_
- [x] [T-03] Task graph, journal format and implementer write scope
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/delivery_
- [x] [T-04] Size counted in dependent waves
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/templates/proposal.md`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py`, `packages/devkit-spec/tests/integration/features/proposals/test_advisory_size.py`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md` (scope extension: restates CAP-DLV-proposal-planning#advisory-execution-estimate as a bundle/wave estimate, which becomes a wave estimate), `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja` (scope extension: its intake row restates the backlog size bands as bundles and waves, which become dependent waves)
  - _Requirements: AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py packages/devkit-spec/tests/integration/features/proposals/test_advisory_size.py_
- [x] [T-05] Design, operations and use case follow the `red` status
  - **_Boundary**: `docs/designs/delivery/DESIGN-spec-wave-execution/design.md`, `docs/operations/OPS-spec-wave-recovery.md`, `docs/usecases/delivery/UC-drive-development-to-integration.md`
  - _Requirements: AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/designs/delivery docs/operations docs/usecases/delivery_
- [x] [T-06] Wave procedure and task authoring guidance
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`
  - _Requirements: AC-09, AC-10_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_orchestration_base.py_
- [x] [T-07] Leaf briefs, implementer role, worker contract and attempt records
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/implementer.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`
  - _Requirements: AC-11_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD: b501247687fc80195170d4b376f986d2256e8abe. Observed base: 5808bdec983802896e06fa077e0268c893784416.
Tasks: T-01, T-02, T-03, T-04, T-05, T-06, T-07.

1. Changes by file and task: T-01 `bundle.py`, `wave_graph.py`, `recovery.md` and the reader, graph, recovery and
   wave-check tests; T-02 `CAP-DLV-delivery-workflows`, `ADR-wave-check-tiers` citations; T-03
   `CAP-DLV-spec-bundles`, `CAP-DLV-delivery-roles`; T-04 `CAP-DLV-proposal-planning`, `backlog.md.jinja`,
   `templates/proposal.md`, `scaffold.py`, its two tests, `CAP-HARN-agent-guidance` and `spec/SKILL.md.jinja` (scope
   extensions, the latter edited by the orchestrator after T-04 reported it); T-05 the design, operations and use
   case documents; T-06 `spec-orchestrate` SKILL, `spec-tasks` SKILL, `test_wave_dispatch_guidance.py`; T-07
   `payload.md`, `implementer.md`, `development-worker.md.jinja`, `worker-records.md`, `test_role_contracts.py`.
   Orchestrator: `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: one wave with seven leaves, so it is the final wave. The `spec/SKILL.md.jinja` intake
   row restated the old size bands and was added to T-04 as a scope extension. Union-only inspection: no independent
   writer attribution was available; every changed path lies in the admitted union.
3. Checks run and results: `just lint-check` PASS; `just check` PASS; `uv run --frozen devkit sync --check` PASS;
   `uv run --frozen devkit rules check` and `rules check --ci --base 5808bdec9` PASS; `devkit spec wave check` valid;
   `just test-affected --base 5808bdec9` PASS (2099 passed, partial selection); per-task exits PASS in the leaves.
   `uv run --frozen devkit generated check` runs on the committed head after this commit. `just test-dist` not run:
   `devkit-dist` is unchanged.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs, disposition and any user question: none; final wave complete, next stage `review-refine`.
