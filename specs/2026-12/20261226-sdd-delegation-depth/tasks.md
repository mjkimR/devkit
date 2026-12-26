---
id: TASKS-sdd-delegation-depth
spec: SPEC-sdd-delegation-depth
plan: PLAN-sdd-delegation-depth
---

# Task breakdown for `SPEC-sdd-delegation-depth`

## Implementation

- [x] **Task 1**: Replace the fixed SDD depth limit with guidance on authorized delegation and test both activities.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/references/waves.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/planning-worker.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/development-worker.md`, `packages/devkit-development/tests/integration/bundles/spec/test_orchestration_base.py`, `packages/devkit-development/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`, `packages/devkit-development/tests/integration/bundles/spec/test_review_fanout_guidance.py`, `docs/system/architecture/ARCH-04-delivery-strategy.md`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/decisions/records/2026-12/20261226-sdd-delegation-depth.md`, `docs/decisions/records/2026-12/20261207-spec-worktree-orchestrator.md`, `docs/decisions/records/2026-12/20261208-orchestration-stance-as-docs-skill.md`, `docs/direction/intents/delivery/sdd-delegation-depth.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/spec/test_{orchestration_base,wave_dispatch_guidance,review_fanout_guidance}.py` and the checks in `PLAN-sdd-delegation-depth` §6.
