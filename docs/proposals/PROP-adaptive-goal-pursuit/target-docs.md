---
id: PROP-adaptive-goal-pursuit-target
title: Target Living Spec Structure for PROP-adaptive-goal-pursuit
status: draft
proposal: PROP-adaptive-goal-pursuit
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] PROP-adaptive-goal-pursuit: Pursue ambiguous goals through verified outcomes

## 1. System Capabilities Plan (docs/capabilities/)

In `CAP-DLV-adaptive-development`, retain the user decision boundary in
`CAP-DLV-adaptive-development#changed-direction` and draft these rules.

1. **Goal clarification**: Replaces **Adaptive clarification**. WHEN the user delegates an outcome,
   the Host MUST recover known constraints and authority, resolve factual questions independently
   and ask only for consequential decisions that require the user. The Host SHOULD revisit dependent
   choices as evidence changes and continue authorized work that does not depend on a pending answer.
2. **Outcome evidence**: WHEN pursuing an outcome, the Host MUST keep the original intent distinct
   from provisional measures, identify a representative success check and establish a baseline where
   available. Revised measures MUST preserve the original target and disclose any lost comparability.
3. **Goal pursuit**: WHILE the outcome remains unmet and a useful authorized action is available
   within limits, the Host SHOULD continue beyond an intermediate result. On pause the Host MUST
   retain the best verified result, unresolved dependencies and next action in current context. On
   completion or exhaustion of available options the Host MUST compare actual evidence with the
   requested outcome, disclose gaps and distinguish resource limits from demonstrated infeasibility.

## 2. Use Cases Plan (docs/usecases/)

Extend `UC-advance-an-idea` steps 4–7 to repeat for a delegated outcome. Cover a changed technical
approach after interruption, a user decision needed before relaxing a constraint, a misleading
success measure and a partial result at the spending limit. A bounded action remains sufficient when
the user asks for that action alone.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

Keep coordination with the Host. No new service, lifecycle or persistent decision structure is proposed.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Update adaptive development guidance, examples and bundle tests. Reuse the checkpoint in
`CAP-DLV-adaptive-development#current-context-record` without imposing new headings or CLI flags.

## 5. System Before & After Comparison (Before & After)

The action in `docs/usecases/delivery/UC-advance-an-idea.md:36–39` becomes repeatable until the
requested outcome is verified or the Host can explain a concrete limit.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Stable user authority and constraints | `CAP-DLV-adaptive-development#changed-direction` | Check that relaxing correctness requires a user decision. |
| Design | Host guidance only, no new runtime mechanism | `CAP-DLV-adaptive-development#adaptive-clarification` | Replace the rule and replay both request sizes. |
| Operations | Recovery still uses existing current context | `CAP-DLV-adaptive-development#current-context-record` | Resume with a fresh Host and reproduce the retained result. |
