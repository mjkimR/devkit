---
id: PROP-adaptive-experiments
title: Use experiments to redirect adaptive development
summary: "Use small trials and open-source evidence to change course during implementation, preserve the strongest working result and verify it in use."
status: reviewing
created_at: 2026-12-18
target_area: capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-adaptive-development-overhaul
boundaries:
  owns:
    - packages/devkit-adaptive/
    - docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    - docs/usecases/delivery/UC-advance-an-idea.md
  excludes:
    - packages/devkit-spec/
    - docs/capabilities/delivery/CAP-DLV-deep-research.md
task_kind: feature
workflow: sdd-proposal
---

# [PROP-adaptive-experiments] Use experiments to redirect adaptive development

## 1. Background & Hypothesis

Adaptive development already bounds experiments and allows reconstruction within the agreed goal
(`docs/capabilities/delivery/CAP-DLV-adaptive-development.md:91-101`). Its repair guidance changes
strategy when retries yield no new evidence
(`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/evidence-and-iteration.md:26-28`).

A working implementation can still miss the goal. We expect better results when the Host tests the
assumption most likely to change the next decision, learns from open-source implementations and
can reopen research even after implementation starts.

## 2. Technical Spike Questions

- How can the Host cheaply distinguish a real gain from benchmark noise or a narrower workload?
- Which evidence justifies adapting an upstream technique, taking a dependency or keeping the local design?
- What minimum information lets a resumed task avoid a failed approach while recognizing a reason to retry it?

## 3. Proposed Design & Impact

When uncertainty affects the next implementation choice, look for a relevant upstream design, issue,
test or benchmark. Try the cheapest comparison that can change the decision. Keep the strongest verified
version recoverable while exploring. If the evidence contradicts the plan, change the method and retest
the retained result against the same goal. Clear changes can proceed directly to implementation.

For example, suppose a user wants faster repository search without losing matches. A trial with an
open-source search tool shows that matching is fast but file enumeration dominates elapsed time. Study
its directory traversal strategy. Try pruning directories locally and replay the same queries. If a
nested ignore rule hides valid files, keep the earlier correct version, preserve the failing example
and investigate a traversal library. Compare its maintenance and licence obligations before adoption.
Exercise the chosen solution through the actual search command and verify both elapsed time and match sets.

Stop a trial at its bound. Continue with a distinct useful test while resources permit. When another
trial is unlikely to change the choice, verify the best retained implementation and explain any shortfall
and what evidence would justify another attempt. Keep only facts relevant to current decisions and resume.

## 4. Lifecycle & Retirement Criteria

Demonstrate a mid-implementation change of strategy, rejection of a faster but incorrect candidate,
resumption without repeating a disproved assumption and a direct change requiring no experiment.
Keep goal negotiation, agent topology and standalone research outside this change. Retire the draft
through normal handoff or rejection.
