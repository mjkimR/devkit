---
id: PLAN-adaptive-steering
spec: SPEC-adaptive-steering
---

# Technical plan for `SPEC-adaptive-steering`

## 1. Constitution & Invariant Review

Record `ADR-adaptive-steering` before implementation for the added skill and lasting steering policy.
The Host still pursues all authorized work under `ADR-adaptive-goal-completion`. Convergence narrows
authorization. Keep `ADR-adaptive-trial-selection` and all required checks.

## 2. Architecture Overview & Impact

The selected bundle owns both projections. Architecture search at `dd3c74b3b` finds the deployment
inventory in `ARCH-07-deployment`, which needs the second skill. The package ownership and edges in
`ARCH-05-1-containers` and `ARCH-05-2-components` stay intact. No new dependencies.
The domain task identity, `DESIGN-adaptive-extension-schema` fields and interruption recovery
owner remain unchanged. Verify these limits against continuation, the manifest and dirty writer
recovery as described in `PROP-adaptive-steering-target`.

## 3. Component & Interface Design

```text
/steer verb [text] -> adaptive-dev continuation -> Host decision -> active work or recovery
ordinary feedback ------------------------------> Host decision
```

Use the verb table in `SPEC-adaptive-steering`. Both skills use one Host reference for the
controls. Ordinary investigation uses the evidence reference. Convergence limits every loop.

## 4. Storage & State Management

Keep the mode and current constraints beside the unchanged task in existing checkpoints.
Omit completed tasks. No format migration or event history.

## 5. Error Handling & Edge Cases

Reject malformed controls before changes. Hold a conflicting action and preserve independent
work. A failed check keeps existing recovery and authority boundaries.

## 6. Verification & Test Plan

Run `just test adaptive` for projection and installed-consumer behavior (AC-01 and AC-02).
Review Host decisions in the scenarios from `PROP-adaptive-steering-target` against the
projected guidance (AC-02 through AC-09). Asset text checks alone cannot prove agent behavior.
Run lint, type checks, rules and `just test-affected --base main`.
