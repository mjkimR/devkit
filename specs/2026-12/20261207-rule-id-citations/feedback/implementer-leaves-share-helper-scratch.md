---
id: FB-implementer-leaves-share-helper-scratch
title: Concurrent implementer leaves overwrite each other's helper scripts in a shared scratch directory
scope: repo
kind: suggestion
category: missing-capability
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-implementer-leaves-share-helper-scratch] Concurrent implementer leaves overwrite each other's helper scripts in a shared scratch directory

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The `implementer` row of the payload table lists the worktree, baseline, task IDs, literal
  edit paths, reserved outputs and permitted read-only checks. It names no private scratch location, so concurrent
  leaves of one wave choose their own helper-file paths. Leaves that run on the same host can resolve to the same
  session scratch directory.
- **Proposed Procedure**: Give each `implementer` leaf its own ignored scratch subdirectory, for example
  `<probe path>/<task ID>/`, in the same way the `code-reviewer` row gives each lens its own probe subdirectory.
  Tell the leaf to keep helper scripts and lists there, and never in a shared temporary directory.
- **Expected Benefit**: Concurrent leaves no longer overwrite or run each other's helpers. The orchestrator no longer
  needs a word-level audit of the combined diff to rule out writes one leaf made on another leaf's behalf.
- **Cost & Risk**: One more payload field per leaf. A leaf that ignores it is no worse off than today.
- **Attempted**: Observed in this session. Six concurrent leaves edited disjoint Living Spec files. Three reported
  that a sibling overwrote their `reflow.py` or file list in the shared session scratchpad. One ran a sibling's
  script by mistake against files outside its own boundary; the script reported a failure and wrote nothing. The
  orchestrator's base-to-head word-level comparison found no foreign edit.

## Diagnostic Details

- **Reproduction**: Dispatch several `implementer` leaves concurrently in one checkout without naming a scratch
  path. Leaves that write helpers to the host's session scratch directory under common names collide.
- **Expected / Actual**: Expected: each leaf's helpers stay private. Actual: same-named helper files were overwritten
  mid-run.
- **Versions**: devkit at `a825e6b28`.
- **Conditions**: native host, one activity checkout, Wave 1 of a six-leaf graph.
- **Workarounds Attempted**: The leaves moved their helpers into per-task subdirectories after the collision. The
  orchestrator verified the combined diff against the base word by word.
- **Related Assets**: `spec-delegate` `references/payload.md` (`implementer` row, Lens leaves section),
  `spec-orchestrate` "Waves within one activity" step 4.

## Evidence

```text
Leaf T-03: "my first helper script, scratchpad/reflow.py ... was overwritten partway through by a different script"
Leaf T-04: "my scratchpad file list was overwritten mid-run ... I rebuilt it as T04-files.txt"
Leaf T-06: "Once, I ran another leaf's script by mistake: it targets docs/decisions/2026-11 ... reported COUNT 0 and FAILED"
Orchestrator: compare_rules.py a825e6b28 -> structural problems: 0; every word-level change a citation replacement
```

## Disposition

Resolved by `SPEC-wave-verification-tiers`. Each leaf gets its own `<probe path>/<task ID>/` scratch directory as an
assigned path (the `implementer` payload and role, `spec-orchestrate` step 3, `CAP-DLV-delivery-roles`). Verified by
`packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`, the unit's review and `just
test-affected`.
