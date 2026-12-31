---
id: PROP-proposal-outcome-scenario-target
title: Target Living Spec Structure for PROP-proposal-outcome-scenario
status: draft
proposal: SPEC-proposal-outcome-scenario
created_at: 2026-12-31
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md
---

# Checking the proposed result from the caller's starting point

## 1. Capability drafts

### CAP-DLV-proposal-planning

1. **Purpose checked from the starting conditions**: Replaces **Purpose compared before the turn ends**.
   WHEN a Planning turn ends at any effort, the Planning runner MUST have compared the finished
   proposal with its purpose, tracing one representative acceptance scenario from the caller's
   starting conditions when a missing prerequisite could change the outcome.
   Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`.
   Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`

### CAP-DLV-delivery-roles

1. **Challenge the path to the result**: Replaces **Purpose challenge**. The Challenger role file MUST
   direct the reviewer to judge whether delivery as written gives the intended people the stated
   improvement, testing the scenario without prepared inputs the caller could lack.
   A proposal without a purpose remains a finding.
   Evidence: `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`.
   Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`

## 2. Use cases and interface

Keep the steps of `UC-plan-and-hand-off-a-proposal`. Reuse the acceptance text preserved by
`CAP-DLV-proposal-handoff` §4.2.
No new field, screen, command, envelope, approval or mandatory role.

## 3. Architecture and decisions

The role and envelope ownership in `ARCH-04-1-ecosystem-boundaries` stays intact. The Challenger
returns findings and the runner writes the record. No component, dependency or runtime changes.
Keep the discretion and attention priorities in `ADR-delegated-work-control` §4 and the comparison
rules in `ADR-bidirectional-planning-criticism` §4. Both prompts can change locally. No PADR needed.

## 4. Guidance and verification

In `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, extend the existing
purpose instructions. Suggested wording follows. Retain the final comparison in Planning step 5
and the existing severity, missing-purpose and milestone directions in Challenger item 7.

**Planning, before the question round** in `skills/spec/references/planning.md`

> If the caller could lack a needed input or permission, keep that condition in one acceptance
> scenario. Trace it to the first useful result. Where can the caller get what is missing?
> Flag any unproven step and what a routine fallback costs. Recheck the original case after a fix.

**Challenger, item 7** in `roles/challenger.md`

> Remove prepared inputs the caller could lack. Can they still reach the promised result?
> Credit a safe refusal for the protection it proves.

Keep the existing rule names and IDs on delivery. Extend the contract assertions in
`packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`
and `packages/devkit-development/tests/integration/bundles/spec/test_role_contracts.py`.
Preserve existing assertions and check the prompts at their points of use. Verify the judgments
separately by AC-01 through AC-03. A passing wording test alone cannot show what a reviewer notices.

## 5. Before and after

| Decision | Existing question | Additional evidence when the answer depends on an input |
| --- | --- | --- |
| Planning | Would the finished design achieve the purpose? | Where can the caller get that input before the first useful result? |
| Challenge | Would delivery give the intended people the improvement? | Does the example still work after removing facts the caller has lost? |

## 6. Formal responsibility impact and maintenance

| Responsibility | Bounded reason for leaving it unchanged | Statement owner and verification |
| --- | --- | --- |
| Domain | The draft and its ownership states in `INV-request-ownership` §1 are unchanged. | Planning owns the comparison. Check the draft has no new state. |
| Design | The existing handoff already carries scenario text. No new storage or conversion is proposed. | `CAP-DLV-proposal-handoff` owns transfer. Inspect one transferred scenario. |
| Operations | No new failure code or recovery owner. Existing questions and findings carry gaps. | Planning and the Challenger own their judgments. Replay the narrowed-outcome case. |
