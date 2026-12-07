---
id: PLAN-spec-wave-execution
spec: SPEC-spec-wave-execution
---

# Technical plan for SPEC-spec-wave-execution

## 1. Constitution & Invariant Review

`ADR-spec-worktree-orchestrator` assigns one checkout and one orchestrator to each independently scheduled SDD activity. The activity worker owns the combined tree in local-orchestrated mode. The Host owns it in direct mode and retains lifecycle and integration decisions in both modes. This extends the delivery-role and review rules at the destinations in `PROP-spec-wave-execution-target`. The accepted ADR covers the change. Independent adaptive writers remain under `ADR-worktree-isolated-parallel-workers`.

The maximum chain is Host → activity worker → leaf. Planning may parallelize read-only scouts and then review the assembled design. Development may parallelize disjoint edits after the prerequisite interface or its boundary test passes. The ordinal in a retained scope-extension record remains the scanner ordinal. An inline task ID supplies a stable dependency target within one Unit.

## 2. Architecture Overview & Impact

Within `packages/devkit-spec/src/devkit_spec/`, use the following owners. The public entrypoints bundle reader already serves `features/worker/services/extensions.py` and `features/worker/usecases/inputs.py`. In `.devkit/architecture.toml`, `feature_dependencies.worker` includes `devkit_spec.features.entrypoints`, the spec package’s public module list exposes `devkit_spec.features.entrypoints.repositories.bundle`, and entrypoints already depends on `devkit_agt.features.rules`. These declarations cover the design with zero new architecture edges.

| Module or bundle source | Responsibility |
| --- | --- |
| `features/entrypoints/repositories/bundle.py` | Share active-line and handoff-section classification using the existing Markdown scanner. Keep the `parse_boundaries(text) -> list[TaskBoundary]` interface, including multiline paths, extension reasons and ACs. Read UTF-8 task input independently of `load_bundle`, which requires reconciliation targets. |
| `features/worker/services/wave_graph.py`, `features/worker/services/wave_paths.py` | Validate wave structure, dependencies and the handoff tail. Canonicalize literal paths through existing ancestors. Keep static admission independent of tool and host configuration. |
| `features/worker/usecases/check_wave.py`, `features/worker/cli/wave.py`, `cli.py`, `base/errors.py` | Make `CheckWaveUseCase(BaseUseCase)` return the disposition or raise a typed advisory. Mount `wave_group` alongside `worker_group`. Use the existing CLI boundary, shared workspace/format options and spec advisory classes. |
| `bundles/spec/bundle/{bundle.toml,subagents/implementer.md.jinja}` | Register the new subagent asset in `presets.core.assets`. Render through the existing distribution mechanism. Inherit model and effort. Source authority is `role: implementer`, `x-execution: isolated`, `x-invocation: optional`, `x-git-actions: [read]`. |
| Spec bundle skills `spec-tasks`, `spec-delegate`, `spec-orchestrate` and worker templates `planning-worker`, `development-worker` | Teach the grammar, read-only Planning delegation, Development brief, quiescence, output admission, combined verification and fallback. Workers have `[read, commit]` on their activity branch. Leaves edit assigned files, run brief-authorized read-only checks and report paths, results, deviations and blockers. |
| Skills `spec-review`, `spec/references/effort.md.jinja`, `spec/references/worker-records.md` and orchestrator recovery guidance | Commission independent whole-spec code review of the actual range after concurrent emulated-host edits even at low effort. Apply existing effort-based reconciliation. Retain the single worker envelope and the Host inspection contract in `features/worker/usecases/inspect.py`. |

The reader and graph services implement AC-01 through AC-03. The public command and path admission implement AC-04 through AC-06. Task authoring and worker scope inspection preserve AC-07. The activity procedures, projected role and leaf brief implement AC-08 through AC-10. Dispatch, quiescence and combined checks implement AC-11 through AC-13. The committed journal and recovery procedure implement AC-14 through AC-17. The effort policy and code-review procedure implement AC-18. The Living Spec owners below implement AC-19, and the matched pilot verifies AC-20.

Before editing bundle assets, load the authoring bundle and apply `agent-asset-writing`. The orchestrator owns shared formatting, sync and generated projections. Record any generated paths separately from the source assignments before dispatch.

### Living Spec and formal document responsibilities

Use `PROP-spec-wave-execution-target` for reconciliation. The following owners each receive the statements they maintain.

| Destination and maintenance action | Source and verification |
| --- | --- |
| Extend `CAP-DLV-spec-bundles` §4 with the grammar, sequential example, missing-edge example, CLI results and handoff fields. Register the mount and code exceptions in `CAP-HARN-command-mount` §§4.2, 4.3 and 4.7. Update the package README's command inventory. | Exercise the public mount from a subdirectory, with an explicit workspace, in text and JSON. |
| Update `CAP-DLV-delivery-roles` §4.1 and `CAP-DLV-delivery-workflows` with leaf authority, dispatch, combined checks, blocked returns, release and the rule 15 review exception. | Compare the rendered role settings to the spike matrix and the worker procedures to independent code review and effort-based reconcile evidence. |
| Update `UC-drive-development-to-integration`, `ARCH-04-delivery-strategy` §§2.3 and 5, `ARCH-04-1-ecosystem-boundaries` and `ARCH-04-2-delivery-policy` for the two actor modes, depth, review and activity-level worktree allocation. | Trace a verified interface through two consumers, combined failure, committed repair and recovery. Check Host authority at release and integration. |
| In `ARCH-05-2-components` §2, extend the spec module row. Number the existing isolated-execution section §3 and describe the wave check's worker/entrypoints ownership separately from the supervisor. | Compare the mount in `devkit_spec/cli.py` and the existing edge in `.devkit/architecture.toml`. |
| Create `docs/designs/delivery/DESIGN-spec-wave-execution/design.md` for the reader, canonical admission, combined exits and handoff datasheet. | Trace the entrypoints reader and `MAT-spec-wave-execution-spike` through two consumers, a retry and first-parent restart. |
| Extend the relationship table and worked example of `DOMAIN-delivery-relationships` with spec-local task identity and its earlier-wave prerequisite. | Give two Units their own T-01. Verify task edges resolve inside each Unit and Unit prerequisites retain their existing identities. |
| Create `docs/operations/OPS-spec-wave-recovery.md` to route interrupted leaves and changed prerequisites to the orchestrator, and unexplained dirt to the Host. | Compare the restart pilot against worker inspection codes and the existing worker-records procedure. Verify resolved holds, passing affected exits and a clean in-scope result. |

## 3. Component & Interface Design

```mermaid
flowchart LR
    CLI[spec wave check] --> UC[CheckWaveUseCase]
    UC --> Reader[Shared task reader]
    Reader --> Scanner[Markdown scanner]
    UC --> Admission[Graph and canonical path validation]
    Admission --> Dispatch[Orchestrator checks tool outputs]
    Dispatch --> Leaves[Disjoint leaves in one checkout]
    Leaves --> Combined[Quiesce and verify combined tree]
    Combined --> Handoff[Commit green handoff with source]
```

```text
devkit spec wave check --unit <dir> [-w/--workspace-root <dir>] [--format text|json]
```

Default to the project containing the working directory. Resolve the Unit and relative declarations from the selected workspace root and report paths relative to it. The first active column-zero `## Wave handoffs` ends task metadata in both readers. Validate the tail even for a sequential prefix. Ignore inactive examples using the scanner. Reject active checklist items, level-two wave headings, malformed attempts and repeated pairs. Otherwise a prefix with no wave heading, task ID or graph-only field retains sequential semantics.

For opt-in graphs validate consecutive waves starting at 1, unique task IDs, required child fields and distinct earlier-wave dependency targets before any path comparison. Resolve symlinks through existing ancestors of new paths, reject ambiguous or escaping paths, then check reservations and same-wave overlap in that order. Report the first defect in declaration order within each step. Use component equality and containment. Reserve the root itself by equality. Also reject ancestors, descendants and aliases of the Unit, `.devkit/`, `.claude/`, `.codex/`, `.agents/`, `AGENTS.md` and `CLAUDE.md`.

| Exit | Text stdout | Result or remedy |
| --- | --- | --- |
| 0 | `[WAVE_CHECK: valid]` or `[WAVE_CHECK: sequential]` | JSON is one object, `{"status":"valid"}` or `{"status":"sequential"}`. |
| 1 | Empty | `SPEC_WAVE_GRAPH_INVALID` identifies the checklist/edge/tail to correct. `SPEC_WAVE_PATH_ESCAPE` names the declaration to resolve inside the checkout. `SPEC_WAVE_RESERVED_OUTPUT` identifies the reserved path to remove. `SPEC_WAVE_OVERLAP` identifies both assignments to narrow or order. |
| 2 | Empty | `SPEC_WAVE_UNIT_UNREADABLE` identifies the missing/unreadable Unit or non-readable/non-UTF-8 task file to supply. |

Render the advisory to stderr in text mode and one `{"error": <AdvisoryError.to_dict()>}` object to stdout in JSON mode under `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`.

At dispatch record clean HEAD, index, literal scopes, task IDs, ACs, prior handoff, settled decisions and allowed checks. Compare each assignment's known tool outputs against reserved paths and sibling scopes/outputs. Narrow or serialize collisions and withhold tools with unbounded writes. The orchestrator may retain shared generation. With no nested invocation, use direct Host delegation or serial execution in the worker. After writers stop, compare HEAD, index, untracked paths, deletion and both rename endpoints against the admitted union. Apply independent attribution where available. Union evidence alone cannot attribute a sibling edit. Inspect shared-tool outputs and run the deduplicated exits in task order on the final combined tree.

## 4. Storage & State Management

Keep `tasks.md` as the only wave journal. Each append-only `### Wave N / attempt K — green|held` heading identifies a declared wave and a positive, increasing attempt number within it. Record start HEAD, observed base, task IDs and five items covering file/task changes, deviations/reasons, checks/results/omissions, remaining issues, and next inputs/disposition/questions. Fence quoted checklists. Only the orchestrator marks tasks complete and commits verified source with a green entry. Retain frozen scanner ordinals during repairs. If an earlier repair exceeds its existing boundary, hold for Host disposition.

Read the task file at HEAD. Replay active entries in append order per wave. A hold requires a subsequent green for that wave. A green repair invalidates earlier greens of all higher waves. Revalidate stale waves in order. For each relied-on green, enumerate first-parent commits changing the file, scan each committed file and parent using the same active-entry reader, and require the parent entries and contents as an unchanged prefix. An absent parent file on initial creation is empty. Find exactly one absent-to-active transition and confirm the entry stays intact through HEAD. Verify starting HEAD is an ancestor of the introducing commit and that commit is an ancestor of HEAD. Inspect each intervening commit and the net range with rename detection disabled, then inspect the index, working tree and all untracked files before release.

## 5. Error Handling & Edge Cases

A missing return, changed input, skipped/failed exit or missing/ambiguous history holds dependents until the corresponding wave passes again. Preserve outside-scope changes, stop writers and invalidate affected evidence. An authorized repair may restore a clean in-scope checkout. Otherwise report the last committed HEAD, dirty paths and status of the sole problem envelope. An emergency commit can contain only admitted paths and the problem envelope. Report an absent or uncommitted envelope if staging is unsafe. The Host retains the checkout on `SPEC_WORKER_WORKTREE_DIRTY` and blocks committed outside paths on `SPEC_WORKER_SCOPE_OUTSIDE`. Release requires resolved problems and clean in-scope evidence.

## 6. Verification & Test Plan

- In devkit-spec's existing entrypoints and worker test tiers, compare legacy ordinal/path/extension/AC data before and after the reader change. Exercise graph fields, order, invalid edges, active and fenced tails on both modes, component overlap, aliased and new paths, every reservation and unreadable input. Check the installed CLI's streams, exact JSON, codes and exit classes.
- In `tests/integration/bundles/spec/test_role_contracts.py`, project the registered asset into temporary host roots. Check Claude Code's six named tools without Agent, Codex workspace-write sandbox without a tools key, and Antigravity's four named tools, sandbox command policy, subagent and main-agent flags against `MAT-spec-wave-execution-spike`. Check prompt restrictions and source Git authority separately. Exercise the revised delegation, effort and recovery guidance.
- Use the reproducible fixture in `tests/integration/features/worker/test_wave_pilot.py` and the restart cases in `test_wave_recovery.py`. Pair each existing S/M/L fixture's serial and wave runs at the same baseline with the same consumers and exits. Record invocation, confinement and attribution actually available, elapsed time, prior diffs reloaded and defects first found during whole-spec review. Exercise two concurrent consumers, overlap/reservation/tail refusals, shared generated output, outside-union and sibling writes, combined failure, interruption, dirty recovery and restart with quoted headings, earlier repair and stale later greens. Capture independent whole-spec review at low effort for concurrent emulated-host writes and separate reconciliation evidence. Preserve measured results for the dependent proposal.
- On the final combined implementation run `just lint`, inspect its writes, then run `just check`, `just test-affected` including its full fallback, `.venv/bin/devkit sync --check` and `.venv/bin/devkit rules check`. Evidence may be reused for identical exits on the same verified state. Recheck after repairs or generated changes. During Phase A, verify the three authored files through rules and the Unit's workflow stage.
