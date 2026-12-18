---
id: PLAN-adaptive-goal-pursuit
spec: SPEC-adaptive-goal-pursuit
---

# Technical Plan: `SPEC-adaptive-goal-pursuit` Pursue ambiguous goals through verified outcomes

## 1. Constitution & Invariant Review

None. `ADR-adaptive-goal-completion` authorizes tightening clarification. The proposal premises still hold
at 9e6306c5b. Searching architecture for adaptive, goal pursuit, current context, clarification and outcome
evidence confirms unchanged writer isolation (`ARCH-04-2-delivery-policy`), ownership and dependencies
(`ARCH-05-1-containers`, `ARCH-05-2-components`) and single entry deployment (`ARCH-07-deployment`).

## 2. Architecture Overview & Impact

- US-1 / AC-01. Keep the endpoint choice and completion test at the existing entry so routine checks suffice.
- US-2 / AC-02, AC-04, AC-05. Use evidence-and-iteration for correctness before comparison, changed measures,
  recovery and resource limits. The Host owns the decision to continue. No command or feature edge changes.
- US-2 / AC-03. Keep decision dependencies in discovery and recovery in current-context. Reuse existing
  headings and triggers to keep the verified result separate from unfinished work.

Follow `PROP-adaptive-goal-pursuit-target`. `CAP-DLV-adaptive-development` owns the behavior and
`UC-advance-an-idea` illustrates it. Repair decision links in `ADR-adaptive-goal-completion`.
At 9e6306c5b the entry and references own judgment. No design change to `DESIGN-adaptive-extension-schema`
or the context parser, domain change to user authority, or operational change to validation and recovery
commands. Check these limits in G1 and G3.

## 6. Verification & Test Plan

Run `uv run pytest packages/devkit-adaptive/tests/integration/bundles` for the guidance and
exercise G1–G5 separately with agent decisions on controlled inputs. Compare lookup results at the
same revision with and without the shortcut, repeating identical queries. Count simulated calls under both caps.
Use the Planning lookup as baseline for correctness only. No speed claim from simulated inputs.
Run `just lint-check`, `just check`, `just test-affected --base 64b8097ce`, adaptive installed-consumer
E2E, rules and sync checks. Reuse only evidence whose source and inputs still apply.
