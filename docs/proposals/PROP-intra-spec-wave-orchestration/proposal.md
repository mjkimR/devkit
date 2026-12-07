---
id: PROP-intra-spec-wave-orchestration
title: Wave orchestration within one spec worktree
summary: "Delegate independent implementation bundles in verified waves within one spec worktree. Estimate proposal size from those bundles and their dependencies, and decide whether to split XL work by its delivery boundaries."
status: reviewing
created_at: 2026-12-07
target_area: capabilities/delivery/
priority: high
size: L
planning_effort: high
dev_effort: high
task_kind: feature
workflow: sdd-proposal
boundaries:
  owns:
    - docs/capabilities/delivery/
    - docs/usecases/delivery/

    - docs/architecture/ARCH-04-delivery-strategy.md
    - docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    - docs/domain/delivery/DOMAIN-delivery-relationships.md
    - docs/designs/delivery/
    - docs/decisions/
    - packages/devkit-spec/src/devkit_spec/
    - packages/devkit-spec/tests/
    - packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py
    - packages/devkit-dist/tests/integration/features/distribution/
  excludes:
    - packages/devkit-adaptive/
---

# [PROP-intra-spec-wave-orchestration] Wave orchestration within one spec worktree

## 1. Background & Hypothesis

One `development-worker` currently carries implementation detail from the first edit through testing, review fixes and Living Spec reconciliation. Independent edits wait on the same worker. In `direct` mode the Host also retains those details alongside design decisions. Splitting the proposal can move the same problem upstream. In a six-child planning effort, children claimed overlapping design items and documents, leaving reviewers to reconcile competing decisions.

A seven-wave `orchestrate` run supplied a practical pattern: give each leaf a bounded assignment, verify each wave and pass forward the decisions the next wave needs. We expect this to reduce serial waiting and repeated reading while preserving one owner for the combined result. The pilot should compare elapsed implementation time, prior diffs reloaded and defects first found during whole-spec review against comparable single-worker work. The pilot will supply the first devkit-specific comparison.

## 2. Technical Spike Questions

1. How should `tasks.md` encode stable task IDs, prerequisite edges and wave exit checks alongside `_Boundary:` and `_Requirements:`? Exercise an old sequential task list, an unknown ID, a cycle, overlapping directories and two tasks that generate the same file.
2. Which existing Unit record should hold the five-item wave handoff? Demonstrate recovery after a context reset using that record, settled decisions and current task inputs. Identify when a reviewer needs the underlying diff.
3. Which host projections can restrict a leaf `implementer` to edits and read-only checks? Demonstrate parallel, top-level `direct` and sequential fallback cases. Test how the orchestrator detects out-of-scope changes when the host only emulates the role boundary and a shared diff cannot identify the writer.
4. How should Backlog distinguish an unscreened legacy `XL` from a newly estimated `XL`? Exercise workflow entry, attach, direct acceptance, `plan-accept` and handoff against legacy, mixed and cohesive drafts. Include an estimate that first reaches `XL` when `tasks.md` is written.
5. What evidence establishes a green wave and recovers from a failed check or interrupted leaf? Walk through the third-wave checkpoint on a moving base, including who pauses the next wave and which existing record carries the disposition.

## 3. Proposed Design & Impact

### One worktree and one orchestrator per spec activity

Keep one worktree per active slug on `plan-<slug>` or `dev-<slug>`. Different specs may run concurrently. Within one activity the Spec Orchestrator is the `planning-worker` or `development-worker` in `local-orchestrated` mode and the Host session in `direct` mode. It holds the plan, resolves decisions and delegates hands-on work. Planning can dispatch independent `scout` assignments concurrently, then use `challenger` for the assembled design and `ux-reviewer` when screens warrant review.

Delegation ends at the leaf. `Host → worker → leaf` is the maximum depth. An `implementer` cannot spawn a reviewer or another worker. If nested spawning is unavailable, the Host can orchestrate leaves directly or the activity worker can execute sequentially. Required independent reviews still follow their isolation and effort contracts. The Host retains user decisions, acceptance and integration authority.

Planning must record a PADR defining this SDD arrangement and its relationship to `ADR-worktree-isolated-parallel-workers`. Separate worktrees continue to isolate independent adaptive writers and concurrent specs. Only disjoint leaf assignments supervised by one orchestrator share a spec worktree. The PADR must state the supersession scope and preserve the depth limit in `ARCH-04-delivery-strategy`.

### Wave plan, execution and handoff

- The orchestrator groups tasks by verified prerequisites in `tasks.md`. Each parallel assignment names task IDs, dependency edges, acceptance criteria via `_Requirements:`, and literal write paths via `_Boundary:`. When downstream work needs an interface first, front-load its skeleton, contract or boundary tests. For example, verify a parser interface before dispatching its independent consumers.
- Before dispatch, compare file and directory ownership, including parent/child paths and shared outputs. Narrow conflicting scopes or serialize the tasks. Each brief carries the settled decisions from the proposal and PADRs in a **Do not re-ask** block. Send the relevant contract and prior handoff with each assignment.
- During a wave, implementers may edit only assigned files and run only assigned read-only scoped checks. Reserve `tasks.md`, `reconcile.md`, envelopes and generated artifacts such as viewer `static/` for the orchestrator. Leaves must perform no Git writes, `just lint`, `ruff check --fix`, `ruff format`, `devkit sync`, repository-wide build or generator.
- After all leaves stop, the orchestrator compares actual changes with the assigned boundaries before running any shared formatter or generator. It owns repository-wide lint, format, checks and tests, all shared records, and wave commits. A wave is green when its boundaries and declared exit checks pass on the combined state. A failed or missing required check holds dependent tasks. The orchestrator commissions the final independent `code-reviewer` and `reconcile-reviewer` on the whole spec and owns the fixes and final report.
- Record one compact handoff per wave in the existing document hierarchy. Its five items are (1) changes by file, (2) plan deviations and reasons, (3) checks run with results and checks unrun, (4) remaining issues, and (5) the next wave's inputs or questions for the user. A returning worker can start from that handoff without rereading all previous diffs.

### Proposal size and decomposition

Count independent implementation bundles that could be delegated at baseline concurrency. Each wave is a dependency stage whose prerequisites require verification before it starts. Agent availability, reviewer count, retries and review waits do not change the estimate. Estimate size in Backlog and finalize it from the actual task graph in `tasks.md`. `task-kind`, `planning-depth` and `activity-effort` keep their own meanings.

| Size | Execution shape |
| --- | --- |
| `S` | One bundle in one wave. Keep the lightweight direct or single-worker path. |
| `M` | Two or three independent bundles in one wave. This is the typical proposal default. |
| `L` | Two or three dependent waves, or at least four independent bundles in one wave. |
| `XL` | At least four dependent waves, including a serial migration with four verified stages. |

Backlog screens for mixed `task_kind` or independent user goals that can be verified, shipped and rolled back separately. Route obvious mixing and `needs_decompose: true` through `decomposer`. Execution size alone permits a cohesive `XL` to enter Planning. Legacy `XL` drafts require an explicit screening outcome before proceeding under the new semantics. Planning may return `needs_decompose: true` if a spike uncovers separate outcomes.

To retain one `XL`, `proposal.md` must identify the shared contract or invariant and show which intermediate state splitting would break or which ADR, documentation or tests it would duplicate. Name one integration owner, the whole-spec verification and rollback boundary, and the checkpoint after wave three. At that checkpoint the orchestrator assesses base drift and the remaining review and reconciliation scope before wave four. Present the unified rationale and safeguards for confirmation at `sdd-proposal`'s single human decision, `plan-accept`. A direct-accept shortcut must not bypass that confirmation. Keep the existing handoff and integration authorities.

### Impact and rollout

1. Establish Planning delegation and worker briefs in `spec`, `spec-plan`, `spec-delegate` and the existing role contracts. Confirm the PADR and host fallback before enabling concurrent writes.
2. Pilot `spec-orchestrate`, `spec-tasks` and the leaf role with disjoint edits and a deliberate conflict. Extend `devkit-spec` task parsing, scope verification and worker tests. Verify the `devkit-dist` host projections. Exercise whole-spec `spec-review` and `spec-sync`, an interrupted wave and recovery from its handoff.
3. Update the `devkit-spec` proposal schema, templates, Backlog guidance, `decomposer`, workflow checks, acceptance and handoff paths together. Enable the revised size policy when the legacy and cohesive `XL` cases pass across those paths. The `devkit-agt` worktree and guarded Git operations remain the Host's lifecycle mechanisms.

The accompanying blueprint identifies capability and architecture owners. **Design** covers task graph parsing, persisted handoffs and checkpoint recovery. **Domain** distinguishes task prerequisites inside a spec from prerequisites between Units. **Operations** routes a stopped wave to its orchestrator using its failed check, boundary evidence or missing leaf return. Planning will verify these assignments against the task parser, workflow checks and role projections.

**Non-Goals.** Per-leaf worktrees or branches, deeper agent nesting, adaptive assignment changes, new human wave gates, changes to the viewer, and a separate `.cache/` ledger or `wave-*.md` files are outside scope.

## 4. Lifecycle & Retirement Criteria

Keep this cohesive `feature` as a Backlog draft of size `L` under the current policy. Planning should resolve the five spikes, draft the PADR and capability rules, and present the rollout evidence and outstanding choices at `plan-accept`.

On acceptance and authorized handoff, transfer the blueprint to the spec, promote accepted decisions to ADRs and retire the proposal through the existing handoff. Development is complete when the pilot, fallback, legacy screening and whole-spec verification demonstrate the accepted contracts. If the user rejects the direction, retire the draft through the proposal rejection procedure and preserve any lasting decision, useful research and prerequisite disposition.
