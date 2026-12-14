---
id: PLAN-polish-skill-verification
spec: SPEC-polish-skill-verification
---

# Verification plan

## Constitution & Invariant Review

`ADR-essential-delegation-package`, `ARCH-05-2-components` and `CAP-DIST-essential-bundle` keep this an
opt-in content asset. The script is a bundled, optional standard-library tool with no package dependency.
No feature edges, runtime services or ADR changes.

## Architecture Overview & Impact

The router selects the checklist, critic and verification reference. The script supplies structural evidence.
The Host compares meaning and retains exclusive edit responsibility. Update the existing capability rule.

## Component & Interface Design

```text
snapshot -> independent critique -> edits -> semantic comparison -> selected probes -> report
    |                                    |
    +----------- structural checks ------+
```

`python3 scripts/inspect_skill.py TARGET` prints stable UTF-8 lines. Exit 0 for supported clean input,
1 for defects, 2 for incomplete inspection. Use manual checks for gaps. Inspect links without executing content.

## Storage & State Management

Keep the original snapshot and a focused before/after record in per-run scratch. Preserve the target name
when checking the original. No installation changes or persistent cache.

## Error Handling & Edge Cases

Failures in the baseline remain distinguishable from regressions. Never treat a skipped check as passing.
Restore changed obligations before retrying affected checks. Keep independent verification separate from
reusing an earlier check of the identical input.

## Verification & Test Plan

Run the essential bundle integration tests for review instructions (AC-01), changed defaults and handoffs
(AC-02), probe selection (AC-03) and script fixtures (AC-04). Inspect the helper on the skill itself.
Run just lint-check, just check, just test-affected and document rules. Reuse evidence only for unchanged inputs.
