---
id: ADR-orchestration-replies
title: Scope reply guidance to direct orchestration
summary: "For user-facing replies, we move a short preference into the orchestration stance and retire the catalog bundle, to avoid a project-wide pointer and extra skill read, accepting explicit removal and the loss of a configured conversation default."
proposal: SPEC-orchestration-reply-style
supersedes: [ADR-response-style, ADR-configuration-language-and-rendering]
status: accepted
created_at: 2026-12-12
---

# [ADR-orchestration-replies] Scope reply guidance to direct orchestration

## 1. Context & Problem Statement

Selecting a style bundle puts a read instruction in every agent's root guidance, including workers with fixed
return contracts. Guidance assets are ineligible for global selection. The orchestration stance already has a
shared source and a byte-checked copy in a globally eligible skill. Unlike the old template, both are static.

## 2. Decision Drivers

- Remove the standing instruction and per-reply skill lookup.
- Preserve required formats and information needed to act.
- Keep one preference across stance readers without adding runtime configuration.
- Make the cost to existing installations explicit.

## 3. Considered Options

- Keep the bundle and shorten its pointer. Consumers retain language overrides, but every reader still receives
  the instruction and global selection still fails.
- Remove only the pointer. Existing projects keep a selectable skill, but guidance now depends on discovery and
  the separate template and inventory still need maintenance.
- Move a short preference into the stance and retire the bundle (selected). The common text reaches direct
  orchestrators without extra discovery. Existing consumers must deselect the bundle and lose its defaults.

## 4. Decision Outcome

- The catalog retires the bundle, its language variable and pointer without automatic migration. Explicit removal
  uses the existing teardown path in `CAP-DIST-content-packages`.
- The stance limits reply advice to direct user work and preserves explicit user instructions,
  required formats and artifact-only returns.
  → `CAP-DIST-essential-bundle` the **Direct replies** draft (MUST).
- Guidance puts the outcome first and preserves essential facts and requested depth without repetition
  or reduced verification.
  → `CAP-DIST-essential-bundle` the **Reply content** draft (MUST).
- To avoid long blocks of prose, the stance favors short bullets for several distinct points and allows
  plain sentences for short answers. It imposes no fixed marker, bolding or universal list format.
  → `CAP-DIST-essential-bundle` the **Ordinary layout** draft (MUST).
- The stance omits any conversation-language directive or prompt. Deliverables retain task and repository
  language requirements. → `CAP-DIST-essential-bundle` the **Language scope** draft (MUST).
- Shared placement avoids an extra standing instruction. The ordinary guidance limit and presentation resolver
  keep their existing owners. Review uses original wording and checks deployed text without claiming a measured
  effect on model behavior.

Supersedes in part `ADR-response-style`: all decisions on reply format, guidance budget, measurement and source selection for the retired bundle.

Supersedes in part `ADR-configuration-language-and-rendering`: the response-style conversation behavior for `auto` and its opt-in and explicit override commitments in Presentation language preference, plus the response-style override, documentation and conversation alignment claims in Consequences.

## 5. Consequences

Stance readers get the same advice in a project or through global skill invocation. Other sessions lose the
project-wide default. Host and project instructions determine the conversation default. The stance does
not infer one from the request. The `presentation.language` setting still governs approval text and remains
available to templates through `default_from`.
Consumers with a deployed selection must remove it explicitly. Restoring the old contract after release would
require publishing the bundle again and users selecting it again.

## 6. Confirmation

Check `CAP-DIST-essential-bundle#one-stance-source`, the direct reply rules, the catalog retirement test and
installed-wheel smoke. Exercise explicit removal and verify the managed block, selection and receipt. Review
a short plain answer and a multi-point update with optional bullets against explicit instructions and required
formats. Check for any fixed ordinary layout, conversation-language directive or prompt. Verify deliverable constraints and inspect the unchanged
language resolver tests.
