---
id: PLAN-adaptive-task-entry
spec: SPEC-adaptive-task-entry
---

# Technical Plan for `SPEC-adaptive-task-entry`

## 1. Constitution & Invariant Review

`ADR-task-approach` already supersedes the shared-only decision for identified tasks.
Searching architecture for adaptive, development approach, task approach and current context confirms
that the entry preserves writer isolation in `ARCH-04-2-delivery-policy`, the wheel graph and Host
verification in `ARCH-05-1-containers` and `ARCH-05-2-components`, and opt-in assets with
project-owned context in `ARCH-07-deployment`. No dependency or activation change.

## 2. Architecture Overview & Impact

The adaptive bundle at a6ae69cd6 still reads project policy as task identity. Use the existing resolver
because it preserves provenance across checkouts without storing history. Keep the experiment and
goal completion guidance on this head. Follow `PROP-adaptive-task-entry-target`.

- Domain (US-1, AC-01, AC-03). Reuse the request in `CAP-DIST-sync-and-transactions#task-continuity`.
  Check the wheel alone and simultaneous SDD obligations.
- Design (US-2, AC-02). The skill and its delegation and current-context references implement
  `CAP-DLV-adaptive-development`. Test the projection and replay an interrupted batch.
- Operations (US-2, AC-04). Update recovery in `UC-advance-an-idea` and entry examples in the README
  and install guide. Check refusal snapshots. No separate service, schema or migration.

## 3. Component & Interface Design

Host → `uv run devkit config task-approach` → task → roles and resume.
Send JSON on stdin once for new work with task_id and optional explicit entry. On continuation
supply expected task_id, state and all attributable evidence without entry. Read project for inspection
and task for routing. The Host verifies identity, liveness and permissions independently.

## 4. Storage & State Management

Keep the unchanged task object in prose alongside the goal and working source until completion.
Coordinate one writer and preserve unrelated facts and the separate sequence pointer.

## 5. Error Handling & Edge Cases

Show policy errors before ARGUMENT_INVALID or TASK_APPROACH_UNRESOLVED. Stop on an SDD result or
an ownership mismatch. Do not manufacture a new task to recover an old one.

## 6. Verification & Test Plan

Run `uv run pytest packages/devkit-adaptive/tests` including installed consumers, `just lint-check`,
`just check`, `just test-affected --base 2ca29a6e9`, rules and sync checks. Reuse results only for
unchanged inputs. Compare the same timed workload and coverage with the experiment disabled and
enabled on one machine. Distinguish CLI and Git observations from simulated Host choices.
