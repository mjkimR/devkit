---
id: PLAN-decision-review
spec: SPEC-decision-review
---

# Technical Plan: `SPEC-decision-review` Compare a change with the human decision behind it

## 1. Constitution & Invariant Review

None conflicts, and no ADR is needed.

- `ADR-human-decision-authority` already covers the cumulative effect. This spec adds the review step that looks for it.
- `ADR-adaptive-host-discretion`: the comparison is a recommendation in adaptive development, so no fixed limit is added.
- `ADR-active-orchestrate-delegation`: the `/orchestrate` skill and the shared stance are not edited.

## 2. Architecture Overview & Impact

Guidance text only. No command, format, dependency, gate or code symbol is added, so no reuse decision applies.

| Component | Change | Scenario |
| --- | --- | --- |
| `context/settled-decisions.md` | Section "Check a change", the one owner of the method | AC-01, AC-02, AC-05 |
| `roles/challenger.md` item 4 | Starts from the effects and links to the section; the seven items keep their numbers | AC-03 |
| `skills/spec-review/SKILL.md` | Step 2 item 6, items 1 and 6 for a `session`, fixes compared before a round closes | AC-03, AC-04 |
| `skills/spec/references/planning.md` step 5 | The finished proposal is compared by the section too | AC-04 |
| `skills/adaptive-dev/references/tiers.md` | One entry under "Good defaults" | AC-06 |
| `CAP-DLV-delivery-workflows`, `CAP-DLV-adaptive-development` | Three rules and one rule | AC-08 |

Design decisions carried from Planning:

1. The method has one owner. The roles and skills name when to use it, because the lookup it needs stands in the same file.
2. Item 4 of `challenger` is extended instead of adding an item 8. A lost decision is a contract conflict.
3. The comparison is cumulative without an edit history, because the state after the change contains every earlier edit.

Deviations from the drafts in `target-docs.md`:

1. A lookup that finds no decision says "stop here" instead of "Go on and report nothing", so that an ordinary change ends
   the comparison at step 2.
2. The entry in `tiers.md` names the four effects of its capability rule, because the draft left out a new permission.
3. Step 5 of `planning.md` keeps "in `proposal.md`", because `test_role_contracts.py` checks where `dev_effort` stands. Two
   other phrases of that step are shorter instead, with the same meaning.

Added after the runs of AC-07 (AC-09). The first run also reported two gaps of `SPEC-decision-context` that the delivered
text still had. The Host added them to this scope, because step 2 of "Check a change" relies on the same lookup and the
missing declaration is what the comparison is for.

1. **Lookup**: the decision search runs while a choice is still open, and not only if no decision was found. The listing of
   all choices runs only before a question to the user. A reviewer also runs the search
   if a rule text seems to settle the matter, because agents may have adapted that text. Every Intent record cites its ADR,
   so the search leads there without the listing. A change without a listed effect runs neither.
2. **Declaration**: `ADR-decision-context` changed a clause of `ADR-delivery-classification` without naming it. The partial
   supersession is added on both sides. No decision changes. No other accepted ADR holds the clause.

Deviations of the export of run 2 from `MAT-decision-review-missed-case`, which asks for the integrated tree:

1. The reference is reduced as in run 1, because its sample brief names the decision that the first edit crosses.
2. `global/intent/explicit-delegation` loses the two examples that describe the first edit. Its priority, its cost and its
   other examples stay.
3. The work records that name either case are left out as in run 1, with the test file of this spec.

Formal responsibilities: architecture, use cases, domain, design and operations are unaffected for the reasons in section 4
of `target-docs.md`.

## 3. Error Handling & Edge Cases

- An ADR that does not say who decided: the reader looks in the work record it names. If that leaves it open, the accepted
  ADR counts as in force and the finding says so.
- A supersession that a proposal declares is graded by "Severity" in `review-loop.md`, not reported as drift.
- `planning.md` has 51 bytes left below its limit of 12288. Shorten in the same step; raise no limit.

## 4. Verification & Test Plan

- AC-09: `test_settled_decisions_lookup.py` runs the commands of the reference on a workspace with an unadopted record.
  `RULE-decision-supersession` checks the declaration.
- `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py` checks the texts of AC-01
  to AC-06. `test_review_plan_completeness_guidance.py` follows the changed `session` sentence.
- `test_role_contracts.py` (seven `challenger` items) and `test_adaptive_dev_kernel.py` pass unchanged.
- AC-07: the worker prepares one script and one prompt per run under `.devkit/transient/probe/` and builds each export once.
  The Host runs the readers after the code review. A later turn records the results in `reconcile.md`.
- Complete set: `just lint-check`, `just check`, `just test-affected` with its e2e tier, `devkit rules check --ci`,
  `devkit sync --check`, `devkit generated check`, `devkit workflow validate`, `git diff --check`.
