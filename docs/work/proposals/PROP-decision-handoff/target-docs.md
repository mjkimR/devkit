---
id: PROP-decision-handoff-target
title: Target Living Spec Structure for PROP-decision-handoff
status: draft
proposal: PROP-decision-handoff
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
---

# [Blueprint] PROP-decision-handoff

These proposed additions assign responsibility for carrying a decision from discovery to the edit it governs.
An acceptance criterion points to the decision in force. It grants no authority to change it.

## 1. Capability rule drafts

### `CAP-DLV-proposal-planning`

1. **Decision readings in criteria**: WHEN a settled decision affects a proposed change, the Planning runner MUST
   identify it in Acceptance Criteria with its trigger, protected outcome, accepted cost, open choices, original
   clause to read before editing and observable check.

### `CAP-DLV-delivery-workflows`

1. **Decision readings in the spec**: WHEN drafting an SDD spec, the author MUST verify that §4 preserves each
   applicable reading and condition from the proposal.
2. **Missing inputs**: IF a direct spec or incomplete transfer leaves a choice uncovered, THEN the spec author MUST
   perform the missing discovery and supply the same criterion for each applicable decision.
3. **Reading and check by task**: WHEN planning implementation, the author MUST link each affected task through its
   criterion ID to the original reading in `plan.md` §1 and its verification in §6.

### `CAP-HARN-agent-guidance`

1. **Assigned readings**: WHEN briefing an SDD implementer, the caller MUST include the applicable required readings
   with the decisions under **Do not re-ask**.
2. **Original before edit**: WHEN an edit triggers a required reading, the developer MUST read the original clause
   in force before making that edit.
3. **Reuse of discovery**: WHILE the verified sources, scope and effects hold, an SDD developer MAY reuse Planning's
   discovery for implementation.
4. **Unresolved reading**: IF a source is missing, stale or conflicting, THEN the developer MUST refer the affected
   choice to the Host for targeted verification before proceeding with that choice.

## 2. Verification and maintenance

At `1aaef714d`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md:14`
calls for decision search. Narrow that instruction for implementation under the reuse rule.
Keep `CAP-DLV-delivery-workflows#change-compared-with-the-human-decision` independent and check actual diff impact
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-sync/SKILL.md:18`).

Test the shipped guidance and replay the scenarios with real edits. Trace one criterion through handoff, spec rewrite,
plan, task, brief and observed check. Repeat after removing the planner's conversation.
Verify the special cases against `CAP-DIST-essential-bundle#active-delegation`,
`CAP-DIST-essential-bundle#early-dispatch` and `CAP-DLV-proposal-planning#moonshot-brief`.

| Responsibility | Reason to retain the existing contract |
| --- | --- |
| Domain | `ADR-decision-context` §4 retains the decision owner and the single recorder of a lasting answer. |
| Design | `DESIGN-proposal-handoff` keeps its file transfer and reference rewriting. Only authored content changes. |
| Operations | The Host handles a gap under `CAP-HARN-agent-guidance#answers-from-settled-decisions`. No stage reversal or new recovery command is needed. |

Keep the handoff steps in `UC-plan-and-hand-off-a-proposal` and the existing architecture, screens and CLI unchanged.
