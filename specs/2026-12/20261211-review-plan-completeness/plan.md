---
id: PLAN-review-plan-completeness
spec: SPEC-review-plan-completeness
---

# Technical Plan: `SPEC-review-plan-completeness` Plan and Task Completeness Verification in Code Review

## 1. Constitution & Invariant Review

- `ADR-review-loop` fixes one `P1` definition per review kind and a severity on every finding at every effort. The
  code-review `P1` cell is unchanged; only the `P2` and `P3` cells and procedure text change, so no ADR or PADR is
  needed (D1, D8).
- `CAP-DLV-delivery-workflows#no-development-direction-gate` says only "recorded"; adding the wave handoff to the
  reason list of `sdd-spec-feature.md` and the use case narrows nothing (D5).
- `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass` keeps "no size or scope threshold"; the new
  multi-wave clause is an example, not a trigger.
- `CAP-DLV-delivery-workflows#declared-red-handoff` keeps the expected-failure carry; the owed-deliverable carry sits
  beside it in item 4.
- Bundle self-containment (`agent-asset-writing`): bundle edits cite no repository document ID.
- Byte budget: `worker-records.md` is 11,211 bytes against 12,288 (`test_bundle_budgets.py`); its addition stays
  under 1,024 bytes, and overflow goes to `review-loop.md` or `spec-review`, never a budget raise (D10).

## 2. Architecture Overview & Impact

- Target Area: capabilities/delivery/
- Target Docs Blueprint: `PROP-review-plan-completeness-target` (Living Spec targets for this plan and reconcile.md)

Only bundle guidance text, its guidance tests and Living Spec text change; no Python under `packages/*/src/`
changes. `devkit sync` refreshes the projected copies under `.devkit/managed/spec/`.

| Component (under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`) | Change | AC |
| --- | --- | --- |
| `skills/spec-review/SKILL.md` | Step 2 becomes `Acceptance criteria and plan completeness`: pre-implementation commitment list, reading order, handoff entries as claims, purpose test | AC-01 |
| `roles/code-reviewer.md` | names `plan.md`, `tasks.md` and `## Wave handoffs`, their order, handoff entries as claims | AC-02 |
| `skills/spec/references/review-loop.md` §3 | code-review `P2`/`P3` cells, disclosure sentence with a calibration example, the disposing records | AC-03 |
| `skills/spec/references/worker-records.md` "Recording a wave attempt" | items 2 and 4, exception-only clause | AC-04 |
| `skills/spec/references/lens-fan-out.md` | `contract` lens row and the multi-wave slicing clause | AC-05 |
| `workflows/sdd-spec-feature.md` | reason list adds a wave handoff's item 2 | AC-06 |
| Living Spec targets of `PROP-review-plan-completeness-target` | rules 29-34, roles row, spec-bundles §4.6, UC Scenario 3, design sentence | AC-07 |
| guidance tests | new `test_review_plan_completeness_guidance.py`; pins in `test_effort_procedure.py`, `test_role_contracts.py`, `test_review_fanout_guidance.py` | AC-08 |

Design: `DESIGN-spec-wave-execution` (`design.md` "Item 1 identifies changed files" paragraph) restates the handoff
items; its items 2 and 4 summary gains the omitted, deferred or substituted deliverables and the owed-deliverable
carry. `CAP-DLV-spec-bundles` §4.6 owns the item list; `worker-records.md` is the procedure source.
Domain and operations: unaffected; `docs/domain/` and `docs/operations/` hold no review, severity or wave-handoff
statement (blueprint section 6). Architecture: unaffected per the blueprint's section 3 search of
`docs/architecture/`.

### Planned Boundaries:
- `docs/capabilities/delivery/`
- `docs/designs/delivery/DESIGN-spec-wave-execution/`
- `docs/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/code-reviewer.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md`
- `packages/devkit-spec/tests/integration/bundles/spec/`

### Excluded Boundaries:
- `packages/devkit-spec/src/devkit_spec/features/`
- `docs/decisions/`

## 3. Component & Interface Design

The design below is carried from the accepted proposal; the Planning decisions D1-D13 in
`SPEC-review-plan-completeness` section 5 refine it.

### 1. Exception-only wave handoffs with carry-forward hygiene

- `## Wave handoffs` stays exception-only and never restates on-plan tasks. This applies in `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md` ("Recording a wave attempt"), in section 4.6 of `CAP-DLV-spec-bundles` and in `DESIGN-spec-wave-execution`.
- Item 2 (`Plan deviations and reasons`) records any omitted, deferred or substituted `plan.md` commitment or task deliverable.
- Item 4 (`Remaining issues`) carries forward only what is still owed: each deferred deliverable, and each omission whose purpose (D2) is unmet. Each entry names its clearing task or `unassigned` and stays until a task clears it or a record that drops it exists (D7). An in-intent substitution, whose purpose is met, is recorded in Item 2 only and is never carried. Today only admitted expected failures carry forward (`worker-records.md:50`). Item 5 stays next-wave inputs.

### 2. Final `spec-review` Step 2 expansion

Step 2 of `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md:33-37` is retitled `Acceptance criteria and plan completeness`. It applies to every `spec-review` at `review-refine`, the `low`-effort self-review included. Its plan parts apply only where `plan.md` and `tasks.md` exist; a `session` task reviews only the acceptance criteria. It verifies:

1. Every `[AC-NN]` scenario in `spec.md`, edge and error cases included, is tested and passing.
2. Every commitment in `plan.md` is either delivered in the diff or covered by a recorded in-intent reason (D5). The commitments are the components and interfaces, storage and state, error and edge handling, migration or cleanup, and the verification and test plan (the `spec-plan` output sections). The same holds for every checked `tasks.md` item.
   - Commitments come from the versions of `plan.md` and `tasks.md` from before implementation started. In a wave run, that is the first wave's recorded starting HEAD. Edits to either file inside the reviewed range are deviations to verify, not new commitments.
3. Every `## Wave handoffs` attempt's Items 2, 4 and 5 is treated as a claim to verify, never as evidence. Each deviation, deferral and remaining issue is either resolved in the final state or covered as the D7 record rule says.

The procedure text in Step 2 and in `code-reviewer.md` gives the reading order (D3). The capability rule states only the result.

An in-intent guard, the purpose test (D2), keeps sound implementation choices from being reported as omissions. It cites the agreed-intent implementation freedom of `sdd-spec-feature.md:150`.

`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/code-reviewer.md` names the plan and handoff inputs and their reading order, consistent with its unbiased mandate. The `code-reviewer` row of `CAP-DLV-delivery-roles` follows it.

### 3. Lens fan-out hint

In `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/lens-fan-out.md`, the `contract` lens keeps `Steps 1-2`, which now include plan completeness. `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass` stays unchanged: no size or wave-count threshold. One clause notes that a range accumulated over several waves may slice `contract` by area. It is an example of choosing lenses from the work, not a trigger.

### 4. Omission severity

The code-review column of the `review-loop.md` severity table (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md:57-61`) becomes:

- **`P1`**: unchanged. It covers a violated acceptance criterion or contract (an accepted ADR, which a PADR becomes at handoff, included), a correctness defect, data loss or a security issue.
- **`P2`**: a defect with a workaround. It also covers an omission whose purpose (D2) is unmet while the acceptance criteria and contracts hold. That includes a `plan.md` commitment or checked task left undone, and a deferral still carried at final review with no D7 record. A reason recorded in Item 2, `plan.md` or envelope assumptions alone does not lower it (D13).
- **`P3`**: an improvement. It also covers an in-intent change to a `plan.md` commitment with no reason recorded where D5 says, and an omission for which the reviewer cannot quote a purpose.
- **Disclosure never lowers a defect (D4).** One sentence adds that a `P1` or `P2` stays at its level when a handoff, `plan.md` or an envelope records it. A short calibration example follows: a logged deviation that breaks an acceptance criterion is `P1`. A recorded reason still settles an in-intent change whose purpose is met.

### 5. Verification and guidance tests

- Update guidance contract tests under `packages/devkit-spec/tests/integration/bundles/spec/`. The pinned strings are in `test_review_fanout_guidance.py:39`, `test_effort_procedure.py:85-106`, `test_role_contracts.py:139-154,411-415` and `test_bundle_budgets.py`. Add pins for the new Step 2 items, the Item 4 deferral carry and the disclosure sentence, and cite each new rule's test path in its rule.
- Sync `CAP-DLV-delivery-workflows`, `CAP-DLV-delivery-roles`, `CAP-DLV-spec-bundles`, `UC-handle-delivery-problems-and-exceptions` and `DESIGN-spec-wave-execution` as `target-docs.md` lists.

## 4. Verification & Test Plan

- `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/` (guidance pins and byte budgets).
- `wc -c` of `worker-records.md` before (11,211 at `ddab328c9`) and after, for D10.
- `uv run devkit sync` then `uv run devkit sync --check`; `uv run devkit rules check`; lint (`just lint-check devkit-spec`) and type
  checks (`just check devkit-spec`); `just test-affected` without suppressing its full fallback.

## 5. Development decisions

- **Rule 31 and the carried deferral (review-01 finding 2).** D7 grades a deferral still carried at final review
  without a disposing record `P2`, and D13 keeps an unmet-purpose omission `P2` until disposed of; the rule 31 draft
  would cap such a deferral at `P3` when no purpose is quotable. Following D7, rule 31 and the `P3` cell exclude the
  carried deferral, and the `P2` cell and Step 2 item 3 state that it needs no quoted purpose: the handoff that
  carried it is the record of the owed work.
- **Commitment snapshot without waves (review-01 finding 1).** The snapshot is the last commit before the first
  change outside the Unit directory, because the range base of a handed-off spec holds only skeletons.
