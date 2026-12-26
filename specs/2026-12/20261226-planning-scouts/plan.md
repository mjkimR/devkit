---
id: PLAN-planning-scouts
spec: SPEC-planning-scouts
---

# Technical plan for `SPEC-planning-scouts`

## 1. Constitution & Invariant Review

No conflict or ADR change. Before edits read the following originals.

- AC-01 uses `ADR-decision-context` §4, `CAP-DLV-proposal-planning#moonshot-brief`,
  `ADR-adaptive-host-discretion` §4 and `CAP-DLV-adaptive-development#governing-documents`.
  The partial replacement of `ADR-adaptive-kernel-recast` §4 removed a reviewer requirement but retained the
  governing document names. Check `CAP-DIST-essential-bundle#active-delegation`,
  `CAP-DIST-essential-bundle#unit-size` and `CAP-HARN-agent-guidance#explicit-orchestration-unchanged`
  together. The relaxation in `ADR-orchestrate-fewer-limits` §4 preserves these handoffs.
- AC-02 follows the user's trial limits in `SPEC-planning-scouts` §§4 and 6 and
  `MAT-planning-scouts-trial` sections Paired runs and Measurement and decision.
  Keep the ordinary evidence and review duties of `CAP-DLV-delivery-roles` §4 and
  `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`.
- AC-03 uses `ADR-decision-discovery` §4 and the Scout role's Return section.
  Do the initial lookup under `CAP-HARN-agent-guidance#decisions-before-choices` in both arms.

## 2. Architecture Overview & Impact

The ordinary Planning reference and Scout role at `62d3be7d35bc37dba22d4cf27902f06a2e745563`
still put evidence before challenge. The Scout role's generic search example omits a mode.
Keep the supplement outside the bundle during measurement to avoid changing the control.

For US-1 the Host runs four matched pairs in direct medium Planning. Use fixed text extracts,
one bounded Scout assignment after lookup, a challenger and a written handoff. For US-2 a fresh developer
edits guidance and the permitted fixture cases. Compare initial, mutated and repaired cases to an independent
key and read the verdicts against the combined edits. The Unit retains the evidence and decision.

Only a verified win activates `PROP-planning-scouts-target`. Then use the existing Planning reference
and Scout role for the examples, with integration tests and the capability as rule owner.
A failed or unverified comparison retains ordinary guidance and records the reason.

- Design stays with the existing `CAP-DLV-workflow-envelopes` fields. The disposable fixture has no runtime reader.
- Domain and operations retain the role table in `CAP-DLV-delivery-roles`, request states in
  `INV-request-ownership` and the Scout's failed and needs_input routes. Check stale and unavailable evidence.
- `ARCH-04-1-ecosystem-boundaries`, `ARCH-04-delivery-strategy`, `ARCH-05-1-containers` and
  `ARCH-05-2-components` keep generic agents in essential and the existing Planning worker and leaf split.
  No package edge, user action, command, storage format or recovery procedure changes.

## 6. Verification & Test Plan

- AC-01 compares all allowed and forbidden fixture IDs and text. Check both lost permissions, the Adaptive-only
  exemption, source reads, independent challenge, verdicts and repairs. Count missed obligations, exceptions,
  incorrect applications and false alarms separately.
- AC-02 checks the Host's raw monotonic intervals and model usage per arm against the paired protocol.
  Include cached input once per call. Test equality of tokens as failure and exact 120% time as passing.
  Report withdrawals, reruns or gaps without credit. Verify the resulting adoption decision against §6 of the spec.
- AC-03 compares a scoped text miss, unreadable source, stale result and conflicting claims with the role contract.
  Confirm text-only reads throughout. After a win, exercise both examples with search installed and check all effort,
  routing, isolation and evidence cases in `PROP-planning-scouts-target` using the bundle integration tests.
- Run `just lint-check`, `just check`, `just test-affected --base main` with automatic fallback,
  selected E2E checks, `uv run devkit rules check --ci --base main` and workflow checks.
  Reuse measurements only for the pinned unchanged sources. Compare the final tracked range to the decision.
