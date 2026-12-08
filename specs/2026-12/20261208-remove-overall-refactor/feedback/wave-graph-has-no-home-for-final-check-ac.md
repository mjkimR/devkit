---
id: FB-wave-graph-has-no-home-for-final-check-ac
title: A wave graph has no task home for an acceptance criterion the orchestrator verifies
scope: repo
kind: suggestion
category: missing-capability
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-08
---

# [FB-wave-graph-has-no-home-for-final-check-ac] A wave graph has no task home for an acceptance criterion the orchestrator verifies

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `RULE-task-coverage` requires every `[AC-NN]` in a task, and the spec-tasks wave rules require
  literal boundaries outside reserved outputs. An acceptance criterion that only the orchestrator's final check set
  proves (lint, type checks, generated check, sync check, rules check, affected tests on the combined tree) has no
  natural task: a verification-only final wave whose boundary is the unit directory is refused with
  `SPEC_WAVE_RESERVED_OUTPUT`.
- **Proposed Procedure**: state in spec-tasks "Opt-in waves" where such an acceptance criterion goes, for example on
  the task that owns the shared output it depends on, with the final check set run by the orchestrator per
  spec-orchestrate step 5.
- **Expected Benefit**: one less failed wave check and no guesswork when drafting a wave graph.
- **Cost & Risk**: one sentence in spec-tasks; no behavior change.
- **Attempted**: in this session the criterion was attached to the first task (owner of the bundle registration whose
  sync output it covers) and the wave check then reported valid.

## Diagnostic Details

- **Reproduction**: a `## Wave 2` task with `_Boundary:` naming the unit directory and only exit checks, then
  `uv run devkit spec wave check --unit <unit dir>`.
- **Expected / Actual**: expected a valid verification task; actual `SPEC_WAVE_RESERVED_OUTPUT` naming the unit
  directory as reserved.
- **Versions**: repository head of this spec's branch.
- **Conditions**: local-orchestrated Development worker drafting tasks.md.
- **Workarounds Attempted**: attached the criterion to an implementation task; worked.
- **Related Assets**: spec-tasks skill, spec-orchestrate skill (Waves within one activity), `RULE-task-coverage`.

## Evidence

```text
[ERROR]  (SPEC_WAVE_RESERVED_OUTPUT) T-09 boundary '<unit dir>/' intersects reserved '<unit dir>'
[FIX]    Remove the reserved output from the assignment and give its production to the orchestrator
```

## Disposition

Resolved by `SPEC-wave-verification-tiers`. `spec-tasks` and `CAP-DLV-spec-bundles` §4.6 place a final-check acceptance
criterion on a task of the final wave. Verified by
`packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`, the unit's review and `just
test-affected`.
