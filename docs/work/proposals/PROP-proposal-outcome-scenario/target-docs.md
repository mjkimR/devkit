---
id: PROP-proposal-outcome-scenario-target
title: Target Living Spec Structure for PROP-proposal-outcome-scenario
status: draft
proposal: PROP-proposal-outcome-scenario
created_at: 2026-12-31
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md
---

# Checking the proposed result from the caller's starting point

## 1. Capability drafts

### CAP-DLV-proposal-planning

1. **Purpose checked from the starting conditions**: Replaces **Purpose compared before the turn ends**.
   Before ending a Planning turn at any effort, the Planning runner MUST compare the finished proposal
   with its purpose. Where success depends on what the caller knows, can access or can do, the runner
   MUST trace one representative acceptance scenario from those starting conditions, account for how
   the caller obtains each disputed prerequisite and identify any step that remains unverified.
   When the ordinary path changes, the comparison MUST include the new recurring effort and whether
   the fallback still delivers the intended improvement.

Keep the existing purpose-change procedure. Preserve the original scenario when checking a fix.
Use the existing scenario text for the trace. No separate record is required.

### CAP-DLV-delivery-roles

1. **Challenge the path to the result**: Replaces **Purpose challenge**. The Challenger guidance MUST
   direct the reviewer to judge whether the proposal as written delivers its stated improvement to the
   intended people. A missing purpose remains a finding. Where a disputed prerequisite affects success,
   the reviewer MUST trace the scenario from the caller's starting conditions and distinguish the
   evidence for obtaining that prerequisite from the evidence for behavior after it is supplied.

Apply existing severity rules to the consequence. A protected refusal and a verified success can each
be valid for different starting conditions. Report a missing step with its trigger and effect.

## 2. Use cases and interface

Keep the steps of `UC-plan-and-hand-off-a-proposal`. Reuse the acceptance text preserved by
`CAP-DLV-proposal-handoff` (section mapping and criterion IDs at lines 202–210 in `6f8262dab`).
No new field, screen, command, envelope, approval or mandatory role.

## 3. Architecture and decisions

The author and existing reviewer compare evidence. No execution service or runtime integration
is needed. The owner retains authority over changes to the purpose. No ADR change proposed.

## 4. Guidance and verification

Under `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, put the author
instruction at the existing purpose comparison in `skills/spec/references/planning.md:68` and the
review prompt in `roles/challenger.md:20` (both at `6f8262dab`). Keep the wording about initial
conditions close to the existing example or purpose guidance. Use one source for each instruction.
Update the related guidance assertions in `packages/devkit-development/tests/integration/bundles/spec/`
(`test_proposal_purpose_guidance.py` and `test_role_contracts.py`). Check references to the replaced
rules. Replay AC-01 through AC-03 separately from checking the text of the guidance.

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
