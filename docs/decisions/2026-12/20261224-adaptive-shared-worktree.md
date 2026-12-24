---
id: ADR-adaptive-shared-worktree
title: Adaptive writers share a worktree unless the Host arranges otherwise
summary: "For concurrent adaptive writers, we share one worktree on disjoint scopes and leave separate worktrees to the Host's judgment, to make parallel work cheap, accepting that no check names the writer of a path."
status: accepted
created_at: 2026-12-24
proposal: SPEC-adaptive-shared-worktree
supersedes: [ADR-worktree-isolated-parallel-workers, ADR-lead-shared-worktree, ADR-spec-worktree-orchestrator]
---

# [ADR-adaptive-shared-worktree] Adaptive writers share a worktree unless the Host arranges otherwise

## 1. Context & Problem Statement

`ADR-worktree-isolated-parallel-workers` gives every concurrent adaptive writer a separate worktree, and
`ADR-lead-shared-worktree` lifted that only inside a lead. An SDD activity runs its wave leaves in one worktree
(`ADR-spec-worktree-orchestrator`), and `orchestrate` does the same. Adaptive development, which carries less process
than SDD, was therefore the strictest. Two small edits to unrelated directories needed two worktrees, two setups and
two merges, or ran one after the other. The boundary audit also reported a neighbour's edits in the same worktree as
violations.

## 2. Decision Drivers

- Parallel edits to unrelated paths cost no worktree setup or merge.
- Adaptive development carries no stricter rule than SDD or `orchestrate`.
- No writer disturbs the index, HEAD or files of another.
- A write outside every assigned scope is still found.

## 3. Considered Options

- **Shared worktree by default, separate ones by judgment** (selected): cheap to start and audited per task, but a write
  into a neighbour's scope is not detected.
- **Shared by default, separate ones required for leads and trials**: predictable, but it fixes an arrangement that
  depends on the work.
- **A worktree per writer**: strongest separation, but every small edit pays for setup and a merge.
- **One boundary record for the whole group**: needs no command change, but loses the owner, checks and repair of each task.

## 4. Decision Outcome

We share one worktree by default, because the SDD waves already work this way and a single committer protects the index
and HEAD. When a separate worktree helps depends on the work, so the Host decides it.

- The Host runs writers with disjoint scopes together, by default in one worktree, and runs tasks that share a file in
  sequence. → `CAP-DLV-adaptive-development#shared-worktree` (SHOULD, MUST)
- Writers that share a worktree stage and commit nothing. Once all have stopped, the Host audits every task before it
  commits or clears a record. → `CAP-DLV-adaptive-development#shared-worktree-safety` (MUST)
- A path that only another recorded task's scope covers, and that changed since that task's snapshot, belongs to that
  task. → `CAP-DLV-adaptive-kernel#shared-worktree-attribution` (MUST)
- The Host arranges a separate worktree where sharing would disturb the work, such as for a lead that commits its own
  steps or trials whose edits would change each other's results. → `CAP-DLV-adaptive-development#writer-isolation`
  (SHOULD)

Supersedes in part `ADR-worktree-isolated-parallel-workers`: the clauses "Each concurrent writing agent, including a second-level child, owns a separate worktree and an explicit write boundary" and "Missing permission or tooling causes serialized work rather than automatic installation or host-setting changes" as requirements on worktrees; explicit write boundaries stay.

Supersedes in part `ADR-lead-shared-worktree`: the clause "Writers that the Host starts keep separate worktrees, because the boundary audit reads one worktree per task" only.

Supersedes in part `ADR-spec-worktree-orchestrator`: the clause "`ADR-worktree-isolated-parallel-workers` retains its separate-worktree decision for independent adaptive writers, including nested adaptive writers" only.

## 5. Consequences

- **Positive**: Several implementers work at once without worktree setup, also where no worktree can be created.
- **Negative / Risks**: A writer's own check can see another edit half done, so the checks after all writers stop
  decide. An unreported write into a neighbour's scope passes the audit.
- **Negative / Risks**: A record cleared before the group is audited turns its paths into findings of the others.

## 6. Confirmation

`packages/devkit-development/tests/integration/features/boundary/test_audit.py` checks the attribution, and
`packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py` the guidance.
Review only: whether an agent follows the guidance.
