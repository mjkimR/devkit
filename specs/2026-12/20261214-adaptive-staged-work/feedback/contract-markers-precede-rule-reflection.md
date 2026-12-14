---
id: FB-contract-markers-precede-rule-reflection
title: Tests that carry contract markers for new rules warn until living-spec-draft writes those rules
scope: repo
kind: suggestion
category: instruction-conflict
target: spec-sync skill and spec-tasks skill (rule drafts written at living-spec-draft)
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-14
---

# [FB-contract-markers-precede-rule-reflection] Tests that carry contract markers for new rules warn until living-spec-draft writes those rules

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `spec-sync` step 1 writes each `target-docs.md` rule draft into its capability at
  `living-spec-draft`, after `build-verify` and `review-refine`. Tests written in `build-verify` that name the new
  rules with `@pytest.mark.contract("<CAP ID>#<slug>")` emit one `ContractMarkerWarning` `DOCS_RULE_UNRESOLVED` per
  marker until then, and a project that escalates warnings or sets `contract_strict` fails collection.
- **Proposed Procedure**: let `spec-tasks` (or `spec-sync`) state that a task whose tests mark a new rule writes that
  rule draft into its capability in the same task, leaving the rest of the reflection at `living-spec-draft`.
- **Expected Benefit**: no warning noise during build and review, no strict-mode collection failure, and no
  unrecorded plan deviation like the one review-01 of this unit flagged.
- **Cost & Risk**: the code reviewer sees part of the Living Spec reflection early; the reconcile step must still
  verify it.
- **Attempted**: tested in this unit: writing rules 40-45 in Task 1.1 removed the six warnings.

## Diagnostic Details

- **Reproduction**: add a contract-marked test for a rule that exists only in `target-docs.md`, then run pytest on it.
- **Expected / Actual**: expected a clean run; observed six `DOCS_RULE_UNRESOLVED` warnings, tests passing.
- **Versions**: repository head of branch dev-adaptive-staged-work.
- **Conditions**: default `contract_strict = false`; no warning filter escalation.
- **Workarounds Attempted**: wrote the rules in the build task and recorded the deviation in `plan.md`; succeeded.
- **Related Assets**: `spec-sync` step 1, `spec-tasks`, the `devkit-contract` pytest plugin.

## Evidence

```text
ContractMarkerWarning: DOCS_RULE_UNRESOLVED ...::test_last_batch_reviewer_checks_each_success_outcome
argument=CAP-DLV-adaptive-development#whole-sequence-review: CAP-DLV-adaptive-development has no rule whole-sequence-review
64 passed, 6 warnings
```

- **Disposition**: resolved by session changes to `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md` (a task whose tests carry contract markers for a drafted rule writes that rule in the same task) and `.../spec-sync/SKILL.md` (keeps and checks a rule already written); verified by review of the diff against the reproduction in this item and `just test-affected` (2047 passed).
