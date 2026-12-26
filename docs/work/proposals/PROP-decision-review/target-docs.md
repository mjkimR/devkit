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
   MUST compare the state after the whole change with the last human decision in force behind that effect
   (`CAP-DOCS-documentation-ownership#protected-changes`). The previous version, a rule text that agents adapted and a
   choice that only a gate policy accepted do not count as that decision. An effect without such a decision is an ordinary
   choice (`CAP-DOCS-documentation-ownership#ordinary-choices`) and no finding.
2. **Review fixes compared too**: WHEN a Planning turn ends or a fix closes a `spec-review` finding, the author MUST make the
   same comparison for the finished proposal or for the fix.
3. **Drift repaired without a question**: IF the comparison finds that the change would lose a decided outcome or freedom,
   THEN the author MUST restore it inside the agreed scope without asking the user. The user is asked only if the decision
   cannot be kept, should itself change, or the evidence leaves open which decision holds
   (`CAP-DOCS-documentation-ownership#unresolved-authority`). Drift that landed earlier outside the scope is recorded as a
   follow-up and prompts no question.

Entrypoints: `roles/challenger.md`, `skills/spec-review/SKILL.md` and `skills/spec/references/planning.md` of the
`development` bundle, and the reference `context/settled-decisions.md` that `PROP-decision-context` creates there.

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
2. Look once per affected feature for the human decisions behind these effects, by "Find what bears on the work". Go beyond
   your brief: its author may not have seen that a decision is at risk. If there is none, the effect is an ordinary choice.
   Go on and report nothing.
3. Read the clause at its source, because a summary can leave out the part that matters. Use the last decision in force.
   What the user decided for this change counts, also if it replaces an older one. The previous version, the current rule
   text and a choice that only a gate policy accepted are not the decision. If an ADR does not say who decided, look in the
   work record it names. If that leaves it open, treat the accepted ADR as in force and say so.
4. Compare the decision with the state after the whole change, unchanged lines included. If an outcome or a freedom would be
   lost, report what was decided, what is lost and by which edits. This is a contract conflict, also if the change serves
   its purpose. Recommend the change that keeps the decision. A replacement that a proposal declares is judged by
   "Severity" in the `spec` skill's `references/review-loop.md`.

The author restores what the change would lose inside the agreed scope, without a question. Drift that landed earlier
outside that scope becomes a follow-up record, also without a question. Ask the user only if the decision cannot be kept,
should itself change, or it stays open which decision holds. Show the effect, its cost and your recommendation.

Example: the user decided that a Host may make a fix itself or hand it off. A template gains a field for the delegate's
name. A later edit makes the check reject an empty field, and the rule now says that each fix names its delegate. Every
text agrees, but the Host can no longer make a fix itself. The repair makes the field optional and restores the rule.
Nobody is asked.
````

### Edits

| File | Change |
| --- | --- |
| `roles/challenger.md` item 4 | Append: "Then start from the effects: compare what the change newly requires, forbids, allows or stops delivering with the human decision behind it, by \"Check a change\" in `.devkit/managed/development/context/settled-decisions.md`. A change can serve its purpose, break no MUST and still take away a freedom or an outcome that a person decided." |
| `skills/spec-review/SKILL.md` Step 2 | Add the item below. In the introduction, "a `session` task reviews item 1 only" becomes "a `session` task reviews items 1 and 6 only" |
| `skills/spec-review/SKILL.md` Report | In "After fixes, close the round with", insert "compare each fix as Step 2 item 6 says and" before "close" |
| `skills/spec/references/planning.md` step 5 | "compare the finished proposal with its purpose and fix each part that serves something else" becomes "compare the finished proposal with its purpose and by \"Check a change\" in `.devkit/managed/development/context/settled-decisions.md`, and fix each departure" |
| `skills/adaptive-dev/references/tiers.md` "Good defaults" | Append: "When a change makes something mandatory, takes away an option or drops a result that people rely on, compare the combined result with the decision behind it by \"Check a change\" in `.devkit/managed/development/context/settled-decisions.md`." |

`planning.md` has 51 bytes left below its limit of 12288. In the same step, "Update `dev_effort` in
`proposal.md`" becomes "Update `dev_effort`". Measured at this base, both edits together give 12285 bytes.

Item 6 in Step 2:

> 6. If the change newly requires, forbids, allows or stops delivering something, compare the result as a whole with the
>    human decision behind it by "Check a change" in `.devkit/managed/development/context/settled-decisions.md`. A plan or
>    a rule text that agrees with the result does not settle it.

## 3. Verification

- The bundle tests of the `challenger` role and of `spec-review` Step 2 check that both texts link to the section, that
  the section ships and names no document ID of this repository, that a `session` reviews items 1 and 6, that an effect
  without a decision is no finding and that the repair needs no question. The test of the purpose comparison in
  `planning.md` also expects the link.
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
