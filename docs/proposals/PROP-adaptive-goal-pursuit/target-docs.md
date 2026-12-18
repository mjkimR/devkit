---
id: PROP-adaptive-goal-pursuit-target
title: Target Living Spec Structure for PROP-adaptive-goal-pursuit
status: draft
proposal: PROP-adaptive-goal-pursuit
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] PROP-adaptive-goal-pursuit: Pursue ambiguous goals through verified outcomes

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-DLV-adaptive-development`

Extend Summary and In-Scope to cover pursuing a delegated outcome within the existing entry.
Keep the original clarification rule name on delivery to preserve its ID.

1. **Goal clarification**: Replaces **Adaptive clarification**. WHEN an action needs clarification, the Host MUST limit questions to consequential user decisions still missing after checking known answers and available project evidence.
2. **Outcome evidence**: WHEN the user delegates an outcome, the Host MUST assess success against the original request and constraints through representative usage, labelling inferred criteria as provisional.
3. **Comparable gains**: WHEN claiming improvement, the Host MUST support the gain with comparable baseline and result evidence that preserves required behavior.
4. **Revised measure**: WHEN revising a success measure, the Host MUST explain the change and its effect on comparison with the original target.
5. **Goal pursuit**: WHILE an outcome remains unmet and a useful authorized action remains within limits, the Host MUST continue with such an action independent of any pending user decision.
6. **Outcome checkpoint**: WHEN updating current context for an unfinished outcome, the Host MUST preserve the best verified result or lack of one, remaining limits and unresolved dependencies needed for the next action.
7. **Outcome report**: WHEN reporting a delegated outcome, the Host MUST compare observed results with the request, identifying remaining gaps and the evidence for any stopping condition.

Keep `CAP-DLV-adaptive-development#changed-direction` and `CAP-DLV-adaptive-development#truthful-verification`.
A successful proxy never authorizes relaxing an explicit constraint. A partial result does not waive
`CAP-DLV-adaptive-development#whole-sequence-review` or `CAP-DLV-adaptive-development#green-batch-landing`.

## 2. Use Cases Plan (docs/usecases/)

Update the summary, goal, scope and postconditions in `UC-advance-an-idea` to distinguish a bounded
action from a delegated result. In steps 4–7, choose a representative check, act, verify and repeat
while useful work remains. Return the achieved result or a specific gap. Keep existing checks and
sequence handling. Extend 3a to revalidate affected assumptions on resume, 4a to continue independent
work and 5a to hold only the action requiring changed authority. Map the five cases in
`PROP-adaptive-goal-pursuit` §4 to acceptance scenarios, including a stale input and a faster wrong hit.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

`PADR-adaptive-goal-completion` explains the changed clarification rule and delegated endpoint.
It preserves the authority and mutable context of `ADR-adaptive-development-and-research`.
No supersession is needed.

At `9bf233cd61c5abc8f2cf5018da411b03df041386`, an architecture search for adaptive, goal pursuit,
current context, clarification and outcome evidence found no structural change needed.
`ARCH-04-2-delivery-policy` §3 still governs writer isolation. `ARCH-05-1-containers` and
`ARCH-05-2-components` retain wheel ownership, feature edges, independent installation and document
maintenance. `ARCH-07-deployment` still deploys one entry and leaves current context project-owned.
No package, schema, runtime dependency, role or deployment asset type changes.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

In the adaptive bundle, put the endpoint distinction at entry and completion. Use the existing discovery
reference for decision dependencies, evidence and iteration for representative comparisons, and
current context for resume. Preserve Host-only editing and all existing checkpoint triggers.
Use Goal and intended usage for the request, Run and verify for source-specific evidence, Open questions
and limitations for blockers and remaining allowance, and Next useful action for recovery.
Keep the In flight sequence pointer and ownership intact. Add example coverage in the adaptive bundle's
integration tests and review actual agent runs separately.

## 5. System Before & After Comparison (Before & After)

The existing entry continues useful actions. The proposed guidance checks whether they add up to the
requested result, even within one batch. A user asking only for one action sees no extra process.

## 6. Formal Responsibility Impact and Maintenance

Source identity and lookup evidence are in `MAT-adaptive-goal-pursuit-evidence`.

| Responsibility | Statement owner and impact | Maintenance and verification |
| --- | --- | --- |
| Domain | `CAP-DLV-adaptive-development#changed-direction` keeps authority with the user. Provisional checks create no new domain entity or lifecycle. | Review G3 for independent work without changing the constraint. |
| Design | `CAP-DLV-adaptive-development` owns the evidence and continuation drafts. The resolver and state files in `DESIGN-adaptive-extension-schema` do not interpret goal evidence. | Update guidance and test G1, G2 and G5. Keep schema and command interfaces unchanged. |
| Operations | `CAP-DLV-adaptive-development#current-context-record` retains checkpoint timing and ownership. No additional failure code or recovery route is introduced. | Exercise G3 and G4 with the existing context and boundary checks. Verify unresolved work and remaining allowance survive. |
