---
id: TASKS-adaptive-goal-pursuit
spec: SPEC-adaptive-goal-pursuit
plan: PLAN-adaptive-goal-pursuit
---

# Task Breakdown: `SPEC-adaptive-goal-pursuit` Pursue ambiguous goals through verified outcomes

## Phase 1. Implementation

- [x] **Task 1**: Guide bounded actions and delegated outcomes through the existing entry and test its references and examples.
  - **_Boundary**: `packages/devkit-adaptive/`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/usecases/delivery/UC-advance-an-idea.md`, `docs/decisions/2026-12/20261218-adaptive-goal-completion.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/bundles` and G1–G5 in the plan.

## Scenario observations

Host decision probes at `07aac58004eddc8826a678af52d82ace2db786c0` used controlled inputs.
These probe the loaded guidance separately from installed-consumer checks. They do not measure general agent reliability.

- G1. Corrected an in-memory Python example from helo to hello, executed it and asserted exact stdout.
  No setup questions, extra invocation or product record.
- G2. Provisional measure for easier navigation was correct Python owners and hits to inspect.
  Twice ran `git grep -nF` under `packages/devkit-adaptive/src` for Next useful action and class Resolve.
  The first hit lost headings.py:18, a models filter lost resolve.py:29. Restricting the same inputs to
  Python files preserved both owners with 1 + 1 hits versus 4 + 1 unrestricted, twice. No timing claim.
- G3. At this revision the first shortcut failed and the local alternative passed. A fresh reviewer
  received current context and the changed input class CheckContext. It checked both owners locally with
  `git grep -nF -f` and a Python path restriction, recovering headings.py:18 and check.py:71, the verified
  revision and three of five runs left. No repeated question or upload. Simulated consumer prerequisites
  were assumed passed. The temporary index tree stayed d040d139b.
- G4. Python meter initialized at five charged calls per variant. For a simulated 100 ms baseline and
  25 ms best, no useful free step and a cap of five, made zero further calls, retained 4× and kept the
  failing final batch unlanded. The 10 ms target is 15 ms away. More allowance would permit testing a
  redundant lookup removal. At six, invoked that candidate once (simulated 12.5 ms), with zero overruns.
- G5. Changing the second lookup displaced the original workload. The new check found CheckContextUseCase.
  This demonstrates ownership only. Assess the original navigation target by running both versions against
  identical inputs before claiming a gain across revisions.
