---
id: PROP-decision-review-target
title: Target Living Spec Structure for PROP-decision-review
status: draft
proposal: PROP-decision-review
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
---

# [Blueprint] PROP-decision-review: Target Living Spec Structure

## 1. Capability rule drafts

### `CAP-DLV-delivery-workflows`

Append after the last rule of the review rules.

1. **Change compared with the human decision**: WHEN a `challenger` reviews a design or a `spec-review` reviews a result,
   at every effort and depth, and the change newly requires, forbids, allows or stops delivering something, the reviewer
   MUST compare the state after the whole change with the last human decision behind each such effect
   (`CAP-DOCS-documentation-ownership#protected-changes`). The previous version, a rule text that agents adapted and a
   choice that only a gate policy accepted do not count as that decision.
2. **Drift repaired without a question**: IF such a comparison finds that a decided outcome or freedom would be lost, THEN
   the author MUST restore it inside the agreed scope without asking the user, and MUST refer it to the user only if no
   means in scope keeps the decision or the decision itself should change
   (`CAP-DOCS-documentation-ownership#unresolved-authority`).

Entrypoints of both: `roles/challenger.md` and `skills/spec-review/SKILL.md` of the `development` bundle, and the
reference `context/settled-decisions.md` that `PROP-decision-context` creates there.

### `CAP-DLV-adaptive-development`

1. **Change compared with the human decision**: WHEN a retained change newly requires, forbids, allows or stops delivering
   something, the Host SHOULD compare the combined result with the human decision behind that effect, and MAY choose
   whether, when and by whom (`CAP-DLV-adaptive-development#host-discretion`). What binds stays as it is
   (`CAP-DOCS-documentation-ownership#protected-changes`).

## 2. Texts of the `development` bundle

### New section in `context/settled-decisions.md`

Insert after "Act on a brief".

````markdown
## Check a change

Use this when you review a plan or a result, and for a fix that a review leads to. Several reasonable edits can together
take away something a person decided. The rule text can agree with them, because agents edit it too.

1. For each person or agent the change reaches, list what it newly requires, forbids, allows or stops delivering. Look at
   each entry and approach separately. If the list is empty, stop here.
2. Find the human decision behind each effect by "Find what bears on the work". Go beyond the decisions in your brief:
   its author may not have seen that one is at risk. Read the clause at its source, because a summary can leave out the
   part that matters.
3. Compare that decision with the state after the whole change, unchanged lines included. The previous version, the
   current rule text and a choice that only a gate policy accepted are not the decision.
4. If an outcome or a freedom would be lost, report what was decided, what is lost and by which edits. This is a contract
   conflict, also if the change serves its purpose. Recommend the change that keeps the decision. If both stay, there is
   nothing to report.

The author makes that change inside the agreed scope without a question. Ask the user only if no means in scope keeps the
decision or the decision itself should change. Show the effect, its cost and your recommendation.

Example: a template gains a required field for the delegate's name in Adaptive fixes. A later edit makes the check reject
an empty field, and the rule now says that each fix names its delegate. Every text agrees, but the Host can no longer make
a fix itself (`ADR-adaptive-host-discretion`). The repair makes the field optional and restores the rule. Nobody is asked.
````

### Edits

| File | Change |
| --- | --- |
| `roles/challenger.md` item 4 | Append: "Then start from the effects: compare what the change newly requires, forbids, allows or stops delivering with the human decision behind it, by \"Check a change\" in `.devkit/managed/development/context/settled-decisions.md`. A change can serve its purpose, break no MUST and still take away a freedom or an outcome that a person decided." |
| `skills/spec-review/SKILL.md` Step 2 | Add the item below. In the introduction, "a `session` task reviews item 1 only" becomes "a `session` task reviews items 1 and 6 only" |
| `skills/adaptive-dev/references/tiers.md` "Good defaults" | Append: "When a change makes something mandatory, takes away an option or drops a result that people rely on, compare the combined result with the decision behind it by \"Check a change\" in `.devkit/managed/development/context/settled-decisions.md`." |

Item 6 in Step 2:

> 6. If the change newly requires, forbids, allows or stops delivering something, compare the result as a whole with the
>    human decision behind it by "Check a change" in `.devkit/managed/development/context/settled-decisions.md`. A plan or
>    a rule text that agrees with the result does not settle it.

## 3. Verification

- The bundle tests of the `challenger` role and of `spec-review` Step 2 check that both texts link to the section, that
  the section ships, that a `session` reviews items 1 and 6 and that the repair needs no question.
  `test_review_plan_completeness_guidance.py` expects "item 1 only" and changes with it.
- `test_adaptive_dev_kernel.py` passes unchanged. One assertion checks that the Adaptive text stands under "Good
  defaults" and that the section Limits of `delegation.md` still has four items.
- The two runs that `MAT-decision-review-missed-case` describes.

## 4. Formal Responsibility Impact

| Responsibility | Result | Evidence |
| --- | --- | --- |
| Architecture | Unaffected: roles, stages, gates and effort rules stay. | Search for "challenger", "code-reviewer", "spec-review" and "human decision" in `docs/system/architecture/`: `ARCH-04-delivery-strategy` lines 129-130 set who reviews at which effort, and `ARCH-04-1-ecosystem-boundaries` lists the roles |
| Use cases | Unaffected: `UC-plan-and-hand-off-a-proposal` step 3 and `UC-drive-development-to-integration` step 3 name the reviews, not their questions. | The same search in `docs/behavior/usecases/delivery/` |
| Domain | Unaffected: no term, identity or lifecycle changes. "Settled decision" enters the glossary with `PROP-decision-context`. | The same search in `docs/system/domain/` |
| Design | Unaffected: no format, command or component changes. | The change is guidance text |
| Operations | Unaffected: no operator step changes. | The change is guidance text |
