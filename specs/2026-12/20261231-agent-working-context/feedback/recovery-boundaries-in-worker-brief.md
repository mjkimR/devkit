---
id: FB-recovery-boundaries-in-worker-brief
title: "Include contract targets and guidance inventories in the initial worker scope"
scope: repo
kind: friction
category: other
target: spec-delegate development-worker payload
origin: agent
severity: blocked
recurring: false
status: open
created_at: 2026-12-31
---

# [FB-recovery-boundaries-in-worker-brief] Include contract targets and guidance inventories in the initial worker scope

The gap concerns scope evidence for required outputs in a sibling worktree.

## 1. Friction / Question

- **Context**. The first implementation wave needed capability markers, reference codes and changed guidance digests.
- **Expectation**. The worker can complete all mandatory checks within the assignment.
- **Actual**. Approval review refused the contract edits. The combined check could not pass and the wave stopped.
- **Workaround**. The Host obtained explicit authorization for the targets, glossary and reviewed inventory.
  The recovery turn included the exact paths in its brief.
- **Suggestion**. At dispatch, compare the proposed targets, model inventory and shared verification inputs
  with the available authorization. Name each required path and its authority before the wave starts.

## Diagnostic Details

- **Reproduction**. See the first held attempt in `TASKS-agent-working-context` and `envelopes/worker-01.yaml`.
- **Expected / Actual**. A narrowed single-capability edit was also refused. Neither request wrote the target.
- **Versions**. Development handoff `c91122e8`, held attempt `eb934b42`.
- **Conditions**. Codex emulated worktree boundaries with separate approvals.
- **Workarounds Attempted**. The second attempt applied the authorized edits and verified the resulting inventory.
- **Related Assets**. `spec-delegate`, `spec-orchestrate`, `CAP-HARN-agent-guidance` and `context_spans.tsv`.

## Evidence

The held wave recorded 25 failing unit or integration checks and one E2E failure. Following the brief
budget fix, contract additions and reviewed inventory change, both complete selections passed at `7df5e834c`.
