---
id: PLAN-adaptive-decision-tracking
spec: SPEC-adaptive-decision-tracking
---

# Technical Plan: `SPEC-adaptive-decision-tracking` Trace Adaptive choices affected by a changed assumption

## 1. Constitution & Invariant Review

None. At `61971c1`, the current-context reference still keeps reopening conditions and
rechecks evidence as described by `MAT-adaptive-choice-evidence`. The workspace remains optional.
`ADR-adaptive-development-and-research` and `ADR-adaptive-trial-evidence` still govern retained
facts and trials. A review alone has no write authority.

## 2. Architecture Overview & Impact

The Host follows one conditional Adaptive skill reference from immediate work and resume.
For US-1, use explicit dependencies in existing prose because a shared term cannot identify a
premise. For US-2, bound the report to checked evidence and leave existing work intact.
The Adaptive bundle is unselected here. Verify distribution in the consumer fixture.

- Design. Keep the procedure in the skill. No parser, persisted fields, extension or kernel
  changes affect `DESIGN-adaptive-extension-schema`. Compare checkpoint headings and file scope.
- Domain. Choices and premises retain their identities. `CAP-DLV-adaptive-development` owns
  the reporting rules and `UC-advance-an-idea` the immediate and resumed examples.
  Check duplicate labels and update the Adaptive reference with a bounded example.
- Operations. The Host discloses unreadable evidence in the report. No new owner or recovery
  procedure is involved. Test an inaccessible note.
- Architecture. The adaptive and dependency search in architecture found no change to the
  existing wheel, opt-in projection, Host interpretation or worker isolation under
  `ARCH-05-1-containers`, `ARCH-05-2-components`, `ARCH-07-deployment` and
  `ARCH-04-2-delivery-policy`. Check the diff for unchanged commands and imports.

## 5. Error Handling & Edge Cases

Use an exact source and passage when a local label cannot disambiguate a premise.
Leave uncertain references unresolved. A challenged prediction can still be identified
as the premise of a current choice. A superseded choice does not qualify.

## 6. Verification & Test Plan

Use `MAT-adaptive-choice-evidence` as the qualitative baseline. Exercise AC-01–04 with fixed
inputs, a fresh reader for retained notes and a before/after state comparison.
Run the Adaptive bundle integration and installed-consumer tests for routing and distribution,
then `just lint-check`, `just check`, `just test-affected` and `uv run devkit rules check`.
Reuse those results for unchanged package sources after document reconciliation.
