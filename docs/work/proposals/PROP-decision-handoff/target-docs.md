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
   applicable criterion ID, reading, condition and check through the rewrite.
2. **Missing inputs**: IF a direct spec or incomplete transfer leaves a choice uncovered, THEN the spec author MUST
   perform the missing discovery and supply the same criterion for each applicable decision.
3. **Reading and check by task**: WHEN planning implementation, the author MUST link each affected task through its
   criterion ID to the original reading in `plan.md` §1 and its verification in §6.

### `CAP-HARN-agent-guidance`

1. **Assigned readings**: WHEN briefing a developer on an SDD Unit edit, the caller MUST give the applicable
   original readings and checks under **Do not re-ask** within the developer’s permitted read scope.
2. **Original before edit**: WHEN starting or resuming an affected SDD Unit edit, the developer MUST read
   the governing clause in force before that edit.
3. **Reuse of discovery**: WHILE the verified sources, scope and effects still apply, an SDD Unit developer
   MAY reuse discovery for the covered implementation choices.
4. **Unresolved reading**: IF a required source is missing, stale or conflicting, THEN the SDD Unit developer
   MUST refer the affected choice through the caller to the Host for targeted verification before proceeding with that choice.
5. **Coverage of new effects**: IF an edit would reach an uncovered entry, person, agent or outcome within the
   agreed scope, THEN the SDD Unit developer MUST obtain verified coverage for that effect before the affected edit.

## 2. Verification and maintenance

Use the proposal template and Planning reference for the criterion. Keep the condition for reuse in the
settled decisions context. Apply it in `spec-specify`, `spec-plan`, `spec-tasks` and the `spec-delegate` payload.
A missing check, a changed effect or a clause outside the assignment's read scope leaves a gap. The caller
repairs the assignment through the existing authority chain. Never expand a leaf’s access by inference.
Test both recovery and an unresolved lookup. For an unavailable Intent source, verify the unchanged commitment
and the gap report under `CAP-DOCS-documentation-ownership#missing-source`. Apply
`CAP-DOCS-documentation-ownership#unresolved-authority` only to the unresolved effect.

At `28596e6c7`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md:14`
calls for decision search. Narrow that instruction for implementation under the reuse rule.
Keep `CAP-DLV-delivery-workflows#change-compared-with-the-human-decision` independent and check actual diff impact
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-sync/SKILL.md:18`).

Extend `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`
to check the shipped guidance and replay the scenarios with real edits. Trace one criterion through handoff, spec rewrite,
plan, task, brief and observed check. Repeat without the planner's conversation. Record inputs, observed source opens, edit order,
decision effects and check results. A text assertion alone cannot establish what a developer read.
Verify the special cases against `CAP-DIST-essential-bundle#active-delegation`,
`CAP-DIST-essential-bundle#early-dispatch` and `CAP-DLV-proposal-planning#moonshot-brief`.

| Responsibility | Reason to retain the existing contract |
| --- | --- |
| Domain | `ADR-decision-context` §4 retains the decision owner and the single recorder of a lasting answer. |
| Design | `DESIGN-proposal-handoff` keeps its file transfer and reference rewriting. Only authored content changes. |
| Operations | The Host resolves covered questions under `CAP-HARN-agent-guidance#answers-from-settled-decisions`. No stage reversal or new recovery command is needed. |

Keep the handoff steps in `UC-plan-and-hand-off-a-proposal` and the existing architecture, screens and CLI unchanged.

Architecture review at `28596e6c7` found no change to the stage, gate or delegation boundaries in
`ARCH-04-delivery-strategy` §§4–5 and `ARCH-04-2-delivery-policy`. Check the feature and bugfix stage order
and verify that the implementer returns a gap to its caller without further delegation.
