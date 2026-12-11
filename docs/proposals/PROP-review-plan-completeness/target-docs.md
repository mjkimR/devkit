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
---

# [Blueprint] PROP-review-plan-completeness: Target Living Spec Structure for Plan and Task Completeness Verification in Code Review

This document defines the target blueprint of the Living Spec changes that proposal PROP-review-plan-completeness makes if it is accepted, its capability rule drafts included. It is a hypothesis plan subject to adjustment during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md targets.

---

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-DLV-delivery-workflows` (section 3, appended after **An estimate never gates Development**)

29. **Final review audits plan completeness**: [planned] WHEN a `code-reviewer` pass at `review-refine` reviews a
    Unit that has `plan.md` and `tasks.md`, the reviewer MUST check every `plan.md` commitment and every checked task
    against the diff before it reads `## Wave handoffs`. It MUST then reconcile every handoff attempt's plan
    deviations, deferrals and remaining issues with the final state, treating each entry as a claim to verify. A change
    to a `plan.md` commitment or task is in-intent when the acceptance criterion, contract or plan rationale the
    commitment serves is still met by other means; an omission finding names the purpose left unmet
    (`CAP-DLV-delivery-workflows#no-development-direction-gate`).
30. **Disclosure never lowers severity**: [planned] WHEN a `code-reviewer` finding concerns a deviation or omission
    that a wave handoff, `plan.md` or an envelope records, the reviewer MUST grade it as if it were unrecorded, so a
    violated acceptance criterion or contract stays `P1`
    (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`).
31. **Deferred deliverables carry forward**: [planned] WHEN a wave omits, defers or substitutes a `plan.md`
    commitment or a task deliverable, the orchestrator MUST record it in that handoff's item 2 and carry it in item 4
    of every later handoff until a task clears it or a recorded user or Host decision drops it.

Unchanged and cited, not replaced:

- `CAP-DLV-delivery-workflows#no-development-direction-gate` already says in-intent choices are "recorded" without naming where.
- `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` keeps one `P1` definition per review kind.
- `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass` keeps "no size or scope threshold".
- `CAP-DLV-delivery-workflows#declared-red-handoff` keeps the expected-failure carry, and the carry for deliverables (rule 31 above) sits beside it.

Rule 31 depends on open question `q1`, which decides whether a recorded reason alone may drop a commitment whose purpose is unmet. The "recorded user or Host decision" clause states the recommended option.

### `CAP-DLV-delivery-roles` (section 4 role table, non-rule)

- The `code-reviewer` row, `Writes` cell, changes its tail from "verifies implementation against requirements and checks" to "verifies implementation against requirements, `plan.md` commitments, checked tasks, wave handoffs and checks".

### `CAP-DLV-spec-bundles` (section 4.6 "Task graphs and handoffs", non-rule numbered list)

- Item 2 becomes "Plan deviations and their reasons, including any omitted, deferred or substituted `plan.md` commitment or task deliverable".
- Item 4 adds deferred deliverables: "Remaining issues, every deferred deliverable not yet cleared with its clearing task or `unassigned`, and every admitted expected failure not yet cleared, …, carried forward from earlier handoffs". The rest of the sentence and its citation stay as they are.
- The section adds one sentence saying the handoff stays exception-only: on-plan tasks are not restated.

---

## 2. Use Cases Plan (docs/usecases/)

No change. `UC-drive-development-to-integration` cites the review round, the recurring `P1` and the reconcile-check "omission reason". It does not describe review-step contents or code-review severity tiers. The reconcile "omission" wording is a different concept and stays as it is.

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
| `skills/spec-review/SKILL.md` | Step 2 is retitled `Acceptance criteria and plan completeness`. It adds the commitment derivation, the handoff reconciliation and the purpose test, in the order the proposal's design §2 gives. Steps 1, 3 and 4 and the report block are unchanged (the `severity: "P2"` pin stays). |
| `skills/spec/references/review-loop.md` | The §3 code-review `P2` and `P3` cells change. §3 gets the disclosure sentence with one calibration example, and the omission-waiver reason sentence (D7). |
| `skills/spec/references/worker-records.md` | "Recording a wave attempt" changes items 2 and 4 as in `CAP-DLV-spec-bundles` above and adds the exception-only clause, within about 1 KB (D10). |
| `skills/spec/references/lens-fan-out.md` | The `contract` lens row reads "`spec-review` Steps 1-2, ... against the acceptance criteria and plan commitments". One clause covers the non-threshold multi-wave slicing example. |
| `roles/code-reviewer.md` | Names the `plan.md`, `tasks.md` and handoff inputs and their order, and says handoff entries are claims to verify. |
| `workflows/sdd-spec-feature.md` | Line 150's reason list adds "a wave handoff's item 2" (D5). |
| `packages/devkit-spec/tests/integration/bundles/spec/` | Updates pins in `test_review_fanout_guidance.py`, `test_effort_procedure.py` and `test_role_contracts.py`, and adds pins for the new Step 2 items, the Item 4 deferral carry and the disclosure sentence. `test_bundle_budgets.py` stays green with no budget raise. |

---

## 5. System Before & After Comparison (Before & After)

| Aspect | Before | After |
| --- | --- | --- |
| Final review inputs used | `spec.md` ACs, diff, checks, Living Spec | Adds the `plan.md` commitments and checked tasks first, then `## Wave handoffs` as claims |
| Omission of a plan item while ACs hold | Graded ad hoc (`P2` or `P3`) | `P2` when its purpose is unmet; at most `P3` when the reviewer names no unmet purpose |
| Logged deviation that breaks an AC or contract | Sometimes graded `P2` | Always `P1`: disclosure never lowers a level |
| Cross-wave deferral | May sit in Item 5 and vanish | Carried in Item 4 until cleared or dropped by a recorded decision; the review audits Items 2, 4 and 5 |
| In-intent reason location visible to review | `plan.md`, envelope assumptions (final report comes later) | Adds the wave handoff's item 2 |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Unaffected. `docs/domain/` has no review, severity or handoff document (an `rg` search finds no hits). The terms "commitment" and "purpose test" are procedure wording in the bundle, not domain concepts. | n/a | none |
| Design | `DESIGN-spec-wave-execution` (`design.md:72`): the summary sentence for items 2-5 adds omitted, deferred or substituted deliverables to item 2 and the deferred-deliverable carry to item 4. | `worker-records.md` "Recording a wave attempt" is the procedure source; `CAP-DLV-spec-bundles` §4.6 owns the item list statement; the design restates the mechanism. | Update the sentence; `devkit rules check docs/designs/delivery/DESIGN-spec-wave-execution` |
| Operations | Unaffected. `docs/operations/` has no review or wave-handoff route (an `rg` search finds no hits). The change adds no symptom, command or recovery path. | n/a | none |
