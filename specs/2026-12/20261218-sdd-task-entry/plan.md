---
id: PLAN-sdd-task-entry
spec: SPEC-sdd-task-entry
---

# Technical Plan: `SPEC-sdd-task-entry` Run an explicit SDD task in an Adaptive project

## 1. Constitution & Invariant Review

None. `ADR-task-approach` settles task choice and `ADR-delivery-approval-and-lifecycle-authority`
retains the existing Host authority. The guard and eight call sites still match the Planning evidence.

## 2. Architecture Overview & Impact
- Target Area: capabilities/delivery/
- Target Docs Blueprint: `PROP-sdd-task-entry-target` (Living Spec targets for this plan and reconcile.md)

## 3. Component & Interface Design

US-1 and AC-01–03 use the existing distribution resolver through policy. US-2 and AC-04–05
use governance and immutable Git comparisons. These choices preserve the feature edges of
`ARCH-05-2-components` and avoid duplicated resolution and persistent state.

    Host → policy → ResolveTaskApproach
         → delivery → proposals → policy
    staged tree / pinned history → governance → disposition or handoff evidence

Library keyword `task_context: str | None = None` mirrors `--task-context JSON`.
Keep raw JSON through validation. Emit validated continuation JSON for subsequent commands.
For staged retirement use command-scope devkit.retirement and commit Devkit-Retirement with
the same value, e.g. reject PROP-api7 FB-example=resolved. Validate in the deletion parent
and child trees so an earlier draft cannot mask an accepted handoff.


### Planned Boundaries:
- `packages/devkit-spec/`
- `docs/capabilities/delivery/CAP-DLV-project-policy.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
- `docs/usecases/delivery/UC-route-development-intent.md`
- `docs/development/reference/spec.md`
- `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`
- `docs/capabilities/delivery/CAP-DLV-proposal-authoring.md`
- `docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md`
- `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md`
- `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
- `docs/capabilities/governance/CAP-GOV-spec-rules.md`
- `docs/designs/delivery/DESIGN-proposal-handoff/design.md`

### Excluded Boundaries:
- `packages/devkit-adaptive/`
- `packages/devkit-dist/`

## 4. Storage & State Management

Host retains the task object and identity through dispatch. No migration or new ledger.
The retirement trailer stays in the existing Backlog decision commit.

## 5. Error Handling & Edge Cases

Check configuration before validating arguments, reject new input with ARGUMENT_INVALID,
unresolved continuations with TASK_APPROACH_UNRESOLVED and inactive mutations with
SPEC_LIFECYCLE_INACTIVE (exit 2). See the refusal and retention matrices in `SPEC-sdd-task-entry`.

## 6. Verification & Test Plan

Run policy and rendered guidance checks for AC-01–02, refusal and fresh-process tests for
AC-02–03 and staged and CI fixtures for AC-04–05. Compare omitted and explicit spec creation
in the same Adaptive checkout. Run just lint-check, just check, just test-affected --base 452c6f7a5,
changed E2E, rules and sync verification. Reuse passing checks only for unchanged inputs.
