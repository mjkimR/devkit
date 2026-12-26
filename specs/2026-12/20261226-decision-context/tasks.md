---
id: TASKS-decision-context
spec: SPEC-decision-context
plan: PLAN-decision-context
---

# Task Breakdown: `SPEC-decision-context` Act on settled decisions without asking again

Contract-marked tests name rules, so each task writes the capability rules its tests check.

- [x] **Task 1**: The reference, the two constitution bullets and the Adaptive recommendation, with rules and tests
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`, `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-04, AC-05, AC-08_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles`
- [x] **Task 2**: SDD briefs, answers and dropped work, with rules and tests
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/worker-records.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/proposal-rejection.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/depth-and-close.md`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md`
  - _Requirements: AC-03, AC-07, AC-08_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles`
- [x] **Task 3**: The session exception, with its rule, tests and the probe of a recorded answer
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/sdd.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/workflows/sdd-session-feature.md`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`
  - _Requirements: AC-06_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles`; `devkit rules check --staged` and `--ci` in the probe copy
- [x] **Task 4**: The other Living Spec documents, the ADR traces and the reader check
  - **_Boundary**: `docs/behavior/usecases/delivery/UC-route-development-intent.md`, `docs/behavior/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md` (scope extension: extension 1c restates CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts), `docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md` (scope extension: extension 5a restates CAP-DLV-delivery-workflows#one-recorder-for-a-lasting-answer), `docs/behavior/usecases/delivery/UC-resolve-stale-activity-branches.md` (scope extension: extension 5c restates CAP-DLV-delivery-workflows#one-recorder-for-a-lasting-answer), `docs/system/architecture/ARCH-04-delivery-strategy.md`, `docs/system/architecture/ARCH-04-2-delivery-policy.md`, `docs/reference/background/glossary.md`, `docs/decisions/records/2026-12/20261226-decision-context.md`, `specs/2026-12/20261226-proposal-purpose/feedback/native-role-context-is-not-fresh.md`
  - _Requirements: AC-09, AC-10_
  - **Verification**: `uv run devkit rules check --ci --base main`
