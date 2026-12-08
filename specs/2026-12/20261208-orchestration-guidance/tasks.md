---
id: TASKS-orchestration-guidance
spec: SPEC-orchestration-guidance
plan: PLAN-orchestration-guidance
---

# Task Breakdown: `SPEC-orchestration-guidance` Orchestrator guidance for every installation

## Wave 1
- [x] [T-01] Per-skill `context_prerequisite` switch in the distribution feature, with tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/manifest.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/inventory.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/guidance_block.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py`, `packages/devkit-dist/tests/integration/features/distribution/test_skill_invocation.py`, `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`, `packages/devkit-dist/README.md` (scope extension: derived reference README of the devkit-dist package restating the skill context prerequisite that CAP-DIST-agent-projections#skill-context-opt-out changes), `docs/architecture/ARCH-08-2-resource-taxonomy.md` (scope extension: Host-granted Tier A: required Living Spec consistency for the context switch)
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution -q_
- [x] [T-03] Spec layer cites the `orchestration` skill as its base stance, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md.jinja`, `packages/devkit-spec/tests/integration/bundles/spec/`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec -q_
- [x] [T-04] Adaptive-dev cites the `orchestration` skill as its base stance, with tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`
  - _Requirements: AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-adaptive/tests/integration/bundles -q_

## Wave 2
- [x] [T-02] The `docs:core` `orchestration` skill, its tests and companion documents
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/`, `packages/devkit-docs/tests/integration/bundles/docs/`, `packages/devkit-docs/README.md`, `guides/install/bundle-recommendations.md`, `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/resource-kinds.md`
  - _Requirements: AC-04, AC-05, AC-08_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/bundles/docs -q_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `9559045ab`; observed base `f5a816c0e`; tasks T-01, T-03, T-04.

1. Changes by file and task: T-01 `manifest.py`, `inventory.py`, `guidance_block.py`, `sync.py` under
   `packages/devkit-dist/src/devkit_dist/features/distribution/`, and `test_skill_invocation.py`,
   `test_guidance_block.py` under `packages/devkit-dist/tests/integration/features/distribution/`. T-03
   `spec-orchestrate/SKILL.md.jinja`, `spec-delegate/SKILL.md`, `planning-worker.md.jinja`,
   `development-worker.md.jinja` under the spec bundle, `test_wave_dispatch_guidance.py` and new
   `test_orchestration_base.py`. T-04 the adaptive-dev `AGENTS.md`, `skills/adaptive-dev/SKILL.md` and
   `test_adaptive_dev.py`. Orchestrator sync: `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: `test_wave_dispatch_guidance.py` pins the planning-worker ordering line by its new
   wording; the adaptive test checks "coordination" instead of "delegation" because the line now says it.
3. Checks run and results: `uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution
   packages/devkit-spec/tests/integration/bundles/spec packages/devkit-adaptive/tests/integration/bundles -q` 1636
   passed, 1 skipped; leaves ran ruff format/check, pyright on the four dist sources (0 errors) and
   `devkit rules check --phase hygiene` on each edited asset (0 warnings). Union inspection: every changed path is in
   the admitted union and HEAD was unchanged; attribution is union-only (emulated host).
4. Remaining issues: contract markers for the new rules warn `DOCS_RULE_UNRESOLVED` until the Living Spec rules are
   written at `living-spec-draft`.
5. Next-wave inputs, disposition and any user question: T-02 may register `context_prerequisite = false`; no user
   question.

### Wave 2 / attempt 1 — green

Starting HEAD `d3aac00db`; observed base `f5a816c0e`; task T-02.

1. Changes by file and task: T-02 `bundle.toml` and new `skills/orchestration/SKILL.md` of the `docs` bundle, new
   `test_orchestration_skill.py` and `test_distribution.py` (marker scan covers `skills`), `packages/devkit-docs/README.md`,
   `guides/install/bundle-recommendations.md` and the `devkit` bundle's `instructions/resource-kinds.md`. Orchestrator
   sync: `AGENTS.md` (sync output) and `.devkit/installation.json` (sync output); the projections under `.claude/` and
   `.agents/` are ignored.
2. Plan deviations and reasons: the other-skill-id check rejects hyphenated ids anywhere and every id in reference
   forms (code span, `/id`, `$id`, `skills/id`), because the anchor "research and review to subagents" holds the word
   `review`, which is also `devkit-starter`'s skill id, and the word names no skill there; the guide's `docs` row also
   lists the skill, as it lists `docs:core` contents.
3. Checks run and results: `uv run --frozen pytest packages/devkit-docs/tests/integration/bundles/docs -q` 97 passed;
   leaf ran `devkit bundle validate` on the docs bundle (exit 0), `test_guide_bundle.py` 10 passed, hygiene rules check
   on the skill, instruction, README and guide (0 warnings), ruff and pyright on the tests (clean);
   `uv run --frozen devkit sync --check` exit 0 after the orchestrator sync. Union inspection: every changed path is in
   the admitted union or the orchestrator's own `docs/` and `reconcile.md` edits; HEAD was unchanged.
4. Remaining issues: none.
5. Next-wave inputs, disposition and any user question: no later wave; review and Living Spec follow. No user
   question.
