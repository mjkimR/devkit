---
id: PROP-orchestration-reply-style
title: Move lightweight reply guidance into orchestration stance and retire response-style bundle
summary: "Move lightweight user-facing reply guidance into the shared orchestration stance and retire the opt-in response-style catalog bundle without a migration path. Removes the AGENTS.md pointer overhead while keeping user-facing orchestrators concise and structured."
status: reviewing
created_at: 2026-12-12
target_area: capabilities/distribution/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - capabilities/distribution/
    - docs/decisions/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/
    - bundles/devkit-essential/tests/integration/bundles/essential/
    - bundles/devkit-catalog/
    - extensions/devkit-dispatch/src/devkit_dispatch/bundles/orchestrate_codex/
    - packages/devkit-spec/tests/integration/bundles/spec/test_maintained_inventory.py
    - tests/e2e/smoke.sh
    - guides/
    - docs/development/reference/
    - .devkit/config.toml
    - AGENTS.md
  excludes:
    - packages/devkit-dist/src/
    - packages/devkit-agt/src/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-orchestration-reply-style] Move lightweight reply guidance into orchestration stance and retire response-style bundle

## 1. Background & Hypothesis

The opt-in `response-style` bundle (`bundles/devkit-catalog/src/devkit_catalog/response_style/bundle/bundle.toml:1-19`, registered in `bundles/devkit-catalog/pyproject.toml:12` and governed by `CAP-DIST-content-packages` §5 and `ADR-response-style`) currently deploys two assets:

1. A ≤300-byte `guidance` pointer (`bundles/devkit-catalog/src/devkit_catalog/response_style/bundle/guidance/response-pointer.md:1`) inserted into the project's root `AGENTS.md` (for example, `AGENTS.md:62`).
2. A Jinja skill (`bundles/devkit-catalog/src/devkit_catalog/response_style/bundle/skills/response-style/SKILL.md.jinja:1-29`) parameterized by `variables.language` (`default_from = "presentation.language"`).

Because the pointer sits in root `AGENTS.md`, every agent in the project—including non-user-facing subagents that already return structured contracts—carries that standing prompt overhead and triggers a separate skill read. Furthermore, because the bundle includes a `guidance` asset, it cannot be installed under `--global` (`CAP-DIST-global-scope`, `docs/capabilities/distribution/CAP-DIST-global-scope.md:56-62`).

Meanwhile, user-facing orchestrators already share `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md:1-14`, which `spec-delegate`, `spec-orchestrate`, and `adaptive-dev` read as their base stance and which `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md:10-22` carries byte-identically (`CAP-DIST-essential-bundle#one-stance-source`, enforced by `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py:35-40`), with `orchestrate` marked `global_eligible = true` (`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml:50-55`).

**Hypothesis**: Placing concise, lightweight user-facing reply guidance inside the shared orchestration stance and retiring the `response-style` bundle outright eliminates `AGENTS.md` prompt bloat and skill-read indirection while still giving user-facing orchestrators initial reply formatting guidance, including in `--global` setups. Because reply formatting is a low-severity readability preference rather than a hard gate, a lightweight initial hint is proportionate.

**Agreed intake constraints**:

- **Target placement**: Put the lightweight reply guidance in the shared orchestration stance (`orchestration.md`, carried into `orchestrate/SKILL.md`), not in `AGENTS.md`.
- **Clean retirement**: Retire `response-style` by direct removal with no automatic upgrade or migration path for existing consumers (matching the `maintenance` bundle retirement precedent in `bundles/devkit-catalog/tests/integration/bundles/test_bundles.py:43-45`).
- **Keep `presentation.language` intact**: `presentation.language` and manifest `default_from = "presentation.language"` in `devkit-dist` remain untouched, as approval-copy/MCP localization and the manifest contract still use them.

## 2. Technical Spike Questions

- **Q1. Reply format shape and subagent scoping in `orchestration.md`**: What concise wording should the reply section use (keep `→ **Core sentence.** Supporting explanation` vs. a simpler conclusion-first and facts/decisions rule set), and how should it be scoped to direct user replies so workers reading `orchestration.md` (`planning-worker`, `development-worker`, under `"If another agent started you"`) retain their structured internal return contracts?
- **Q2. Conversation language wording**: Should the lightweight reply section omit language instructions altogether, or keep a single short clause to follow the language of the user's request?
- **Q3. `orchestrate-codex` alignment**: `extensions/devkit-dispatch/src/devkit_dispatch/bundles/orchestrate_codex/bundle/skills/orchestrate-codex/SKILL.md:135-144` already defines `## 7. Present the result` independently without reading `orchestration.md`. Should it stay unchanged or align its presentation preference with `orchestration.md`?
- **Q4. Test fixtures and documentation examples replacing `response-style`**: Which replacement examples should be used in `CAP-DIST-sync-and-transactions` (`docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md:575,628-649`), `docs/development/reference/host.md:37-39`, `docs/development/reference/distribution.md:411-413`, `guides/INSTALL_GUIDE.md:254`, and `tests/e2e/smoke.sh:357-398`? Should synthetic `"response-style"` fixture names in `packages/devkit-dist/tests/integration/features/distribution/test_local_config.py:290-313` and `packages/devkit-agt/tests/integration/features/rules/engine/test_project.py:437` stay as synthetic test bundles or be renamed?

## 3. Proposed Design & Impact

- **Shared orchestration stance (`devkit-essential`)**:
  - Add a short, user-facing reply-format section to `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md` and carry the same text byte-identically into `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md` (`CAP-DIST-essential-bundle#one-stance-source`).
  - Update `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py:137-160` and `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py:35-40` (note: `test_the_skill_carries_the_stance_document_byte_identically` currently asserts `carried.rstrip().endswith(b"instead of redoing it.")`, which will need updating when the new section is appended).
  - Keep `orchestration.md` free of skill names, spec terms, and document IDs (`CAP-DIST-essential-bundle#orchestration-stance-wording`).
- **Retire `response-style` (`devkit-catalog`)**:
  - Remove `bundles/devkit-catalog/src/devkit_catalog/response_style/` and its entry point in `bundles/devkit-catalog/pyproject.toml:12`.
  - Replace `test_response_style_deploys_configured_language` and `test_response_style_has_one_bounded_guidance_pointer` (`bundles/devkit-catalog/tests/integration/bundles/test_bundles.py:48-92`) with a retirement assertion mirroring `test_the_maintenance_bundle_is_retired` (`:43-45`).
  - Provide no automatic migration or one-sync cleanup path; consumers remove `response-style` from `.devkit/config.toml` and re-sync.
- **Living Spec, ADR, repository config, and docs**:
  - Supersede `ADR-response-style` with a new ADR recording the retirement of `response-style` and the move of lightweight reply guidance to `orchestration.md`.
  - Update `CAP-DIST-content-packages` §5 (`docs/capabilities/distribution/CAP-DIST-content-packages.md:162-202`), `CAP-DIST-essential-bundle` (`docs/capabilities/distribution/CAP-DIST-essential-bundle.md:54-70`), and `CAP-DIST-sync-and-transactions` (`docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md:575,628-649`).
  - Update `packages/devkit-spec/tests/integration/bundles/spec/test_maintained_inventory.py:16`, `tests/e2e/smoke.sh:357-398`, `bundles/devkit-catalog/README.md:19,36,43,54`, `guides/INSTALL_GUIDE.md:254`, `guides/install/bundle-recommendations.md:48`, and `docs/development/reference/host.md:37-39` / `docs/development/reference/distribution.md:411-413`.
  - Remove `response-style` from this repository's `.devkit/config.toml` and run `uv run devkit sync` so `AGENTS.md:62` and `.devkit/managed/response-style/` are cleaned up.
- **Optional (`Q3`)**: Update `extensions/devkit-dispatch/src/devkit_dispatch/bundles/orchestrate_codex/bundle/skills/orchestrate-codex/SKILL.md` if Planning chooses alignment.

## 4. Lifecycle & Retirement Criteria

- **Completion**: Hand off to `sdd-spec-feature` after `Q1`–`Q4` are settled, the superseding PADR and `target-docs.md` updates are prepared, and `plan-accept` passes.
- **Rejection**: If Planning concludes that keeping a project-wide `AGENTS.md` response style (or separate bundle) is preferable, delete this proposal on the base checkout (recording a decision if lasting) and discard `plan-orchestration-reply-style`.
