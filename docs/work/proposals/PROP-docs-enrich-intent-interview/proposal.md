---
id: PROP-docs-enrich-intent-interview
title: Ask about recurring choices during document enrichment
summary: "Help people explain consequential choices that clear behavior leaves open while keeping the interview short and optional."
status: reviewing                         # draft | reviewing | accepted
created_at: 2026-12-31
target_area: behavior/capabilities/distribution/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/
    - bundles/devkit-essential/tests/integration/bundles/essential/
    - bundles/devkit-essential/README.md
    - guides/install/bundle-recommendations.md
  excludes:
    - docs/direction/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-docs-enrich-intent-interview] Ask about recurring choices during document enrichment

**Purpose.** Maintainers using `kit-docs-enrich` should be able to explain which human choices should guide future
work even when the current behavior is clear. The skill should ask only about consequential gaps and make them easy
to answer or skip. A review that leaves those choices hidden or asks people to reconstruct every detail misses the goal.

## 1. Background & Hypothesis

`CAP-DIST-essential-bundle` rules 87–98 cover focused review, evidence, open questions and edit authority.
The Intent check traces an existing choice and rejects behavior alone as proof
(`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md:55-59`).
A maintainer can still know exactly what an import does without knowing which trade-off should survive a redesign.
For example, rejecting an entire file on one invalid row could protect consistency at the cost of extra retries.
Only the person responsible can confirm whether that cost is acceptable for future imports.

## 2. Technical Spike Questions

Planning should settle how to prioritize questions within the existing review limit and when to stop follow-ups.

## 3. Proposed Design & Impact

Within the selected focus, check the relevant sources and prior decisions before asking about Intent.
Ask proactively when a recurring choice could change future work and the evidence leaves it open.
Skip settled choices and low-impact details. Borrow the interview approach from Adaptive discovery while keeping
the skill usable on its own.

Start with the situation and what is at stake. Give a reasoned recommendation and explain each option's impact
and who bears its cost. Allow a free answer or a skip for one item, a topic or the entire interview.
Use the answer to narrow any follow-up. Leave skipped or unanswered choices open.

Separate a person's explicit answer for later cases from authorization to edit.
Preserve the existing review and verification steps. Align the skill, capability, user guidance and tests.

## Non-Goals

Exclude automatic invocation, changes to Adaptive discovery, new runtime dependencies and changes to Knowledge curation.

## 4. Lifecycle & Retirement Criteria

Verify that a clear implementation with a consequential open choice prompts a focused question.
Repeat with a governing answer and check that the skill skips it.
Exercise free answers, each skip scope and an answer given without edit permission.
Check that the standalone skill respects the same boundaries.
