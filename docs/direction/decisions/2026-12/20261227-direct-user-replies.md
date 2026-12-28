---
id: ADR-direct-user-replies
title: "Keep direct reply advice in the orchestration stance"
summary: "For direct replies, we put concise outcome-first advice in the stance to avoid an instruction on every task, accepting loss of a project-wide default and explicit removal for existing installations."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-response-style
  - ADR-response-style-adaptive-replies
  - ADR-response-style-guidance-budget
  - ADR-response-style-measurement
  - ADR-response-style-source-selection
  - ADR-orchestration-replies
supersedes: [ADR-configuration-language-and-rendering]
---

# [ADR-direct-user-replies] Keep direct reply advice in the orchestration stance

## 1. Context & Problem Statement

Selecting a style bundle puts a read instruction in every agent's root guidance, including workers with fixed
return contracts. Guidance assets are ineligible for global selection. The orchestration stance already has a
shared source and a byte-checked copy in a globally eligible skill. Unlike the old template, both are static.

## 2. Decision Drivers

- Preserve meaning and required formats, adapt depth to the request, keep a portable bundle, and give users clear
  scope and verification in work reports.
- Avoid rules that confuse a subjective presentation preference with an objective quality guarantee.
- Keep portable asset behavior and a bounded prompt budget. Change a shared contract only when the missing
  always-loaded information causes a measured failure before ordinary skill discovery can address it.
- Use reviewable examples, distinguish illustrations from observations, and keep verification proportionate to a
  response-style bundle change.
- Use relevant first-party instructions, established projects, observable maintenance, diverse response goals,
  traceable pins and original expression. Keep source-practice claims separate from measured effectiveness.

- Remove the standing instruction and per-reply skill lookup.
- Preserve required formats and information needed to act.
- Keep one preference across stance readers without adding runtime configuration.
- Make the cost to existing installations explicit.

## 3. Considered Options

### Response style for adaptive agent replies (ADR-response-style)

#### Reply format

- **Retain every visual rule and polish wording**: small edit; preserves the rigid presentation without testing its
  need. Rejected.
- **Select several source-inspired presets**: exposes preferences; adds configuration and review combinations without
  a demonstrated need. Rejected.
- **One style with conclusion-first, arrow-marked core sentences and explicit exceptions** (retired): consistent
  ordinary replies with adaptable depth and preserved output contracts; a user preference requiring example-based
  review, with no universal quality gain claimed.

#### Guidance budget

- **Keep one <=300-byte pointer and the discoverable skill** (retired): existing supported contract, smallest change;
  does not assume complete long-session retention.
- **Raise the limit for all bundles**: simple validator change; unmeasured aggregate context growth. Rejected.
- **Add a per-bundle exception**: limits the immediate relaxation; new manifest policy and exception maintenance.
  Rejected.
- **Split one instruction across fragments**: existing syntax may allow more text; evades the intended budget without
  evidence. Rejected.

#### Measurement

- **Source survey alone**: establishes published practices; does not show the proposed text or any local behavior.
  Rejected.
- **Authored examples plus normal implementation verification** (retired): a concrete design and evidence that its
  text is deployed correctly; does not measure reader comprehension or model-wide quality.
- **Repeated live benchmark and scorer**: observations for the selected cohort; more collection/setup cost, and proxy
  scores still do not settle preference. Rejected.

#### Source selection

- **Highest-star repositories only**: recognizable projects; stars do not measure style effectiveness or expose actual
  instructions. Rejected.
- **Arbitrary rule/AGENTS collections**: broad coverage; weak provenance, duplicated opinions and uncertain default
  behavior. Rejected.
- **Relevant established prompt sources plus official guides** (retired): auditable source practice and contrasting
  intent types; needs source and ancestry checks, with no automatic quality guarantee.

### Scope reply guidance to direct orchestration (ADR-orchestration-replies)

- Keep the bundle and shorten its pointer. Consumers retain language overrides, but every reader still receives
  the instruction and global selection still fails.
- Remove only the pointer. Existing projects keep a selectable skill, but guidance now depends on discovery and
  the separate template and inventory still need maintenance.
- Move a short preference into the stance and retire the bundle (selected). The common text reaches direct
  orchestrators without extra discovery. Existing consumers must deselect the bundle and lose its defaults.

## 4. Decision Outcome

### Reply guidance and removal

- The catalog retires the bundle, its language variable and pointer without automatic migration. Explicit
  removal uses the existing teardown path in `CAP-DIST-content-packages`. (ADR-orchestration-replies)
- The stance limits reply advice to direct user work and preserves explicit user instructions, required formats
  and artifact-only returns. (ADR-orchestration-replies) → `CAP-DIST-essential-bundle#direct-replies`
- Guidance puts the outcome first and preserves essential facts and requested depth without repetition or
  reduced verification. (ADR-orchestration-replies) → `CAP-DIST-essential-bundle#reply-content`
- To avoid long blocks of prose, the stance favors short bullets for several distinct points and allows plain
  sentences for short answers. It imposes no fixed marker, bolding or universal list format.
  (ADR-orchestration-replies) → `CAP-DIST-essential-bundle#ordinary-layout`
- The stance omits any conversation-language directive or prompt. Deliverables retain task and repository
  language requirements. (ADR-orchestration-replies) → `CAP-DIST-essential-bundle#language-scope`
- Shared placement avoids an extra standing instruction. The ordinary guidance limit and presentation resolver
  keep their existing owners. Review uses original wording and checks deployed text without claiming a measured
  effect on model behavior. (ADR-orchestration-replies)

Supersedes in part `ADR-configuration-language-and-rendering`: the response-style conversation behavior for `auto` and its opt-in and explicit override commitments in Presentation language preference, plus the response-style override, documentation and conversation alignment claims in Consequences.

## 5. Consequences

### Direct replies

Stance readers get the same advice in a project or through global skill invocation. Other sessions lose the
project-wide default. Host and project instructions determine the conversation default. The stance does
not infer one from the request. The `presentation.language` setting still governs approval text and remains
available to templates through `default_from`.
Consumers with a deployed selection must remove it explicitly. Restoring the old contract after release would
require publishing the bundle again and users selecting it again.

### Trade-offs of the retired bundle

- **Negative / Risks**:
  - Shorter text cannot remove mandatory workflow fields, tables, numbers or risks. Writing rules describe form;
    workflow and user requirements supply required content. Facts, required formats and workflow reports cannot be
    waived by style preference.
  - Report a reviewed rewrite and the checks actually performed, rather than an unverified quality gain.
  - Smaller but directly relevant gptme qualifies; the higher-star Cline remains a reserve because its production
    prompt path was not confirmed. Goose supplies a minimal-style contrast rather than a vote for brevity. Missing
    reuse terms restrict source-expression reuse but do not create an evidence claim or implementation requirement.
- **Follow-ups**:
  - Development changes the bundle and existing deployment assertions, stays in the response-style bundle, its
    existing deployment checks and review materials, and reflects the behavior in `CAP-DIST-content-packages`.
  - Required report fields stay intact. Rewriting the shared distribution guidance contract or changing workflow
    report schemas is outside this direction; a necessary report-schema change would be separate work.
  - There is no additional approval gate, headless-launcher implementation or automatic style-selection rule.

## 6. Confirmation

Check `CAP-DIST-essential-bundle#one-stance-source`, the direct reply rules, the catalog retirement test and
installed-wheel smoke. Exercise explicit removal and verify the managed block, selection and receipt. Review
a short plain answer and a multi-point update with optional bullets against explicit instructions and required
formats. Check for any fixed ordinary layout, conversation-language directive or prompt. Verify deliverable constraints and inspect the unchanged
language resolver tests.
