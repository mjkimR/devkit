---
id: PROP-review-plan-completeness-target
title: Target Living Spec Structure for PROP-review-plan-completeness
status: draft
proposal: PROP-review-plan-completeness
created_at: 2026-12-11
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/designs/delivery/DESIGN-spec-wave-execution/design.md
  - file: docs/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md
---

# [Blueprint] PROP-review-plan-completeness: Target Living Spec Structure for Plan and Task Completeness Verification in Code Review

This document defines the target blueprint of the Living Spec changes that proposal PROP-review-plan-completeness makes if it is accepted, its capability rule drafts included. It is a hypothesis plan subject to adjustment during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md targets.

---

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-DLV-delivery-workflows` (section 3, appended after **An estimate never gates Development**)

Each draft has one response. The test path names a guidance test file Development creates under `packages/devkit-spec/tests/integration/bundles/spec/`, or an existing one it extends.

29. **Plan commitments verified at final review**: [planned] WHEN a `spec-review` at `review-refine` reviews a Unit
    that has `plan.md` and `tasks.md`, the reviewer MUST verify that every `plan.md` commitment and every checked
    task, as written before implementation started, is delivered in the diff or covered by a reason recorded in
    `plan.md`, a wave handoff's item 2 or an envelope's assumptions.
    `packages/devkit-spec/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`
30. **Handoff entries are claims**: [planned] WHEN a `spec-review` at `review-refine` reads `## Wave handoffs`, the
    reviewer MUST verify each recorded plan deviation, deferral and remaining issue against the final state instead
    of accepting the entry as evidence.
    `packages/devkit-spec/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`
31. **An omission quotes its purpose**: [planned] IF a `spec-review` finding reports a `plan.md` commitment or task
    as omitted without quoting the acceptance criterion, Living Spec contract, ADR or written `plan.md`, `tasks.md`
    or proposal rationale it leaves unmet, THEN the reviewer MUST grade it no higher than `P3`.
    `packages/devkit-spec/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`
32. **Disclosure never lowers a defect**: [planned] WHEN a `spec-review` finding reports a defect that a wave
    handoff, `plan.md` or an envelope records, the reviewer MUST grade it at the level it would carry unrecorded.
    `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py`
33. **Wave deviations recorded**: [planned] WHEN a wave omits, defers or substitutes a `plan.md` commitment or a task
    deliverable, the orchestrator MUST record it in that handoff's item 2.
    `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`
34. **Owed deliverables carry forward**: [planned] WHILE a deferred deliverable, or an omission whose quoted purpose
    is unmet, is neither cleared by a task nor disposed of by an `answer` entry, a `resolution` or a recorded
    follow-up feedback or draft proposal, the orchestrator MUST carry it in item 4 of every later handoff.
    `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`

Unchanged and cited, not replaced:

- `CAP-DLV-delivery-workflows#no-development-direction-gate` already says in-intent choices are "recorded" without naming where.
- `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` keeps one `P1` definition per review kind.
- `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass` keeps "no size or scope threshold".
- `CAP-DLV-delivery-workflows#declared-red-handoff` keeps the expected-failure carry, and the **Owed deliverables carry forward** draft sits beside it.

The **Owed deliverables carry forward** and **An omission quotes its purpose** drafts assume the recommended option of open question `q1`: a reason recorded in item 2 alone does not dispose of an omission whose purpose is unmet. If `q1` is answered otherwise, those two drafts and the `review-loop.md` `P2` cell change together. The grading itself (a carried deferral without a disposing record is `P2` at final review) stays in the `review-loop.md` severity table, not in a capability rule.

### `CAP-DLV-delivery-roles` (section 4 role table, non-rule)

- The `code-reviewer` row, `Writes` cell, changes its tail from "verifies implementation against requirements and checks" to "verifies implementation against requirements, `plan.md` commitments, checked tasks, wave handoffs and checks".

### `CAP-DLV-spec-bundles` (section 4.6 "Task graphs and handoffs", non-rule numbered list)

- Item 2 becomes "Plan deviations and their reasons, including any omitted, deferred or substituted `plan.md` commitment or task deliverable".
- Item 4 adds the owed deliverables: "Remaining issues, every deferred deliverable and every omission with an unmet purpose not yet cleared or disposed of, with its clearing task or `unassigned`, and every admitted expected failure not yet cleared, …, carried forward from earlier handoffs". It cites the **Owed deliverables carry forward** draft once that draft lands. The rest of the sentence and its citation stay as they are. An in-intent substitution appears in item 2 only.
- The section adds one sentence saying the handoff stays exception-only: on-plan tasks are not restated.

---

## 2. Use Cases Plan (docs/usecases/)

- `UC-handle-delivery-problems-and-exceptions`, Scenario 3 ("A choice inside the agreed intent does not stop the work", :119-123): the **Then** step changes its reason list to "in `plan.md`, a wave handoff's item 2, an envelope's assumptions or the final report", matching `sdd-spec-feature.md:150`.
- No other use case changes. `UC-drive-development-to-integration` cites the review round, the recurring `P1` and the reconcile-check "omission reason". It does not describe review-step contents or code-review severity tiers. The reconcile "omission" wording is a different concept and stays as it is.

---

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

- **Architecture: unaffected.** `docs/architecture/` was searched for `spec-review`, `code-reviewer`, `severity`, `wave handoff`, `plan deviation` and `remaining issues`. Every hit stays true:
  - `ARCH-04-delivery-strategy` (:125-126) covers review effort and who reviews, not the review contents.
  - `ARCH-04-1-ecosystem-boundaries` (:96) covers read-only role scope.
  - `ARCH-08-1-agent-output` (:109) and `ARCH-08-2-resource-taxonomy` (:147) cover rule severity, an unrelated concept.
- **Decisions: no PADR.** `ADR-review-loop` fixes one `P1` definition per review kind and requires severity on every finding at every effort (`docs/decisions/2026-11/20261102-review-loop.md:143-144`). The proposal keeps the code-review `P1` definition, and the `P2`/`P3` cells are not ADR clauses.

---

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

These are bundle source changes, projected to `.devkit/managed/` by `devkit sync`. All paths are under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.

| File | Change |
| --- | --- |
| `skills/spec-review/SKILL.md` | Step 2 is retitled `Acceptance criteria and plan completeness` and applies to every review at `review-refine`, self-review included. It adds the pre-implementation commitment list, the reading order (commitments before handoffs), handoff entries as claims and the purpose test (proposal design §2, D2-D3). Steps 1, 3 and 4 and the report block are unchanged (the `severity: "P2"` pin stays). |
| `skills/spec/references/review-loop.md` | The §3 code-review `P2` and `P3` cells change (proposal design §4). §3 gets the disclosure-never-lowers-a-defect sentence with one calibration example, and the D7 sentence naming the records that drop or carry an obligation, used for both waivers and the final-review grading of carried deferrals. |
| `skills/spec/references/worker-records.md` | "Recording a wave attempt" changes items 2 and 4 as in `CAP-DLV-spec-bundles` above and adds the exception-only clause, within about 1 KB (D10). |
| `skills/spec/references/lens-fan-out.md` | The `contract` lens row reads "`spec-review` Steps 1-2, ... against the acceptance criteria and plan commitments". One clause covers the non-threshold multi-wave slicing example. |
| `roles/code-reviewer.md` | Names the `plan.md`, `tasks.md` and handoff inputs and their order, and says handoff entries are claims to verify. |
| `workflows/sdd-spec-feature.md` | Line 150's reason list adds "a wave handoff's item 2" (D5), matching `UC-handle-delivery-problems-and-exceptions` Scenario 3. |
| `packages/devkit-spec/tests/integration/bundles/spec/` | Updates pins in `test_review_fanout_guidance.py`, `test_effort_procedure.py` and `test_role_contracts.py`, and adds pins for the new Step 2 items, the Item 4 deferral carry and the disclosure sentence. `test_bundle_budgets.py` stays green with no budget raise. |

---

## 5. System Before & After Comparison (Before & After)

| Aspect | Before | After |
| --- | --- | --- |
| Final review inputs used | `spec.md` ACs, diff, checks, Living Spec | Adds the pre-implementation `plan.md` commitments and checked tasks, then `## Wave handoffs` as claims, in every `review-refine` review |
| Omission of a plan item while ACs hold | Graded ad hoc (`P2` or `P3`) | `P2` when the finding quotes an unmet AC, contract, ADR or written rationale; otherwise at most `P3` |
| Logged deviation that breaks an AC or contract | Sometimes graded `P2` | Always `P1`: disclosure never lowers a defect; a recorded reason settles only an in-intent change whose purpose is met |
| Cross-wave deferral | May sit in Item 5 and vanish | Carried in Item 4 until a task clears it or an `answer`, `resolution` or follow-up record disposes of it; still carried at final review without such a record, it is `P2`; the review audits Items 2, 4 and 5 |
| In-intent reason location visible to review | `plan.md`, envelope assumptions (final report comes later) | Adds the wave handoff's item 2 |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Unaffected. `docs/domain/` has no review, severity or handoff document (an `rg` search finds no hits). The terms "commitment" and "purpose test" are procedure wording in the bundle, not domain concepts. | n/a | none |
| Design | `DESIGN-spec-wave-execution` (`design.md:72`): the summary sentence for items 2-5 adds omitted, deferred or substituted deliverables to item 2 and the deferred-deliverable carry to item 4. | `worker-records.md` "Recording a wave attempt" is the procedure source; `CAP-DLV-spec-bundles` §4.6 owns the item list statement; the design restates the mechanism. | Update the sentence; `devkit rules check docs/designs/delivery/DESIGN-spec-wave-execution` |
| Operations | Unaffected. `docs/operations/` has no review or wave-handoff route (an `rg` search finds no hits). The change adds no symptom, command or recovery path. | n/a | none |
