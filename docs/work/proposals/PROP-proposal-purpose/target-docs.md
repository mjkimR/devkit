---
id: PROP-proposal-purpose-target
title: Target Living Spec Structure for PROP-proposal-purpose
status: draft
proposal: PROP-proposal-purpose
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/work/proposals/README.md
---

# [Blueprint] PROP-proposal-purpose: Target Living Spec Structure

Every rule draft is new and goes at the end of the numbered list of the named section.

## 1. Capability rule drafts

### `CAP-DLV-proposal-authoring`, section 3

1. **Purpose prompt**: WHEN `new` scaffolds a proposal, the command MUST write the label `**Purpose.**` with its prompt
   between the H1 and the first H2. The annotated proposal template carries the same body prompts.

### `CAP-DLV-proposal-planning`, section 3

1. **Purpose first**: WHEN writing a proposal, the author MUST open it with a purpose paragraph that says who should be
   better off, what improves for them and what result would miss the point.
2. **Assumed purpose**: IF the requester did not state or confirm a part of the purpose, THEN the author MUST mark that
   part `Assumed:`.
3. **Purpose shown at acceptance**: WHEN presenting a proposal for acceptance, after Planning or directly, the Host MUST
   show the purpose with its `Assumed:` marks. Acceptance by the user confirms the marks shown. Acceptance by policy
   confirms none.
4. **Purpose shown at creation**: WHEN reporting a new draft to the user, the agent MUST show its purpose, without asking
   for confirmation or waiting for a reply.
5. **Missing purpose**: IF a proposal has no purpose paragraph at its first Planning turn or before a direct acceptance,
   THEN the Planning runner or the Host MUST write one from the proposal and the task request.
6. **Purpose change**: IF evidence calls for a different purpose, THEN the Planning runner MUST keep the current one and
   put the old purpose, the new one and the reason to the user in the turn's question round. A rewording that keeps the
   meaning is no change.
7. **Purpose compared before the turn ends**: WHEN a Planning turn ends at any effort, the Planning runner MUST have
   compared the finished proposal with its purpose.

### `CAP-DLV-delivery-roles`, section 3

1. **Purpose challenge**: The `challenger` role file MUST direct the challenger to judge whether delivering the material
   as written would give the people its purpose names the stated improvement. A proposal without a purpose is a finding.

### `CAP-DLV-delivery-workflows`, section 3

1. **Purpose kept in the spec**: WHEN `spec-specify` rewrites a spec whose problem statement carries a purpose paragraph,
   the author MUST keep the paragraph's meaning at the start of the problem statement, with every `Assumed:` mark the
   user has not confirmed.
2. **Result compared with the purpose**: WHEN a `spec-review` at `review-refine` reviews a Unit whose spec carries a
   purpose, the reviewer MUST compare the delivered result as a whole with it. A result that meets every criterion and
   misses the purpose is a finding at `P2`, disposed of only by a record that
   `CAP-DLV-delivery-workflows#owed-deliverables-carry-forward` names.

### `CAP-DLV-backlog-and-milestones`, section 3.2

1. **Milestone goal as a cross-check**: WHERE a proposal belongs to a milestone, its author and its `challenger` MUST
   read the milestone's goal only to notice a purpose that points another way. The author corrects the proposal when the
   request settles the conflict and asks the user otherwise.

## 2. Other capability changes

- `CAP-DLV-proposal-planning` §4.1 layout comment and §4.3: name the purpose paragraph before the four scaffolded
  sections. The section headings do not change.
- `CAP-DLV-proposal-handoff` §4.2: say in the first row of the carrying table that text before the first H2 includes the
  purpose paragraph. The behavior does not change.
- `CAP-DLV-backlog-and-milestones` §3.2: keep the sentence that a milestone's goal, exit condition and non-goals are
  never constraints on design options.
- `CAP-DLV-delivery-workflows`, the review-round rule of section 3 that limits waiving a `P2` omission: name a result
  that misses its purpose beside it.
- `docs/work/proposals/README.md`: name the purpose beside the hypothesis and spike questions in both places.

## 3. Evidence

- `packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py`: the label, its place and
  equal body prompts in the scaffold and the template.
- `packages/devkit-development/tests/unit/features/proposals/test_proposal_body.py`: a purpose paragraph comes first in
  the carried problem statement.
- `packages/devkit-development/tests/integration/bundles/spec/`: `test_role_contracts.py` for the `challenger` item,
  `test_review_fanout_guidance.py` for the lens that owns it (it fixes "items 1, 2 and 6" today) and
  `test_review_plan_completeness_guidance.py` for the comparison in `spec-review`.

## 4. Formal responsibility impact

| Responsibility | IDs or reason | Source and owner | Action and evidence |
| --- | --- | --- | --- |
| Domain | Unaffected. No concept, relation or status is added; the purpose is text in an existing document. | `CAP-DLV-proposal-planning` owns the paragraph | None |
| Design | Unaffected. `DESIGN-proposal-handoff` describes how the body is carried, and `carry_proposal_body` does not change. | `packages/devkit-development/src/devkit_spec/features/proposals/services/body.py` | None |
| Operations | Unaffected. No command, code or recovery path changes. | `CAP-DLV-proposal-authoring` §4 | None |
| Architecture | Unaffected. A search of `docs/system/architecture/` for purpose, hypothesis, `proposal.md`, scaffold and challenger found no line on the body of a proposal or a reviewer's checks. | `ARCH-04-delivery-strategy` names `proposal.md` only as the unit's anchor | None |
| Use cases | Unaffected. `UC-plan-and-hand-off-a-proposal` keeps its steps, questions and gates. | Same | None |
| Decisions | Unaffected. `ADR-roadmap-and-milestones-ledger` calls milestones loosely managed themes; a cross-check that binds nothing agrees with it. | Same | None |
