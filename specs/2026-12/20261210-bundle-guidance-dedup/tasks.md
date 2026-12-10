---
id: TASKS-bundle-guidance-dedup
spec: SPEC-bundle-guidance-dedup
plan: PLAN-bundle-guidance-dedup
---

# Task Breakdown: `SPEC-bundle-guidance-dedup` Deduplicate bundle guidance across bundles

## Wave 1
- [x] [T-01] devkit and harness bundles: one owner per rule, `content-snapshot` as a playbook, `resource-kinds` folded into `in-repo-bundle`, with tests and reference docs
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/`, `packages/devkit/src/devkit_agt/bundles/harness/bundle/`, `packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py`, `packages/devkit/tests/integration/bundles/harness/test_bundle.py`, `guides/install/existing-repository.md`, `docs/development/reference/distribution.md`, `guides/install/new-repository.md` (scope extension: user guide passage restates which skills the base installation projects, which the devkit content-snapshot playbook changes)
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py packages/devkit/tests/integration/bundles/harness/test_bundle.py_
  - _Exit-Check: uv run --frozen devkit bundle validate packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle_
- [x] [T-02] Generated guidance block: one managed-files line and a shorter bundle line, with tests and the capability
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/guidance_block.py`, `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`, `packages/devkit-dist/tests/integration/features/distribution/test_guidance_fragments.py`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
  - _Requirements: AC-02, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py packages/devkit-dist/tests/integration/features/distribution/test_guidance_fragments.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: uv run --frozen devkit sync --check_
- [x] [T-03] spec bundle: one owner each for the Codex sandbox rule, scope-extension format, accept/handoff sequence, playbook guard and envelope kinds; generic classification and isolated-execution text, with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec_
- [x] [T-04] docs bundle: one owner each for supersession, retire/archive, summary, steering and reference mechanics, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/tests/`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-docs/tests/integration/bundles/docs packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py_
- [x] [T-05] maintenance sweep: delegate link and CLI checks to `devkit rules check`, with tests
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/sweep/references/docs-drift.md`, `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py_
- [x] [T-06] starter and app-uiux-improve: drop the duplicate `review` skill and move the human usage guide out of the bundle tree, with tests and docs
  - **_Boundary**: `packages/devkit-starter/src/devkit_starter/bundle/`, `packages/devkit-starter/README.md`, `packages/devkit-starter/tests/integration/bundles/test_resources.py`, `packages/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/README.md`, `guides/bundles/app-uiux-improve.md`, `packages/devkit-catalog/README.md`, `packages/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py`, `packages/devkit-catalog/tests/e2e/bundles/app_uiux_improve/test_installed_consumer.py`, `docs/capabilities/delivery/CAP-DLV-uiux-improvement.md`, `docs/architecture/ARCH-05-2-components.md`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest packages/devkit-starter/tests packages/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py packages/devkit-catalog/tests/e2e/bundles/app_uiux_improve/test_installed_consumer.py_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD: 77a0e104e3791a8a0e6db0f92e3ebd8456c7e8a9. Observed base: main at 5c535d878. Tasks: T-01, T-02, T-03, T-04, T-05, T-06.

1. Changes by file and task: T-01 the devkit bundle (`AGENTS.md`, `bundle.toml`, `instructions/consumption.md`, `instructions/in-repo-bundle.md`, new `playbooks/content-snapshot/SKILL.md`, removed `instructions/content-snapshot.md` and `instructions/resource-kinds.md`), harness `harness-consumption.md` and `harness-assets.md`, `test_guide_bundle.py`, harness `test_bundle.py`, `guides/install/existing-repository.md`, `docs/development/reference/distribution.md`. T-02 `guidance_block.py`, `test_guidance_block.py`, `test_guidance_fragments.py`. T-03 14 spec bundle files and 8 spec test files. T-04 8 docs bundle files (including `seed/docs/decisions/README.md`) and 6 docs test files (including `test_orchestration_skill.py` and new `test_rule_guide_ownership.py`). T-05 `docs-drift.md`, `test_sweep_playbook.py`. T-06 starter `bundle.toml`, removed `skills/review/SKILL.md`, starter `README.md`, `test_resources.py`, moved the app-uiux-improve guide to `guides/bundles/app-uiux-improve.md`, catalog `README.md`, `test_app_uiux_improve.py`, the app-uiux-improve `test_installed_consumer.py`, `CAP-DLV-uiux-improvement.md`, `ARCH-05-2-components.md`. Orchestrator sync outputs: `AGENTS.md` (sync output), `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: T-02 left `CAP-HARN-agent-guidance.md` unchanged because it quotes no rendered line; the restated block shape lives in `CAP-DIST-workspace-ownership` and `ARCH-08-2-resource-taxonomy`, reflected at `living-spec-draft`. T-05 kept a narrowed hand check for anchors, paths and project commands because the rules check only relative link targets and `devkit` citations. T-03 kept the scope-extension record format in `worker-records.md` and the tier definition in the `development-worker` contract (two rules, one owner each), and left `backlog.md.jinja` and `workflow-signals.md` unchanged because neither restates the accept-plan sequence. T-04 also trimmed the seeded decisions README, a third supersession copy, and retargeted `test_orchestration_skill.py` off the removed starter `review` skill.
3. Checks on the combined tree: every declared exit passed (868 targeted tests, `devkit bundle validate` of the devkit bundle); `just lint-check` exit 0; `just check` exit 0; `just test-affected` partial selection, 5164 passed, 1 skipped, exit 0; `uv run devkit rules check` errors=0; `uv run devkit sync --check` in sync; `git diff --check` clean.
4. Remaining issues: none; no expected failures carried.
5. Next-wave inputs: none; final declared wave, disposition green; no user question.
