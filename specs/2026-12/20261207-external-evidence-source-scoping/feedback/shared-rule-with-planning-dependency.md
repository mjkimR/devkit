---
id: FB-shared-rule-with-planning-dependency
title: Planning has no procedure for a rule that a depends_on proposal still in Planning also changes
scope: repo
kind: question
category: spec-ambiguity
target: .devkit/managed/spec/skills/spec/references/planning.md (step 3) and the capability-writing instruction
origin: agent
severity: workaround
recurring: false
status: dismissed
created_at: 2026-12-07
---

# [FB-shared-rule-with-planning-dependency] Planning has no procedure for a rule that a depends_on proposal still in Planning also changes

## 1. Friction / Question (friction, question)

- **Context**: Planning `SPEC-external-evidence-source-scoping`, which depends on `SPEC-opt-in-contract-evidence`
  (planned concurrently on its own branch). The new summary bucket `uncollected` needs the sentence "the five status
  counts add up to `rules`" of `CAP-DOCS-contract-evidence` rule "Review in reports" (3.4 rule 3) to include it; the
  dependency is expected to replace that same rule when it retires `review`.
- **Expectation**: planning.md step 3 says to write each changed rule as a planned rule with `Replaces **<name>**.`,
  and to cite a dependency's still-unmerged decision by its PROP ID.
- **Actual**: neither planning.md nor capability-writing says what to do when the rule to change is one the dependency
  will also replace. Two planned replacements of one rule from two proposals would conflict at merge and leave
  two `Replaces` rules for the same name; the dependency's text is not visible to this branch.
- **Workaround (or Interpretation Chosen)**: no planned replacement of 3.4 rule 3. The new rule "Status without a
  source" states the sum including `uncollected` itself, and `target-docs.md` records a wording alignment of whatever
  3.4 rule 3 text exists at landing.
- **Suggestion**: add one sentence to planning.md step 3: when a rule the proposal changes is also changed by a
  `depends_on` proposal still in Planning, state the change in a new planned rule of its own (or in `target-docs.md`
  as an alignment of the rule's text at landing) instead of a second `Replaces` of the same rule.

## Diagnostic Details

- **Reproduction**: plan two sibling proposals of one milestone that both change one capability rule, the later one
  depending on the earlier.
- **Expected / Actual**: expected a stated procedure; observed none in planning.md, worker-records.md or
  capability-writing.
- **Versions**: worktree head `5fdf45a11`.
- **Conditions**: concurrent Planning of `MS-living-spec-status-simplification` children; `SPEC-decouple-planned-rule-markers`
  may change the marker syntax later.
- **Workarounds Attempted**: the alignment note above; not yet validated by an acceptance.
- **Related Assets**: `CAP-DOCS-contract-evidence` 3.4 rule 3, `SPEC-opt-in-contract-evidence`, planning.md step 3.

## Evidence

```text
planning.md step 3: "Write each rule the proposal adds or changes as a planned rule (capability-writing) in its owner
capability document with [planned: PROP-<slug>] ... If a decision you cite exists only as a PADR on a depends_on
proposal's own plan-<slug> branch, cite that proposal's PROP-<slug> ID ..."
capability-writing: "Write a changed rule as a planned rule under a new name whose first sentence is
Replaces **<current name>**.; keep the current rule until the change lands."
PROP-opt-in-contract-evidence proposal.md section 3: "Remove [review] parsing, status handling, RULE_REVIEW_TESTED,
and --status review from ... CAP-DOCS-contract-evidence"
```

- **Disposition**: feedback-hygiene session (dev-feedback-hygiene-fixes): obsolete; Planning now writes rule changes as drafts in `target-docs.md` and changes no capability file, so sibling `Replaces` drafts cannot conflict at merge, and citing a dependency still in Planning is covered by the Planning procedure (step 3). New evidence would be a Development spec-sync that cannot apply a sibling rule draft because its dependency already replaced the rule.
