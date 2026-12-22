---
id: PLAN-adaptive-single-trial
spec: SPEC-adaptive-single-trial
---

# Technical plan for `SPEC-adaptive-single-trial`

## 1. Constitution & Invariant Review

Clarify the comparison scope under `ADR-adaptive-trial-evidence` and `ADR-adaptive-trial-selection`.
`ADR-adaptive-single-trial` records the explicit choice for the ordinary path.
The independent comparison and fallback for competing trials stay in force.

## 2. Architecture Overview & Impact

Only the existing adaptive Host chooses the comparison. Architecture search at `c46602a5d` shows
no trial-specific structure. `ARCH-05-2-components` still assigns the bundle to devkit-adaptive.
No new identities, extension fields or recovery procedures affect domain, design or operations.
Verify against the bundle references and `DESIGN-adaptive-extension-schema` boundaries.

## 3. Component & Interface Design

```text
one candidate vs verified result -> Host comparison -> retained checks
competing approaches -> independent reproduction -> retained checks
```

Use the selection decision, including serialized competitors, to choose the path before comparison.
Apply that choice during convergence. Keep independent batch review separate.

## 6. Verification & Test Plan

Check the guidance in the bundle integration tests and the installed projection.
Walk a single cache change, a skipped test, an inconclusive result and one surviving competitor
against AC-01 through AC-04. Run `just test adaptive`, lint, type checks and affected tests.
