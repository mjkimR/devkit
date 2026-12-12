---
id: SPEC-orchestration-reply-style
title: Move lightweight reply guidance into orchestration stance and retire response-style bundle
summary: "Scope short reply guidance to user-facing orchestrators. Retire the response-style selection, root pointer and configured conversation default without automatic migration, preserving presentation language for approval text and opt-in templates."
status: in-progress
created: 2026-12-12
related_capabilities: [CAP-DIST-essential-bundle, CAP-DIST-content-packages, CAP-DIST-sync-and-transactions]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-orchestration-reply-style] Move lightweight reply guidance into orchestration stance and retire response-style bundle

## 1. Problem Statement & Motivation

Handed off from proposal PROP-orchestration-reply-style on 2026-12-12.
- **Preserved Materials**: `docs/materials/2026-12/20261212-orchestration-reply-style`
- Target Docs Blueprint: `PROP-orchestration-reply-style-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

Projects selecting `response-style` load a pointer in root `AGENTS.md` that asks every reader to open a skill.
It also reaches workers with fixed return formats. Global installations cannot select its guidance asset.
The shared stance already reaches agents that read it before delegation and users invoking `/orchestrate`.

Move a short reply preference into that stance and remove the catalog selection and pointer outright.
This eliminates the standing instruction and separate read in projects that selected it. It adds guidance for
stance readers even where nobody opted into the old style. Ordinary sessions that never read the stance receive
no replacement. Availability at global scope requires selecting the relevant essential assets and reading or
invoking them. No reader-quality, prompt-token, host-retention or adherence improvement is assumed.

## 2. User Stories

- **US-1** As a direct user I want the result first and short points for distinct findings while retaining requested formats and all facts needed to act.
- **US-2** As a project owner I want to remove the catalog selection and pointer while keeping unrelated selections, personal preferences and owned files.

## 3. Non-Goals

- **Scope Excluded** No automatic migration, alias, conversation default, language prompt, dispatcher or worker contract change, CLI or resolver change, release or new always-loaded instruction.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Direct replies in both stance copies
- **Given** the managed stance and the opt-in orchestration skill
- **When** comparing from `## Who orchestrates` through the final reply paragraph
- **Then** the bytes match before the roster and one direct-user section contains the agreed text below, preserving existing anchors, wording restrictions and assignment limits.

### [AC-02] Catalog retirement
- **Given** a fresh installation from wheels
- **When** discovering bundles and syncing defaults
- **Then** six catalog entries remain, no response-style registration, source package, managed skill or root pointer remains, discovery leaves Jinja unloaded and the default stance contains the reply section.

### [AC-03] Explicit cleanup
- **Given** clean deployments with or without the preset and provider
- **When** following the removal cases below
- **Then** missing-provider sync refuses with `SELECTION_INVALID`, provider-present receipt-only removal refuses an unselected bundle, and correct cleanup clears all style outputs, selection and receipt references with zero repeat sync actions. Other selections, project content and existing override and edit protections remain intact.

### [AC-04] Consumer instructions
- **Given** current guides, catalog README and the targets in `PROP-orchestration-reply-style-target`
- **When** checking against `ADR-orchestration-replies` and the deployed inventory
- **Then** zero live installation recommendations or configured conversation promises remain. The guide covers all four cleanup cases and distinguishes retained presentation settings.

## 5. Acceptance Details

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

#### Development acceptance checks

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
