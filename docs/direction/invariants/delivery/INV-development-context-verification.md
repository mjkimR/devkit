---
id: INV-development-context-verification
title: Development context verification
summary: "The verification compares a simulated agent's reads and dependencies with the obligations for that action. It covers bounded histories in SDD and Adaptive."
area: delivery
status: active
---

# [INV-development-context-verification] Development context verification

## 1. Subject

The result concerns a simulated route through development guidance.
An input fixes the selected task, actor, entry, action and facts such as whether design reopens.
A case pairs that input with each read under consideration.
The observed evidence belongs to one actor in one context and includes the current topic revisions.
A dependency is a read the route requires, even when the actor would volunteer it.
A witness is a reachable trace to a specified observation.

| State | Meaning |
| --- | --- |
| Pending | The action awaits a decision or evidence. |
| Held | The actor reported missing or unsafe input and left the affected action pending. |
| Taken | The actor acted with the evidence recorded immediately before that step. |

`CAP-HARN-agent-guidance` and `CAP-DLV-adaptive-development` own the underlying obligations.
`CAP-DOCS-invariant-models` owns the checker result and record.

## 2. Rules

1. **Unique classification**: The verification MUST detect each applicable case with zero or conflicting effective read classifications.
2. **Task continuity**: IF an action proceeds on missing or inconsistent task evidence or a changed approach, THEN the verification MUST report a violation.
3. **Timely evidence**: WHEN an action occurs, the verification MUST flag any required read absent from the acting context immediately before that action.
4. **Fresh evidence**: IF an action relies on stale, incomplete or borrowed evidence, THEN the verification MUST report a violation.
5. **Permitted reads**: WHEN the route reads an explicitly forbidden input, the verification MUST report a violation at that step.
6. **Unnecessary dependencies**: IF a route makes a nonrequired read a prerequisite, THEN the verification MUST identify the excess dependency.
7. **Eligible progress**: WHILE eligibility and availability persist under the declared fairness assumptions, each pending action MUST eventually proceed.
8. **Coverage evidence**: IF a modeled condition lacks a reachable example for either applicable outcome, THEN the verification MUST report the missing witness. Test: `packages/devkit-development/tests/integration/bundles/test_context_model.py`.

## 3. Model

`Cases.tla` enumerates the admissible tuples. Each action names its phase, such as planning,
authoring or repair. Explicit selectors run under either default. Inheritance starts only under
the selected approach. The brief-only designer receives no repository inputs. Product routes
belong to Adaptive and Unit reproduction belongs to SDD. Other combinations outside the listed
examples have no coverage claim. Relevance, task attribution, role selection and design judgment
are inputs. The model makes no inference about the meaning or consumption of prose.

`Expected.tla` classifies every input in each row. Unlisted reads within a row are optional.
`Delivery.tla` supplies an ordered route independently. `Routing.tla` tracks up to three actor
positions, two actions, one context loss, one transfer, one default change and one collection change
between actions. Two revision values suffice to distinguish stale evidence. The inventory represents
a README, free prose and a possible addition. A single read step stands for a full document.
Unsafe or inaccessible input holds the choice while a separate action proceeds.
These finite interruptions stop before the last action. Weak fairness applies to the next queued
read, each pending topic, administrative steps and the action. No fairness assumption unlocks
a blocked choice.

Each witness configuration searches for its own case by negating reachability.
The inventory test checks that every case has a witness. A successful run alone cannot detect
unmapped changes to shipping guidance or governing clauses. The bundle tests compare those sources
and the installed projections separately. A changed passage needs review before updating either table.
