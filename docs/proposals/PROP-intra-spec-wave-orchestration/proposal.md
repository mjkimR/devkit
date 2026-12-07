---
id: PROP-intra-spec-wave-orchestration
title: Wave orchestration within one spec worktree
summary: "Delegate independent implementation bundles in verified waves within one spec worktree. Estimate proposal size from those bundles and their dependencies, and decide whether to split XL work by its delivery boundaries."
status: draft
needs_decompose: true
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
    - docs/capabilities/harness/CAP-HARN-agent-guidance.md
    - docs/operations/
    - docs/architecture/ARCH-04-2-delivery-policy.md
    - packages/devkit/src/devkit_agt/features/workflow/
    - packages/devkit/tests/integration/features/workflow/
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

Evidence and worked cases for Q1–Q5 are in `MAT-wave-execution-spike`. Observations are pinned to `df6ff64fc6050edff7971bcdeec78f40d5a341bc`. The local and fetched branch inventory contained no `dev-*` branch.

1. **Task grammar.** Keep checklist ordinals for existing coverage and scope-extension consumers. Opt in to an explicit graph in the same file. Reject dangling dependencies, cycles and conflicting same-wave outputs before dispatch.
2. **Handoff.** Append the five-item handoff to the existing `tasks.md`. One worker turn can complete several waves. Its sole worker envelope still carries a question or blocking problem when the turn ends.
3. **Leaf authority.** A projected role name or workspace sandbox does not establish per-file confinement. Permit simultaneous writes only when confinement or independent writer-attributed evidence covers each assignment. Serialize emulated writers otherwise. See `PADR-spec-worktree-orchestrator`. Live host behavior remains a Development pilot check.
4. **Screening.** An explicit cohesive screen distinguishes an execution estimate from an old XL split signal. The direct shortcut cannot confirm a unified XL. Apply the same cases to workflow evaluation, attach, plain and composed lifecycle operations. See `PADR-execution-size-screening`.
5. **Wave exit.** The orchestrator verifies the combined source and records its disposition. After the third green wave it checks base drift and remaining review scope before releasing wave four. Recovery and whole-spec review have distinct evidence requirements.

## 3. Proposed Design & Impact

### Authority and dispatch

Use **1 worktree - 1 spec - 1 orchestrator** for wave execution. The Host schedules independent Units in separate worktrees. In `local-orchestrated`, the activity worker owns its turn. The `planning-worker` can commission independent read-only scouts and an independent challenger on the assembled design. In Development the `development-worker` can commission writing leaves and later the required independent reviewers. In `direct`, the Host holds the same orchestrator responsibility. A worker without nested spawning executes its assigned edits serially where required independent review remains available. Otherwise hand control to the Host at a turn boundary for direct execution. No chain exceeds Host → worker → leaf. Host lifecycle permissions and the existing effort-specific review contract govern both modes.

Each implementer receives the spec/worktree identity, starting HEAD, wave and task IDs, acceptance criteria, literal file or directory scopes, reserved paths, permitted read-only commands and a **Do not re-ask** block containing settled decisions, prior handoff and current interface. It returns actual paths, checks with results, deviations and blockers. It never delegates, writes Git, advances a checkbox, writes a Unit record, runs a mutating formatter, syncs or generates shared output. An unexpected need for scope returns to the orchestrator before the edit.

The orchestrator records the effective projection and worktree baseline. Only a per-writer path restriction or an independent event stream covering each writer and its subprocesses qualifies for parallel writing. Without either, admit one writer at a time and compare path/content snapshots after each return. Without trustworthy snapshots use one orchestrator writer. Count both rename endpoints, deletes and untracked creations. Confirm HEAD and index identity, editor/check side effects and reserved outputs before accepting returns. On an unexplained change, stop all leaves, preserve evidence and invalidate affected checks. A shared diff or a leaf's claimed paths cannot attribute a sibling-file write.

### Task graph and wave handoff

Use a column-zero `## Wave N` heading with contiguous positive decimal numbers beginning at 1. In graph mode every implementation checklist item starts with a stable unique `[T-NN]` (two or more decimal digits). Each has exactly one direct child `_Depends-On:` line listing earlier-wave IDs separated by commas, or `none`. One or more nonempty `_Exit-Check:` child lines per task give explicit commands for the orchestrator on the combined tree. Deduplicate identical exit commands within the wave in document order. Keep `_Boundary` and direct-child `_Requirements` syntax. For example:

```markdown
## Wave 1
- [ ] [T-01] Publish the reader interface
  - **_Boundary**: `src/reader.py`, `tests/test_reader.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: python -m pytest tests/test_reader.py_

## Wave 2
- [ ] [T-02] Adapt the CLI reader
  - **_Boundary**: `src/cli.py`, `tests/test_cli.py`
  - _Requirements: AC-02_
  - _Depends-On: T-01_
  - _Exit-Check: python -m pytest tests/test_cli.py_
```

A wave heading, task ID or graph-only child opts the list into graph validation. Malformed or partial graph input holds dispatch. Unmarked lists keep their checklist order and existing verification. Freeze the scanner ordinal of every task with retained scope-extension evidence. Replan around those positions or append follow-up tasks so worker inspection can replay the recorded ordinal. Compute baseline dependency depth from required edges, including verified serialization for overlapping ownership. Artificial headings, worker capacity and retries do not inflate size. A wave cannot dispatch until all prior waves are green. Compare canonical in-worktree destinations, including indirect outputs and reserved files. For a new path resolve its existing ancestors before comparing the remaining components. Refuse ambiguous or escaping destinations. Transfer shared generation to the orchestrator after leaves stop or place conflicting tasks in separately verified waves with an explicit edge.

Under `## Wave handoffs` in `tasks.md`, append a non-checklist `### Wave N / attempt K — green|held` entry. Identify starting branch HEAD, observed base ref/SHA, task IDs and checked content digest (ordered repository-relative paths, modes and byte hashes of the implementation inputs/outputs). Keep the checkpoint outside its own digest. The ordinary commit containing the entry binds it to source without a self-referential SHA. Each entry has five labeled items:

1. Changes by file and task, including orchestrator-owned outputs.
2. Plan deviations with reasons, or none.
3. Combined exit commands, results and unrun commands with reasons.
4. Remaining issues and any failed or interrupted assignment.
5. Next inputs and disposition (`continue`, `repair` or `hold`), including a real question only when needed.

Only the orchestrator writes this record, shared artifacts and wave commits under its assigned authority. Stop leaves before running shared formatters/generators. Verify their outputs and repeat affected checks on the final combined state. Green requires a reconciled return from every assignment, boundary verification and every required exit passing on that state. Mark completed tasks and persist the handoff before dispatching dependents. On interruption preserve the dirty tree, establish writer quiescence, compare against the last verified inputs and recheck a bounded repair. A held attempt never unlocks a successor. An unresolved problem goes into the run's existing worker envelope and requires its matching resolution.

Before wave four, compare the wave-one base SHA to the current observed integration base. Record both identities, affected contracts, remaining whole-spec code review and reconciliation, rollback feasibility and the decision in item 5 of wave three. If drift affects a prerequisite, hold wave four until the orchestrator revalidates it on a representative combined state under existing authority. If a required current base cannot be observed or the recovery exceeds scope, record a hold. The checkpoint grants no merge authority and opens no human gate. At restart use the committed handoff, accepted decisions, current task inputs and outstanding envelope holds. Inspect the underlying range on digest mismatch, unexplained change or a disputed boundary. Effort-required final code and reconcile reviews always inspect their whole-spec evidence.

### Proposal size and decomposition

Estimate independent implementation bundles and verified dependency depth at baseline concurrency. One bundle in one wave is S. Two or three independent bundles in one wave are M. Four or more in one wave, or two or three dependent waves, are L. Four or more dependent waves are XL, including a single migration with four required verified stages.

Backlog checks mixed task kinds and independently verifiable, shippable and reversible user goals. Record the result in `decomposition_screen: cohesive|split` after actually screening. Never seed `cohesive` by default. A split or `needs_decompose: true` at any size takes the existing decomposition route. Legacy absent/empty size and S/M/L without a screen keep their ordinary eligibility. An unscreened XL stays in Backlog until explicitly screened. Invalid size/screen values are input errors. Planning that discovers separate outcomes returns the draft with retained evidence through the existing Backlog procedure.

For a cohesive XL, document the shared invariant, unsafe intermediate state or duplicated ADR/docs/tests, one integration owner, combined verification, rollback unit and third-wave checkpoint in a **Unified XL** subsection of the proposal design. Review the packet on the exact source at ordinary Planning `plan-accept`. Check completeness in plain and composed acceptance and preserve the accepted packet in the spec body on handoff. Keep user/policy decision provenance and existing handoff/integration authority. Direct acceptance and repair cannot substitute for this review.

Finalize the graph at `spec-tasks` before production edits. If it first reaches XL, use an explicitly reviewed conditional Unified XL packet if the graph fits it. Otherwise hold implementation and report the graph, split cost and missing authority in the existing worker problem. The Host resolves the discrepancy through existing scope/exception authority. A changed goal or a new unified direction needs the user's disposition and, when required, a fresh proposal. Never reopen the completed proposal or manufacture a retrospective plan-accept. Repeat the checkpoint before the fourth wave in either case.

### Responsibility impact and verification

| Responsibility and sole owner | Changed statement and source | Maintenance and verification |
| --- | --- | --- |
| Design — prospective `docs/designs/delivery/DESIGN-spec-wave-execution/design.md` | Explain graph parsing, disjoint path comparison, handoff encoding, ordering and recovery, using the task scanner, boundary reader and worker-envelope model identified in the spike. | Update the datasheet when grammar, snapshot or handoff changes. Replay a two-wave restart from committed records, including a digest mismatch. |
| Design — `DESIGN-proposal-handoff` | Explain preflight order and carry of the accepted Unified XL packet from plain and composed handoff. | Update the handoff walkthrough with the same accepted fixture in both forms and check refusal before writes. |
| Domain — `DOMAIN-delivery-relationships` | A task ID is local to its spec. Task prerequisites order bundles inside that spec. Unit `depends_on` links separate anchors. | Maintain the relationship table when identity or edge interpretation changes. Trace one proposal-to-spec relocation and two intra-spec task IDs. |
| Operations — prospective `docs/operations/OPS-spec-wave-recovery.md` | Route missing returns, scope mismatches, check failure, stale base and ambiguous restart to the orchestrator using the recorded evidence. Existing worker-problem and resolution owners handle escalation. | Maintain the routing table when dispositions or records change. Exercise interrupted and failed waves, establish quiescence and verify the next dispatch observes a green record. |

Retain `dev_effort: high`. The change affects published tasks and role contracts, historical draft interpretation, lifecycle eligibility and three host projections. Roll out graph parsing and compatibility checks before concurrent writing, then exercise the screening matrix across lifecycle paths. Compare elapsed implementation time, prior diffs reloaded and whole-review defects on the same fixture and runtime with wave dispatch enabled and disabled. Record actual host capability and fallback in both runs. The comparison remains a Development deliverable.

**Non-goals.** Per-leaf branches/worktrees, deeper nesting, adaptive writer changes, a new wave gate or envelope kind, viewer changes and a separate ledger.

## 4. Lifecycle & Retirement Criteria

This proposal stays `reviewing` and size L under the current branch's policy. Turn 1 has no outstanding user design question. At plan-accept present the reviewed design and both PADRs under the existing acceptance authority. On authorized handoff promote the decisions, carry the blueprint and preserve the material. Development verifies graph compatibility, host fallback, screening parity, restart and whole-spec review before integration.
