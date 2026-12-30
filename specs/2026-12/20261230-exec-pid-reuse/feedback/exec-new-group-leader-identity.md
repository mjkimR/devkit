---
id: FB-exec-new-group-leader-identity
title: Check ownership when a secondary group and leader first appear together
scope: repo
kind: suggestion
category: other
target: packages/devkit-agt/src/devkit_agt/features/isolated_execution/repositories/runtime.py
origin: agent
severity: noise
recurring: false
status: open
created_at: 2026-12-30
---

# [FB-exec-new-group-leader-identity] Check ownership when a secondary group and leader first appear together

This concerns the evidence used for initial process group discovery.

## 2. Suggestion / Change Request

- **Current Procedure**: A child with a known parent establishes a secondary group. The same scan can then admit a leader by group membership alone.
- **Proposed Procedure**: Check whether an inconsistent process snapshot can combine members of different group lifetimes during first discovery. If so, require sufficient identity evidence before cancellation.
- **Expected Benefit**: Bound the risk of signalling a stranger when process enumeration spans group lifetimes.
- **Cost & Risk**: Stronger requirements could prevent discovery of legitimate orphans or delay cancellation.
- **Attempted**: Simulated discovery only. A real OS collision in one scan remains unverified.

## Diagnostic Details

- **Reproduction**: Call `_discover` with direct child 200, its child 301 in group 300 and PID 300 with parent 1 in group 300. Start with only group 200 established.
- **Expected / Actual**: Determine the authority for adopting 300. The synthetic table admitted it without a previously recorded leader or known parent.
- **Versions**: Observed in f7c52d053. The same membership condition exists in e40a6e23d.
- **Conditions**: In-memory process rows in one enumeration. No live group was probed or signalled.
- **Workarounds Attempted**: None.
- **Related Assets**: `CAP-HARN-isolated-execution` §3 rules 5 and 9, `test_terminal_guards.py`.

## Evidence

```text
Initial groups {200}, empty known map.
Observed PID, parent, group rows (200,1,200), (301,200,300), (300,1,300).
Resulting known PIDs 200, 301 and 300.
```
