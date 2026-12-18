---
id: PLAN-adaptive-parallel-exploration
spec: SPEC-adaptive-parallel-exploration
---

# Technical Plan for `SPEC-adaptive-parallel-exploration`

## 1. Constitution & Invariant Review

No conflicts. `ADR-adaptive-trial-selection` keeps direct coordination under
`ADR-adaptive-kernel-recast`. The architecture search for adaptive, delegation, parallel writers
and trials confirms isolation in `ARCH-04-2-delivery-policy`. The existing roles, package ownership
and projection in `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`, `ARCH-05-1-containers`
and `ARCH-07-deployment` need no edits because no authority, dependency or asset type changes.

## 2. Architecture Overview & Impact

At f149368b8, `ADR-adaptive-goal-completion` and `ADR-adaptive-trial-evidence` already apply.
Assume the comparison wraps existing per-trial checks because those checks alone cannot establish
independent selection. Keep the local branch inside the original scope and stop condition as
`MAT-adaptive-parallel-replay` recommends. Start small as in `MAT-adaptive-parallel-exploration-moonshot`.

- Design (US-1, AC-01–03 and AC-06). Route competing methods to delegation guidance. Separate
  shortlist, reviewer reproduction and combined review. Reflect selection in
  `CAP-DLV-adaptive-development` and `UC-advance-an-idea` per `PROP-adaptive-parallel-exploration-target`.
- Domain (US-2, AC-04–05). Keep ordinary task identity and `CAP-DLV-adaptive-development#bounded-evidence`.
  Check the artifact against its exact source. No persisted format changes.
- Operations (US-2, AC-04–05). Keep the interruption path in the tier guidance and
  `CAP-DLV-adaptive-development#current-context-record`. Test dirty ownership and fresh application.
  No new incident route.

## 5. Error Handling & Edge Cases

Hold unresolved owners. Preserve every returned result before release. Apply bounded repair to task
failures. Keep the verified result if independent evaluation cannot run within authority.

## 6. Verification & Test Plan

Run `uv run pytest packages/devkit-adaptive/tests/integration/bundles` for guidance and exercise
PE1–PE5 on small build inputs and real boundary commands. Inspect actual test lists, equal starts,
reapplication and a failing combined check. Compare the same inputs with the guidance change disabled
using the original files from f149368b8. Separate simulated scheduling from observed checks.
Run `just lint-check`, `just check`, `just test-affected --base 5b468d3d0`, installed consumer tests,
rules and sync. Reuse source checks only for unchanged implementation and tests.
