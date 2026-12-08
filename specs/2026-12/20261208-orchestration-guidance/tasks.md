---
id: TASKS-orchestration-guidance
spec: SPEC-orchestration-guidance
plan: PLAN-orchestration-guidance
---

# Task Breakdown: `SPEC-orchestration-guidance` Orchestrator guidance for every installation

## Wave 1
- [ ] [T-01] Per-skill `context_prerequisite` switch in the distribution feature, with tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/manifest.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/inventory.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/guidance_block.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py`, `packages/devkit-dist/tests/integration/features/distribution/test_skill_invocation.py`, `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution -q_
- [ ] [T-03] Spec layer cites the `orchestration` skill as its base stance, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md.jinja`, `packages/devkit-spec/tests/integration/bundles/spec/`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [ ] [T-04] Adaptive-dev cites the `orchestration` skill as its base stance, with tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`
  - _Requirements: AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-adaptive/tests/integration/bundles -q_

## Wave 2
- [ ] [T-02] The `docs:core` `orchestration` skill, its tests and companion documents
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/`, `packages/devkit-docs/tests/integration/bundles/docs/`, `packages/devkit-docs/README.md`, `guides/install/bundle-recommendations.md`, `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/resource-kinds.md`
  - _Requirements: AC-04, AC-05, AC-08_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/bundles/docs -q_

## Wave handoffs
