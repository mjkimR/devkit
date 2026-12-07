---
id: PROP-spec-wave-execution
title: Intra-spec wave execution within one spec worktree
summary: "One orchestrator delegates disjoint tasks in a spec worktree, validates their combined changes and records each verified wave for recovery and whole-spec review."
status: reviewing
created_at: 2026-12-07
target_area: capabilities/delivery/
priority: high
size: L
planning_effort: medium
dev_effort: high
task_kind: feature
decomposed_from: PROP-intra-spec-wave-orchestration
workflow: sdd-proposal
boundaries:
  owns:
    - docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    - docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    - docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    - docs/usecases/delivery/UC-drive-development-to-integration.md
    - docs/architecture/ARCH-04-delivery-strategy.md
    - docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    - docs/architecture/ARCH-04-2-delivery-policy.md
    - docs/domain/delivery/DOMAIN-delivery-relationships.md
    - docs/designs/delivery/
    - docs/operations/
    - packages/devkit-spec/src/devkit_spec/features/entrypoints/
    - packages/devkit-spec/src/devkit_spec/features/worker/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/
    - packages/devkit-spec/tests/integration/features/entrypoints/
    - packages/devkit-spec/tests/integration/features/worker/
    - packages/devkit-spec/tests/integration/bundles/spec/
    - packages/devkit-dist/tests/integration/features/distribution/
  excludes:
    - packages/devkit-adaptive/
---

# [PROP-spec-wave-execution] Intra-spec wave execution within one spec worktree

## 1. Background & Hypothesis

A single Development worker implements independent tasks in sequence and carries their diffs through testing, review fixes and reconciliation. A seven-wave orchestration run suggested a smaller unit of delegation. Give each leaf a bounded edit, verify consumers together, and give the next wave only the inputs and decisions it needs. A matched S/M/L pilot will measure elapsed time, prior diffs reloaded and defects first found in whole-spec review.

## 2. Technical Spike Questions

`MAT-spec-wave-execution-spike` preserves the source observations and parser probes. Planning should confirm three cases before handoff.

1. Can the proposed `devkit spec wave check --unit <dir>` use the existing task and boundary readers for legacy lists and reject a malformed graph, canonical overlap or reserved output before any leaf starts?
2. On Claude Code, Codex and Antigravity, which read-only checks and writer-attribution signals does the effective projection provide? Verify admission of disjoint leaves on emulated hosts and the fallback when leaf invocation is unavailable.
3. Can a returning orchestrator identify the commit containing the last green handoff, detect changed prerequisites or unexplained dirt, and preserve a blocked worktree without committing foreign paths?

## 3. Proposed Design & Impact

### Assignments in one activity worktree

One slug uses one activity worktree and one Spec Orchestrator. In `local-orchestrated`, the `planning-worker` or `development-worker` orchestrates its turn. In `direct`, the Host orchestrates. Different specs keep separate worktrees. Planning can dispatch read-only scouts in parallel, then commission a challenger on the assembled design and a UX reviewer for applicable screens. Development dispatches leaf implementers, then independent review roles. The deepest chain is Host → worker → leaf. `PADR-spec-worktree-orchestrator` records the authority boundary.

Each implementer receives its worktree, baseline HEAD, wave and task IDs, ACs, literal paths, reserved outputs, permitted read-only checks, current interface and prior handoff. A **Do not re-ask** block carries settled proposal and PADR decisions. Leaves edit assigned files and return actual paths, checks, deviations and blockers. They never delegate, stage, commit, edit Unit records, format shared files, run `devkit sync`, or run a repository-wide build or generator. The orchestrator owns the index, checkboxes, envelopes, shared outputs and wave commits.

### Graph and deterministic admission

A column-zero `## Wave N`, a checklist task ID or a graph-only child field opts the list into graph validation. Ignore fenced examples, comments and frontmatter. Use consecutive waves beginning at 1. Every implementation checkbox has a unique stable `[T-NN]` tag (at least two decimal digits), literal `_Boundary:`, direct-child `_Requirements:`, exactly one `_Depends-On:` and one or more `_Exit-Check:` lines. Dependencies are distinct earlier-wave IDs or `none`. For example:

```markdown
## Wave 1
- [ ] [T-01] Publish the reader contract
  - **_Boundary**: `src/reader.py`, `tests/test_reader.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: python -m pytest tests/test_reader.py_
```

When consumers share an interface, put its skeleton or boundary test in the prerequisite wave. The read-only `devkit spec wave check --unit <dir>` validates the entire graph and same-wave canonical destinations before dispatch. It reports the offending task IDs and conflicting path or edge for duplicates, missing fields, dangling or cyclic edges, invalid ordering, overlaps, reserved outputs and ambiguous or escaping paths. Compare paths by component, resolving symlinks and existing ancestors of new destinations. Include known indirect outputs. Exact and ancestor/descendant intersections disallow co-dispatch. Narrow scopes, give shared generation to the orchestrator or serialize conflicting tasks in ordered waves with a dependency. Unmarked lists preserve sequential order and existing scope/AC behavior.

The graph reader and `parse_boundaries` both stop at the first active column-zero `## Wave handoffs`. Handoff metadata cannot extend the last task or create another one. Retain the integer task ordinal in `scope_extensions`. Forbid edits that shift an ordinal with retained evidence. Repair an earlier wave in its existing task's admitted boundary. If that cannot cover the repair, hold for Host disposition before editing. A later follow-up may be appended only where its edges preserve order and no frozen ordinal moves.

### Verification, handoff and recovery

At dispatch record the clean activity HEAD, index and literal assignments. Permit canonical disjoint leaves to run concurrently on emulated hosts. If nested invocation is unavailable, use direct Host delegation or sequential execution within the worker. At quiescence inspect both endpoints of renames, deletions and untracked creations, HEAD and index, and actual edits against the union of admitted paths before any shared tooling runs. Use independent writer attribution when the host provides it. Union checks cannot identify one leaf editing a sibling's admitted path. The combined exits and whole-spec independent code review cover the delivered result.

The orchestrator runs shared lint, formatting, sync, builds, checks and tests. Inspect their outputs, then run every required exit on the final combined state, deduplicating identical commands in task order. A green wave requires every leaf return reconciled, accepted scope and passing combined checks. Record each attempt as a non-checklist `### Wave N / attempt K — green|held` entry under `## Wave handoffs` in `tasks.md`. Record its starting HEAD, observed base and task IDs, followed by five items:

1. Changes by file and task.
2. Plan deviations and reasons.
3. Checks run, results and unrun checks with reasons.
4. Remaining issues.
5. Inputs for the next wave, disposition and any user question.

Only the orchestrator marks tasks complete and commits the green handoff with its verified source. On resume identify the activity commit introducing the latest applicable green entry, confirm ancestry and inspect `git diff <wave-commit>..HEAD` and `git status --porcelain --untracked-files=all`. Compare intervening changes and unresolved holds with the verified prerequisites. Recheck affected inputs before dependent dispatch. A held attempt stays closed to dependents. One worker envelope still describes the entire turn.

**Unexplained out-of-scope write.** Stop leaves, preserve actual files, name affected paths and invalidate the wave checks. Do not stage the foreign change, auto-revert it, widen scope retroactively or mark a green wave. If an authorized repair restores a clean, verified state, record the evidence and retry. If dirt remains at turn end, return a blocked/failed result to the Host with the last committed HEAD, dirty paths and status of the sole problem envelope. An emergency commit may contain only admitted paths and the problem envelope. If it cannot be made safely, report the absent/uncommitted record. The Host retains the worktree and holds acceptance on `SPEC_WORKER_WORKTREE_DIRTY`; an already committed outside path blocks range acceptance as `SPEC_WORKER_SCOPE_OUTSIDE`. Resume under existing recovery authority and require a clean, in-scope range and resolution of any recorded problem before acceptance.

### Pilot and boundaries

Run the same S/M/L fixture serially and with waves. Record actual host capabilities, elapsed time, prior diffs reloaded and whole-spec review defects. Exercise overlapping/aliased paths, an interrupted writer, a combined failure and a context reset. Require an independent whole-spec `code-reviewer` for concurrent writes on an emulated host. The orchestrator commissions the whole-spec `reconcile-reviewer` under the existing effort contract. The Host owns integration and approval.

**Non-goals.** `PROP-execution-size-xl-screening` owns execution-size classification, decomposition screening, acceptance and handoff eligibility, late-XL holds and the third-wave checkpoint. This pilot uses existing S/M/L eligibility. Per-leaf worktrees, adaptive writer changes, a new envelope kind and new human gates are outside scope.

## 4. Lifecycle & Retirement Criteria

Keep the proposal in Backlog until the graph, projection and recovery cases are ready for Planning review. On acceptance, hand off the PADR, blueprint, spike and pilot criteria under existing authority. Development must demonstrate legacy compatibility, disjoint concurrent implementation, recovery and whole-spec review before integration. Preserve the pilot results for the dependent proposal. If the direction is rejected, use ordinary proposal retirement and settle that dependency.
