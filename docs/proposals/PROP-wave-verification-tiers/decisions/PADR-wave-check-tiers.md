---
id: PADR-wave-check-tiers
title: Tier wave checks and admit declared red handoffs
summary: For multi-wave spec activities, we run a fast check tier between waves and the complete set only at the final wave, and admit red handoffs only for declared or recorded failing tests, to keep fan-in short without shims, accepting later e2e detection.
proposal: PROP-wave-verification-tiers
# supersedes: [ADR-<slug>]   # write Supersedes in part `ADR-<slug>`: <the replaced clauses>. in Decision Outcome
status: draft
created_at: 2026-12-08
---

# [PADR-wave-check-tiers] Tier wave checks and admit declared red handoffs

## 1. Context & Problem Statement

`ADR-spec-worktree-orchestrator` makes the orchestrator run combined exits before it releases a wave, and
`CAP-DLV-delivery-workflows#green-wave-release` requires every required exit to pass on the combined tree at every
boundary. In practice the orchestrator ran the Unit's whole check set between waves, including the affected e2e
tier and the standalone distribution suite, so fan-in dominated wall time. Green-at-every-boundary also forces a
plan that is broken by design between steps to merge waves or add a shim, which the no-shims decision forbids.

## 2. Decision Drivers

Fan-in time proportional to the wave, not the repository; the same delivery guarantee at the final report and
integration; every intermediate failure named, owned and never fixed by the wrong leaf; no new gate where the
orchestrator's judgment suffices.

## 3. Considered Options

- Keep the full check set at every boundary (today). Safe but serial, and it keeps the shim-or-merge pressure.
- Tier the checks and admit only declared or recorded red tests (selected).
- Tier the checks and also admit red lint and type diagnostics. The commit gate allows them, but they mask the
  signals the between-wave tier exists to give, and they amend the user's agreed red-handoff scope.
- Also admit red rule and sync diagnostics. The commit gate's rules check refuses such a wave commit
  (`FB-wave-commit-refused-by-repo-wide-gate`), which breaks the committed-handoff recovery model.
- Fingerprinted red ledger (the failure reason must match a recorded fingerprint). More precise, but a new
  artifact and gate for a risk the final full run already catches.

## 4. Decision Outcome

- Between waves the orchestrator runs the wave's declared exits, the carried expected-failure tests and the
  project's fast checks (lint, type checks, affected unit and integration tests, and the e2e test files the wave
  added, changed or renamed); the final wave runs every declared exit, whose final-wave part names the project's
  complete verification, and must be fully green, confirmed from the journal, before the final change report. → `CAP-DLV-delivery-workflows` §3 (MUST).
- A non-final wave MAY hand off with failing tests only when `tasks.md` declared them before dispatch by test ID
  with the later task that clears them, or when the test and the source it exercises lie outside every later
  wave's boundaries and the handoff records their IDs; any other failure, and any lint, type, rule or sync failure,
  holds the wave. A recorded failure is repaired by a task appended to the final wave on the causing task's paths.
  → `CAP-DLV-delivery-workflows` §3 (MUST) and `CAP-DLV-spec-bundles` §4.6.
- Every handoff carries the uncleared expected-failure list forward; leaves receive it and do not fix a listed test
  unless they own the clearing task.
  → `CAP-DLV-delivery-workflows` §3 (MUST).

This refines, and does not reverse, the combined-exit clause of `ADR-spec-worktree-orchestrator`.

## 5. Consequences

Fan-in between waves shrinks to the wave's fast tier. A cross-wave e2e regression in a file no wave changed
surfaces at the final wave instead of the next boundary, where repair costs one more round. Plans prefer
expand, migrate, contract ordering so lint, type and rule checks stay green at every boundary.

## 6. Confirmation

The wave reader accepts the red attempt status (or the agreed equivalent) and refuses it on the final declared
wave; the recovery replay releases on red like green; bundle guidance tests pin the tier wording, the
expected-failure list in the implementer brief and the final-wave green requirement.
