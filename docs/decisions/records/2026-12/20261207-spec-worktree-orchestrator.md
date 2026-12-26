---
id: ADR-spec-worktree-orchestrator
title: One orchestrator per spec worktree
summary: "For concurrent implementation in one spec, we give one orchestrator disjoint leaf assignments and combined verification, to retain one reviewed worktree, accepting limited writer attribution on emulated hosts."
proposal: SPEC-spec-wave-execution
status: accepted
created_at: 2026-12-07
---

# [ADR-spec-worktree-orchestrator] One orchestrator per spec worktree

Superseded in part by `ADR-lead-shared-worktree`: the clause "`ADR-worktree-isolated-parallel-workers` retains its separate-worktree decision for independent adaptive writers, including nested adaptive writers" for the subagents of a lead only.

Superseded in part by `ADR-adaptive-host-discretion`: the clause "`ADR-worktree-isolated-parallel-workers` retains its separate-worktree decision for independent adaptive writers, including nested adaptive writers" only.

Superseded in part by `ADR-sdd-delegation-depth`: the sentence "The deepest chain is Host → activity worker → leaf." in §4 only.

## 1. Context & Problem Statement

Independent consumers of a verified interface can be implemented concurrently. Their acceptance checks and final review belong to the same spec. A shared checkout can show that a change falls outside all assignments, but an aggregate diff cannot identify who touched a sibling's file.

## 2. Decision Drivers

- Keep one owner of the combined checkout, index, Unit records and review.
- Catch accidental scope and integration mistakes before dependent work starts.
- Support emulated host boundaries within the existing depth and authority limits.

## 3. Considered Options

- Per-leaf worktrees identify each submitted diff, at the cost of setup, serial integration and cleanup per assignment.
- One orchestrator and disjoint leaves in a shared spec worktree (selected). This verifies the combined result once per wave and carries the attribution limitation of a shared checkout.
- Require confinement or attribution to enable concurrency. The inspected Claude Code, Codex and Antigravity projections provide neither guarantee by themselves, so this would serialize independent work on all three.

## 4. Decision Outcome

- Each spec activity has one worktree and one orchestrator, the activity worker in orchestrated mode or the Host in direct mode. → `ARCH-04-1-ecosystem-boundaries` §4 (MUST).
- The orchestrator permits concurrent disjoint leaves on emulated hosts after canonical path and output checks, and applies independent writer attribution when available. → `CAP-DLV-delivery-roles` §4.1 (MUST).
- The orchestrator verifies the union of actual changes, runs combined exits and writes shared records and wave commits. When concurrent emulated-host leaf writes contribute to a spec, the orchestrator commissions an independent whole-spec `code-reviewer` at every effort. This overrides low-effort author self-review for code. Reconciliation follows its existing effort policy. → `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` and `ARCH-04-delivery-strategy` §2.3 (MUST).
- A writing leaf has no delegation or Git write authority. The deepest chain is Host → activity worker → leaf. → `ARCH-04-delivery-strategy` §5 (MUST).

`ADR-worktree-isolated-parallel-workers` retains its separate-worktree decision for independent adaptive writers, including nested adaptive writers. Independently scheduled SDD specs also retain separate worktrees. This decision applies only to supervised leaves within a single SDD activity.

## 5. Consequences

Claude Code, Codex and Antigravity can run disjoint leaf edits concurrently where invocation is available. Serialize overlapping tasks or narrow them before dispatch. Without nested invocation the Host can orchestrate in direct mode or the activity worker can execute serially. A sibling-file edit within the union cannot be attributed from aggregate evidence alone. The Host retains lifecycle and integration authority.

## 6. Confirmation

Pilot two independent consumers on existing S/M/L work. Exercise the wave check from a subdirectory with an explicit workspace root, using a sequential checklist, disjoint consumers, canonical overlap and a statically reserved path. Check the validator against an active checklist after the handoff heading and a fenced copy. At dispatch, exercise the orchestrator's checks with two disjoint task scopes whose tools write the same output. Verify `x-git-actions: [read]` in the source role contract. Compare each generated role with its host settings and inspect its prompt for the leaf's edit boundary, permitted checks and prohibitions on Git writes and delegation. Record which hosts support leaf invocation.

On an emulated host, verify admission of disjoint leaves, post-wave detection of an outside-union write and combined failure. For a low-effort run with concurrent leaf edits, verify independent whole-spec code review and the existing low-effort reconciliation procedure. Exercise attribution when available and record the limits of a union-only run. After waves 1 and 2 are green, hold and repair wave 1. Verify that wave 2 requires fresh checks and a new green entry. Locate each relied-on attempt through active Markdown entries in first-parent history, including a commit that only quotes a heading in a fence. Verify that an unexplained dirty path holds dependent dispatch and that the Host retains the worktree for recovery.
