---
id: ADR-remove-overall-refactor
title: Remove the overall-refactor task kind
summary: "For behavior-preserving changes across several areas, we remove the overall-refactor task kind and its direct-only workflow and classify such work by the ordinary criteria, to keep one refactor route, accepting a Unit and spec bundle for multi-area refactors."
proposal: SPEC-remove-overall-refactor
supersedes: [ADR-delivery-classification, ADR-review-refactor-application, ADR-performance-pass]
status: accepted
created_at: 2026-12-08
---

# [ADR-remove-overall-refactor] Remove the overall-refactor task kind

Superseded in part by `ADR-maintenance-sweep`: the `review-refactor` route and application clauses, the `performance-pass` work item clause and the `review-refactor` Confirmation item; agreed sweep findings go through the repository's development workflow.

## 1. Context & Problem Statement

The task kind `overall-refactor` and its direct-only workflow `sdd-overall-refactor` exist because a spec Unit once
ran one worker, which could not carry a behavior-preserving change across many areas at once. Development now runs
waves of concurrent leaves inside one Unit, and repository-wide work such as SPEC-remove-mcp and SPEC-code-cleanup
ran on the spec path. The task kind is a second route for the same work, with its own classification branches,
workflow, Living Spec rules and playbook routing to maintain. `review-refactor` and `performance-pass` route through
it or around it.

## 2. Decision Drivers

- One route for each kind of work, with no second classification to keep in step.
- Review and verification of multi-area refactors at least as strong as on the spec path.
- Playbooks that defer to the repository's development workflow instead of naming its task kinds.
- Completed records stay readable without migration.

## 3. Considered Options

- **Keep the task kind**: no change, but two routes for one kind of work and their maintenance remain.
- **Keep it as a spec-depth variant**: reuses waves, but keeps a task kind that differs from `feature` only by name.
- **Remove it** (selected): one route; a multi-area refactor gains a Unit and a spec bundle it did not need before.

## 4. Decision Outcome

We decided to remove the `overall-refactor` task kind and the `sdd-overall-refactor` workflow, because waves inside
one Unit already carry multi-area refactors, so one route serves all refactors and the playbooks name no task kind.

- The `spec` bundle ships neither the task kind `overall-refactor` nor the workflow `sdd-overall-refactor`, and no
  shim or alias replaces them. → `CAP-DLV-delivery-workflows#one-definition-per-classification` (MUST)
- A behavior-preserving change across several areas takes the ordinary task kind and depth criteria; a multi-area
  refactor is normally `spec` depth with waves.
  → `CAP-DLV-delivery-workflows#one-definition-per-classification` (MUST)
- `review-refactor` routes each agreed work item through the repository's development workflow, classified by that
  workflow's own criteria, with no single-module test and no two-way route. → `CAP-DLV-review-refactor#route` (MUST)
- `review-refactor`'s application procedure reduces to the repository's workflow plus the safety points it does not
  state: never discard uncommitted user changes, add no suppression or check bypass to make a change pass, and
  recheck what an agreed removal left unreachable. → `CAP-DLV-review-refactor#branch-and-edits` (MUST),
  `CAP-DLV-review-refactor#commits-and-verification` (MUST)
- A `performance-pass` work item takes the branch and integration path of the workflow its decision round routed
  it to. → `CAP-DLV-performance-pass#application` (MUST)
- Completed specs, materials, envelopes and ADR bodies keep their text.

Supersedes in part `ADR-delivery-classification`: the Overall refactor kind, workflow, mode, records and integration
clauses, formerly the separate overall-refactor workflow decision.

Supersedes in part `ADR-review-refactor-application`: the Route, Single-module test, Direct mode and Parallel
application clauses, and in the Verification, review, report, integration clause the full verification at the final
head, the fresh reviewer subagent with its self-review fallback and the task kind named; its review before integration,
report and integration approval remain.

Supersedes in part `ADR-performance-pass`: the reason in the Not followed clause under Reuse of review-refactor
application, that the direct-mode overall-refactor route is granted to `review-refactor` runs only.

## 5. Consequences

- **Positive**: classification has two task kinds; the workflow catalog, Living Spec and playbooks lose one route.
- **Negative / Risks**: a multi-area refactor now writes a Unit and a spec bundle; a runner naming
  `sdd-overall-refactor` gets `WORKFLOW_NOT_FOUND`.
- **Follow-ups**: none.

## 6. Confirmation

- `packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py` (five workflows; no `spec` bundle source
  names the removed kind).
- `packages/devkit-catalog/tests/integration/bundles/test_bundles.py` (the repository-workflow route and safety
  points of `review-refactor`).
- The restating IDs of Decision Outcome, checked by `devkit rules check`.
