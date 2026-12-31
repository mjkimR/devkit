---
id: FB-confirmed-context-input-burden
title: "Reduce manual entry for confirmed assignment recovery"
scope: repo
kind: suggestion
category: redundant-step
target: devkit context refresh --confirm
origin: user
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-31
---

# [FB-confirmed-context-input-burden] Reduce manual entry for confirmed assignment recovery

## 2. Suggestion / Change Request

- **Current Procedure**. An agent reconstructs nine fields before a receipt-free refresh. The caller supplies
  the project, worktree and thread even though the command can inspect all three locally. After a lost task ID,
  the agent needs the original evidence from an independent source.
- **Proposed Procedure**. Evaluate a way to prepare the local fields from the selected checkout and observed
  thread. Show which fields still need independent confirmation without reading any private candidate.
  Keep task identity, assignment and current scope anchored to independent evidence.
- **Expected Benefit**. A returning agent can identify missing evidence before copying a payload or retrying.
- **Cost & Risk**. Losing an independent comparison could direct a read to the wrong checkout.
  Verify mismatched paths, inherited threads, same-name clones and stale assignments before changing the interface.
- **Attempted**. Verified refusal behavior and clarified the reference. No interface change tested.

## Diagnostic Details

- **Reproduction**. Run `uv run devkit context refresh --format json`, then repeat with `--confirm` and `{}` on stdin.
- **Expected / Actual**. Both commands withheld all private fields and gave the same next action.
  The advisory does not list the input sources.
- **Versions**. devkit-dist 0.4.0, reviewed source `7df5e834c`.
- **Conditions**. No verified native assignment channel or receipt.
- **Workarounds Attempted**. The documented simulation with an independent task and assignment returned the next check.
- **Related Assets**. `CAP-DIST-working-context`, distribution command reference and `WorkingContext.execute`.

## Evidence

Both calls exited 2 with `CONTEXT_UNVERIFIED`. The CLI directs the caller to the Host or independent
handoff. The confirmation example recovered its next action with all nine fields but no cached version.

## Disposition

`SPEC-context-selection` lets a bound distinct Codex thread recover its reminders without supplying
any of the nine confirmation fields. The distribution reference separates Git and shell inputs from
the independent evidence needed before acting. Matched Codex trials recovered 12 of 12 first reads.
CLI tests cover shared identity, stale versions, inherited Git overrides, clones and confirmed-only records.
Unsupported callers still need an independent handoff.
