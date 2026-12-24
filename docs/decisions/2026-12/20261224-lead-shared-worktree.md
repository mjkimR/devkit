---
id: ADR-lead-shared-worktree
title: A lead's writers share its worktree on disjoint paths
summary: "For an adaptive lead with several independent edits, we run its writing subagents together in one worktree on disjoint paths, to keep implementation parallel, accepting that path limits rest on briefs and a later comparison."
status: accepted
created_at: 2026-12-24
proposal: SPEC-lead-parallel-writers
supersedes: [ADR-worktree-isolated-parallel-workers, ADR-leads-on-request, ADR-spec-worktree-orchestrator]
---

# [ADR-lead-shared-worktree] A lead's writers share its worktree on disjoint paths

Superseded in part by `ADR-adaptive-shared-worktree`: the clause "Writers that the Host starts keep separate worktrees, because the boundary audit reads one worktree per task" only.

## 1. Context & Problem Statement

`ADR-worktree-isolated-parallel-workers` gives every concurrent writer its own worktree, because writers in one checkout
share the index and HEAD and can write outside their files. `ADR-leads-on-request` therefore serialized a lead's
writers. A user asks for leads to gain parallel work, and serial edits to unrelated files remove much of that gain.
`orchestrate` already runs writers together on disjoint paths in one worktree.

## 2. Decision Drivers

- Independent edits inside one task run in parallel.
- No writer disturbs the index, HEAD or files of another.
- One result and one boundary record per lead.
- No worktree setup or merge for each small part.

## 3. Considered Options

- **Shared worktree on disjoint paths** (selected): parallel and cheap to start, but the path limits are instructions
  that a comparison checks only afterwards.
- **One writer at a time**: safest, but it gives up parallel implementation.
- **A worktree per subagent**: strongest separation, but every part needs setup, a boundary record and a merge.

## 4. Decision Outcome

We share the lead's worktree, because a single committer protects the index and HEAD, and disjoint paths with a later
comparison limit cross-writes.

- A lead runs writing subagents together when their paths are disjoint, and in sequence when they share a file. →
  `CAP-DLV-adaptive-development#lead-writers` (SHOULD, MUST)
- Its subagents stage and commit nothing, and the lead writes nothing while they run. Once they stop, the lead checks
  HEAD and the index and compares actual with assigned paths before it commits. →
  `CAP-DLV-adaptive-development#lead-worktree-safety` (MUST)
- Writers that the Host starts keep separate worktrees, because the boundary audit reads one worktree per task. →
  `CAP-DLV-adaptive-development#writer-isolation` (MUST)

Supersedes in part `ADR-worktree-isolated-parallel-workers`: the clause "Each concurrent writing agent, including a second-level child, owns a separate worktree and an explicit write boundary" for the subagents of a lead only.

Supersedes in part `ADR-leads-on-request`: the clause "An adaptive lead runs its writers one at a time, because it owns one worktree" only.

Supersedes in part `ADR-spec-worktree-orchestrator`: the clause "`ADR-worktree-isolated-parallel-workers` retains its separate-worktree decision for independent adaptive writers, including nested adaptive writers" for the subagents of a lead only.

## 5. Consequences

- **Positive**: A task with several independent edits finishes in parallel under one lead.
- **Negative / Risks**: A subagent's own check can see another part half done, so the lead's combined checks after all
  writers stop decide. The comparison finds a write outside the combined assigned paths but does not prevent it.
  It cannot tell which subagent wrote a path, so an unreported write into a sibling's file passes.

## 6. Confirmation

`packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py` checks the lead's instructions.
Review only: whether an agent follows them.
