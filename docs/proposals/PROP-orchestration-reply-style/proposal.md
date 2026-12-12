---
id: PROP-orchestration-reply-style
title: Move lightweight reply guidance into orchestration stance and retire response-style bundle
summary: "Scope short reply guidance to user-facing orchestrators. Retire the response-style selection, root pointer and configured conversation default without automatic migration, preserving presentation language for approval text and opt-in templates."
status: reviewing
created_at: 2026-12-12
target_area: capabilities/distribution/
priority: medium
size: M
planning_effort: medium
dev_effort: high
boundaries:
  owns:
    - capabilities/distribution/CAP-DIST-content-packages.md
    - capabilities/distribution/CAP-DIST-essential-bundle.md
    - capabilities/distribution/CAP-DIST-sync-and-transactions.md
    - docs/decisions/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md
    - bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py
    - bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py
    - bundles/devkit-catalog/src/devkit_catalog/response_style/
    - bundles/devkit-catalog/pyproject.toml
    - bundles/devkit-catalog/README.md
    - bundles/devkit-catalog/tests/integration/bundles/test_bundles.py
    - packages/devkit-spec/tests/integration/bundles/spec/test_maintained_inventory.py
    - tests/e2e/smoke.sh
    - guides/INSTALL_GUIDE.md
    - guides/install/bundle-recommendations.md
    - docs/development/reference/distribution.md
    - docs/development/reference/host.md
    - .devkit/architecture.toml
    - .devkit/config.toml
    - .devkit/installation.json
    - AGENTS.md
  excludes:
    - packages/devkit-dist/src/
    - packages/devkit-agt/src/
    - extensions/devkit-dispatch/
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-orchestration-reply-style] Move lightweight reply guidance into orchestration stance and retire response-style bundle

## 1. Background & Hypothesis

Projects selecting `response-style` load a pointer in root `AGENTS.md` that asks every reader to open a skill.
It also reaches workers with fixed return formats. Global installations cannot select its guidance asset.
The shared stance already reaches agents that read it before delegation and users invoking `/orchestrate`.

Move a short reply preference into that stance and remove the catalog selection and pointer outright.
This eliminates the standing instruction and separate read in projects that selected it. It adds guidance for
stance readers even where nobody opted into the old style. Ordinary sessions that never read the stance receive
no replacement. Availability at global scope requires selecting the relevant essential assets and reading or
invoking them. No reader-quality, prompt-token, host-retention or adherence improvement is assumed.

## 2. Technical Spike Questions

The placement, direct retirement without migration and preservation of `presentation.language` and
`default_from` are settled. The user decided both presentation questions under `ADR-response-style`.
The comparison and source checks are in [Planning evidence](materials/20261212-orchestration-reply-style-evidence.md).

- **Q1. Ordinary replies.** Lead with the conclusion and keep essential facts. Leave the layout open.
  Avoid long blocks of prose. A short answer can use plain sentences. Prefer short bullets for several
  distinct points. An arrow such as `→` is optional. Require no specific marker, bold text or list for
  every reply. Required formats still apply.
- **Q2. Language.** Leave the conversation default to host and project instructions. Omit any conversation-language
  directive from the stance. Add no prompt or fallback based on the request's language. Honor explicit user
  requests and keep task and repository language requirements for deliverables.
- **Q3. Separate dispatcher.** Keep `orchestrate-codex` unchanged. Its required result already leads with the
  outcome and retains worktree, head, verification and decisions. Copying this preference there creates drift.
- **Q4. Examples.** Use the synthetic `style` manifest from the inheritance tests only where an example needs a
  declared variable. Use `[presentation]` in installation instructions. Keep the two independent test fixtures
  that happen to use the retired name. Replace live inventory and smoke expectations as described below.

## 3. Proposed Design & Impact

### Planning decisions

1. Append one section in `orchestration.md` and carry it verbatim before `## Roster` in `orchestrate/SKILL.md`.
   Preserve every existing anchor and nested assignment limit. Use the following text.

   > ## Replies to the user
   >
   > Apply this section only when working directly with the user. Follow explicit user instructions and required
   > formats first. Return a requested artifact alone when asked. For deliverables, follow task and repository
   > language requirements.
   >
   > Lead with the result or what is still unknown. Keep necessary facts, conditions and risks. Match the
   > requested depth. Cut repetition without reducing the work or verification. Avoid long blocks of prose.
   > Plain sentences work for a short answer. For several distinct points, prefer short bullets.
   > An arrow such as `→` is optional.
   >
   > In work reports, distinguish finished and remaining work, state checks and limits, and end with any
   > decision the user needs to make.

2. Retire the catalog entry point, resource package and its `data_roots` entry in `.devkit/architecture.toml`.
   Change no feature edge. Remove the catalog recommendation, stale commands and test assumptions. Add no alias,
   warning implementation, migration, new preset, template, global guidance or configuration reader.
3. **Existing consumers.** In the installation guide, distinguish the following cases.
   - Configured selection present. Run `uv run devkit remove response-style` preferably before upgrading.
     The command also works after the entry point disappears.
   - Preset already deleted but deployment still in the receipt. While the provider still loads, run
     `uv run devkit sync`. The opt-in bundle is already unselected and `remove` would refuse.
     After provider loss, the receipt keeps it selected and plain sync fails with `SELECTION_INVALID`.
     Run `uv run devkit remove response-style` to drop that retained selection.
   - No selection or deployment, or explicitly opted out. Skip removal.

   Run `uv run devkit sync` after upgrading and verify with `uv run devkit sync --check`.
   Preserve unrelated selections and the catalog wheel. Valid unused bundle-variable tables can be pruned by
   their owners. Never remove `[presentation]` or user overrides as part of this change. Inspect conflicts,
   `ORPHAN_LEFT`, `OVERRIDE_RETAINED` and `OVERRIDE_ORPHANED` before claiming complete cleanup.
4. **This repository.** Run the same removal while the entry exists, then refresh the environment after the
   manifest and stance edits and sync. Commit the resulting shared selection, managed root block and receipt
   with the sources. Never edit generated files manually. Keep the ignored local configuration intact.
5. **Compatibility.** Plan Development at high effort. The published bundle and its configured conversation
   language disappear for external consumers. Flag this breaking change for the next minor release under
   `ARCH-07-deployment`. Leave release metadata, versioned handbooks and release execution outside this work.

### Development acceptance checks

- **AC-1.** Check the managed reply section against the agreed text. Verify the direct-user limit, conclusion
  first, essential facts, requested depth, brevity without reduced work or verification, and report content.
  Check that it prescribes no fixed layout, conversation language, request-language fallback or language prompt.
  Review a one-sentence answer and a work update with several distinct points. The text should discourage
  long blocks and favor short bullets for the update. Accept bullets with or without arrows. Verify that
  neither bold text, a specific marker nor a list is mandatory for every reply.
  Check an artifact-only request, a user-specified format or language, a deliverable with a required language
  and a fixed-format worker return. When the request and project default differ in language, verify that the
  stance leaves the default alone. Retain wording prohibitions and scope tests.
  Compare the complete carried bytes from `## Who orchestrates` through the reply section, replacing the old
  end assertion. Run essential integration tests including global eligibility.
- **AC-2.** The catalog retirement test checks both absent registration and absent resource directory. Confirm
  built-wheel discovery lists the remaining catalog entries, no retired skill or pointer appears, and the default
  managed stance includes the reply section. Keep the smoke discovery check that `jinja2` stays unloaded and
  `sync --check` passes. Drop the retired add/render/remove scenario. Run the maintained inventory tests and
  generic template, local config and rules snapshot tests to retain independent coverage.
- **AC-3.** Record removal in this worktree and exercise disposable deployments with and without the
  preset, both before and after provider loss. Verify the four cases in Planning decisions, including refusal
  on missing selection providers, receipt-only cleanup and repeat sync convergence. Check receipt selections, asset paths, native and managed files, and the managed
  pointer are clear for unchanged outputs. Check unrelated content remains. Verify edited outputs and overrides
  against existing ownership tests. Run lint, types, `just test-affected`, `just smoke`, rules and sync checks.
- **AC-4.** Reconcile `PROP-orchestration-reply-style-target`, promoted decision, reference pages, installation guide
  and catalog README. Search current install surfaces for stale promises. Historical records, explicit removal
  help, negative tests and synthetic fixtures may still name the bundle.

## 4. Lifecycle & Retirement Criteria

The user decisions on format and language are reflected in `PADR-orchestration-replies` and the rule drafts.
Acceptance and Development handoff remain separate Host decisions.
On rejection the Host follows the proposal rejection procedure. No production file changes in Planning.
