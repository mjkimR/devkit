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
    - packages/devkit-spec/README.md
    - packages/devkit-spec/src/devkit_spec/cli.py
    - packages/devkit-spec/src/devkit_spec/base/errors.py
    - packages/devkit-spec/src/devkit_spec/features/entrypoints/
    - packages/devkit-spec/src/devkit_spec/features/worker/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/effort.md.jinja
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/
    - packages/devkit-spec/tests/unit/features/entrypoints/
    - packages/devkit-spec/tests/unit/features/worker/
    - packages/devkit-spec/tests/integration/features/entrypoints/
    - packages/devkit-spec/tests/integration/features/worker/
    - packages/devkit-spec/tests/integration/bundles/spec/
  excludes:
    - packages/devkit-adaptive/
---

# [PROP-spec-wave-execution] Intra-spec wave execution within one spec worktree

## 1. Background & Hypothesis

A single Development worker implements independent tasks in sequence and carries their diffs through testing, review fixes and reconciliation. A seven-wave orchestration run suggested a smaller unit of delegation. Give each leaf a bounded edit, verify consumers together, and give the next wave only the inputs and decisions it needs. A matched S/M/L pilot will measure elapsed time, prior diffs reloaded and defects first found in whole-spec review.

## 2. Technical Spike Questions

`MAT-spec-wave-execution-spike` records the code and Git evidence for these Planning decisions.

1. **Wave validation.** `devkit_spec.cli` mounts the proposed `wave` group. The worker feature owns its CLI, `CheckWaveUseCase` (a `BaseUseCase`) and validation services. The entrypoints feature shares the task reader in `repositories/bundle.py`. The existing worker → entrypoints dependency and public bundle module in `.devkit/architecture.toml` cover this use. The check reads the Unit’s `tasks.md` before reconciliation.
2. **Leaf projection.** The existing distribution renderer accepts all three host contracts below. Register `implementer` as a `subagent` asset sourced from `subagents/implementer.md.jinja` and include it in `presets.core.assets` in the spec bundle manifest. The spec bundle owns the template, caller guidance and projection tests. File confinement and writer attribution require separate evidence from the running host.
3. **Recovery.** The committed Unit task log identifies one green attempt by wave and attempt number. A first-parent Git history search for its exact heading identifies the commit containing its handoff and its verified source. Later handoffs, pending holds, and staged, unstaged or untracked files are inspected before release.

## 3. Proposed Design & Impact

### Assignments in one activity worktree

One slug uses one activity worktree and one Spec Orchestrator. In `local-orchestrated`, the `planning-worker` or `development-worker` orchestrates its turn. In `direct`, the Host orchestrates. Different specs keep separate worktrees. Planning can dispatch read-only scouts in parallel, then commission a challenger on the assembled design and a UX reviewer for applicable screens. Development dispatches leaf implementers, then independent review roles. The deepest chain is Host → worker → leaf. `PADR-spec-worktree-orchestrator` records the authority boundary.

Each implementer receives its worktree, baseline HEAD, wave and task IDs, ACs, literal paths, reserved outputs, permitted read-only checks, current interface and prior handoff. A **Do not re-ask** block carries settled proposal and PADR decisions. Leaves edit assigned files and return actual paths, checks, deviations and blockers. They never delegate, stage, commit, edit Unit records, format shared files, run `devkit sync`, or run a repository-wide build or generator. The orchestrator owns the index, checkboxes, envelopes, shared outputs and wave commits.

The leaf contract declares `role: implementer`, `x-execution: isolated`, `x-invocation: optional` and `x-git-actions: [read]`. It inherits the session model and effort. Checks that use a shell are limited by the brief on each host.

| Host | Effective projection | Leaf settings |
| --- | --- | --- |
| Claude Code | Emulated, `.claude/agents/implementer.md` | `tools: [Read, Grep, Glob, Write, Edit, Bash]`. No `Agent` tool. |
| Codex | Emulated, `.codex/agents/implementer.toml` | `sandbox_mode = "workspace-write"`. The renderer emits no tool list. |
| Antigravity | Unverified, `.agents/agents/implementer.md` | `tools: [view_file, grep_search, replace_file_content, run_command]`, `commandExecutionPolicy: sandbox`, `subagent: true`, `mainAgent: false`. |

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

When consumers share an interface, put its skeleton or boundary test in the prerequisite wave. The read-only command is `devkit spec wave check --unit <dir> [--format text|json]`. Validate the full graph first, then check canonical paths and known indirect outputs. Resolve symlinks through the existing ancestor of each new destination. Compare path components for equality and containment within each wave. Report the first failure in declaration order within each validation step.

| Exit | Text (default) | JSON or recovery |
| --- | --- | --- |
| 0 | One stdout line, `[WAVE_CHECK: valid]` or `[WAVE_CHECK: sequential]` | One stdout object, `{"status":"valid"}` or `{"status":"sequential"}`. An unmarked checklist retains its order, ordinal, scope and AC interpretation. |
| 1 | Empty stdout. The stderr advisory names the failure, implicated task IDs and offending edge or paths when available. | `SPEC_WAVE_GRAPH_INVALID` requires repairing the named graph defect. For `SPEC_WAVE_PATH_ESCAPE`, supply an unambiguous path inside the checkout. For `SPEC_WAVE_RESERVED_OUTPUT`, give the output to the orchestrator. For `SPEC_WAVE_OVERLAP`, narrow the scopes or move conflicting tasks into ordered waves with a dependency. |
| 2 | Empty stdout. The stderr advisory names the input and action. | `SPEC_WAVE_UNIT_UNREADABLE` requires a readable Unit directory and UTF-8 `tasks.md`. |

For both failure exits, JSON mode emits one stdout object with the sole key `error` containing `AdvisoryError.to_dict()`. The CLI uses the standard command boundary and advisory rendering in `ARCH-08-1-agent-output` and `CAP-CLI-agent-cli-toolkit`.

The graph reader and `parse_boundaries` both stop at the first active column-zero `## Wave handoffs`. Handoff metadata cannot extend the last task or create another one. Retain the integer task ordinal in `scope_extensions`. Forbid edits that shift an ordinal with retained evidence. Repair an earlier wave in its existing task's admitted boundary. If that cannot cover the repair, hold for Host disposition before editing. A later follow-up may be appended only where its edges preserve order and no frozen ordinal moves.

### Verification, handoff and recovery

At dispatch record the clean activity HEAD, index and literal assignments. Permit canonical disjoint leaves to run concurrently on emulated hosts. If nested invocation is unavailable, use direct Host delegation or sequential execution within the worker. At quiescence inspect both endpoints of renames, deletions and untracked creations, HEAD and index, and actual edits against the union of admitted paths before any shared tooling runs. Use independent writer attribution when the host provides it. Union checks cannot identify one leaf editing a sibling's admitted path. The combined exits and whole-spec independent code review cover the delivered result.

The orchestrator runs shared lint, formatting, sync, builds, checks and tests. Inspect their outputs, then run every required exit on the final combined state, deduplicating identical commands in task order. A green wave requires every leaf return reconciled, accepted scope and passing combined checks. Record each attempt as a non-checklist `### Wave N / attempt K — green|held` entry under `## Wave handoffs` in `tasks.md`. Record its starting HEAD, observed base and task IDs, followed by five items:

1. Changes by file and task.
2. Plan deviations and reasons.
3. Checks run, results and unrun checks with reasons.
4. Remaining issues.
5. Inputs for the next wave, disposition and any user question.

Only the orchestrator marks tasks complete and commits the green handoff with its verified source. Handoffs are append-only with unique wave/attempt pairs. Fence any quoted checklist so existing whole-file task counters ignore it.

On resume, read `git show "HEAD:$tasks"`, where `tasks` is the repository-relative Unit task path. Select the last active green heading in append order and retain every applicable hold. For its decimal wave `N` and attempt `K`, run `git log --first-parent --format=%H --pickaxe-regex -S "^### Wave ${N} / attempt ${K} — green$" HEAD -- "$tasks"`. Require exactly one commit `G`. Verify that `G` adds the active entry relative to its first parent, its entry matches the committed entry at HEAD, and the recorded start is an ancestor of `G`, itself an ancestor of HEAD. Hold on missing or ambiguous evidence.

Inspect every intervening first-parent change, the net committed diff, index, unstaged changes and untracked paths using the commands in `MAT-spec-wave-execution-spike`. Recheck changed prerequisites on the combined tree. Release dependents only after all applicable holds are resolved. One worker envelope still describes the entire turn.

**Unexplained out-of-scope write.** Stop leaves, preserve actual files, name affected paths and invalidate the wave checks. Do not stage the foreign change, auto-revert it, widen scope retroactively or mark a green wave. If an authorized repair restores a clean, verified state, record the evidence and retry. If dirt remains at turn end, return a blocked/failed result to the Host with the last committed HEAD, dirty paths and status of the sole problem envelope. An emergency commit may contain only admitted paths and the problem envelope. If it cannot be made safely, report the absent/uncommitted record. The Host retains the worktree and holds acceptance on `SPEC_WORKER_WORKTREE_DIRTY`; an already committed outside path blocks range acceptance as `SPEC_WORKER_SCOPE_OUTSIDE`. Resume under existing recovery authority and require a clean, in-scope range and resolution of any recorded problem before acceptance.

### Pilot and boundaries

**Living Spec ownership.** During Development, create `docs/designs/delivery/DESIGN-spec-wave-execution/design.md` for the wave reader, path checks and handoff identity, verified by the CLI cases and a worked restart. Extend `DOMAIN-delivery-relationships` with spec-local task identity and earlier-wave dependencies, verified using the same task ID in two Units. Create `docs/operations/OPS-spec-wave-recovery.md` for interrupted writers, changed prerequisites and unexplained dirt, verified by the corresponding recovery drills. The blueprint ties each change to its source and sole owner.

Run the same S/M/L fixture serially and with waves. Record actual host capabilities, elapsed time, prior diffs reloaded and whole-spec review defects. Exercise overlapping/aliased paths, an interrupted writer, a combined failure and a context reset. Require an independent whole-spec `code-reviewer` for concurrent writes on an emulated host. The orchestrator commissions the whole-spec `reconcile-reviewer` under the existing effort contract. The Host owns integration and approval.

**Non-goals.** `PROP-execution-size-xl-screening` owns execution-size classification, decomposition screening, acceptance and handoff eligibility, late-XL holds and the third-wave checkpoint. This pilot uses existing S/M/L eligibility. Per-leaf worktrees, adaptive writer changes, a new envelope kind and new human gates are outside scope.

## 4. Lifecycle & Retirement Criteria

The proposal is in Planning review. At `planning_effort: medium`, the Host commissions one independent challenger pass on the committed refinement and resolves its findings before requesting `plan-accept`. Acceptance and handoff follow their existing authority. Handoff promotes the PADR and carries the blueprint, spike and pilot criteria into Development.

Planning confirms `dev_effort: high` because external consumers rely on the published task grammar, CLI results and host role contracts. Before integration, demonstrate legacy compatibility, disjoint concurrent edits, deterministic recovery and independent whole-spec review on the matched pilot. Preserve the results for the dependent proposal. If the direction is rejected, retire the proposal under the existing procedure and settle that dependency.
