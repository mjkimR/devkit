---
id: FB-guidance-tests-pin-sentences-across-files
title: Spec bundle guidance tests pin exact sentences, and some pin one rule in two files
scope: repo
kind: friction
category: other
target: packages/devkit-spec/tests/integration/bundles/spec/
origin: agent
severity: workaround
recurring: false
status: dismissed
created_at: 2026-12-11
---

# [FB-guidance-tests-pin-sentences-across-files] Spec bundle guidance tests pin exact sentences, and some pin one rule in two files

Nature: test design that enforces duplicated guidance text and blocks size reduction.

## 1. Friction / Question (friction, question)

- **Context**: A skill-polish pass tried to shorten spec bundle references, notably skills/spec/references/planning.md and backlog.md.jinja, which sit near the 12288-byte skill document budget.
- **Expectation**: Guidance tests protect a rule's presence, so a rule can be reworded or kept in one owner file and linked from others.
- **Actual**: The guidance tests assert exact sentences per file, and some assert the same rule in two files (test_reconcile_closure_guidance.py reads both review-loop.md and completion.md). Most polish rejections were test-pinned, so duplicated text stayed and planning.md and backlog.md could not be reduced.
- **Workaround (or Interpretation Chosen)**: The polish left the pinned text unchanged.
- **Suggestion**: Pin each rule once in its owner file by key tokens, and check that other files link to the owner instead of repeating it. Decision (user): deferred; adjust the relevant tests on demand when a file reaches its size limit.

## Diagnostic Details

- **Reproduction**: Read the test modules named below against the reference files they open.
- **Expected / Actual**: Expected one owner per pinned rule; actual exact-sentence pins, some across two files.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: None; rejected polish edits were dropped.
- **Related Assets**: test_reconcile_closure_guidance.py, test_bundle_budgets.py (BUDGET = 12288), skills/spec/references/{planning.md,backlog.md.jinja,review-loop.md,completion.md}.

## Evidence

```text
test_reconcile_closure_guidance.py: LOOP = "skills/spec/references/review-loop.md"; COMPLETION = "skills/spec/references/completion.md"
test_bundle_budgets.py: BUDGET = 12288
wc -c: planning.md 11632 B (~95%), backlog.md.jinja 10557 B (~86%)
Related, different symptom: FB-docs-bundle-guidance-pinned-from-spec-tests (resolved; test location, not duplication)
```
- **Disposition**: dismissed (user): the change waits only on a trigger; reopen when a budget-bound edit is blocked by a cross-file pin.
