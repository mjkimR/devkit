---
id: MAT-spec-wave-execution-spike
created_at: 2026-12-07
---

# [MAT-spec-wave-execution-spike] Executing and recovering a verified wave

The original parser probes came from Planning at `df6ff64fc6050edff7971bcdeec78f40d5a341bc`. The source probe found no local or fetched `dev-*` branch. The confirmed decisions and first challenger review are retained in Git at `2c406ca639899f045c6610b6c37cd7c4bbe75456`. The following source checks use Planning HEAD `1814fba80fd6ceacc9248653f44b7c104415b642`. The pilot tables describe expected results. Live host behavior and elapsed time remain unmeasured.

## Q1. Task identity, dependency order and literal paths

The checklist scanner returns a checkbox and title (`packages/devkit/src/devkit_agt/features/rules/models/markdown.py:30`). Coverage collects title AC tags and direct-child requirements (`packages/devkit-spec/src/devkit_spec/features/governance/usecases/task_coverage.py:92`). Scope inspection keeps a separate ordinal and parses multiline boundaries and extension annotations (`packages/devkit-spec/src/devkit_spec/features/entrypoints/repositories/bundle.py:74`). The scope-extension envelope names a positive task ordinal (`packages/devkit/src/devkit_agt/features/workflow/models/envelope.py:130`). The published task authoring example puts scope, ACs and verification on the checklist item (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md:13`).

The in-memory two-task probe produced `(0, 2)` from `count_tasks` and two correct ordinal/path/AC triples from `parse_boundaries`, even with an unknown T-99 edge. The unmarked list retained ordinals 1 and 2. The reference graph check detected the unknown edge and a two-node cycle. Path-component comparison detected directory/child overlap and a shared generator destination in the orchestrator probe while admitting sibling prefixes. These observations establish why the current readers need a separate graph validation step.

| Input to the proposed `devkit spec wave check --unit <dir>` | Expected result |
| --- | --- |
| Legacy checklist without graph syntax | Keep existing order, AC and scope evidence. |
| Partial graph, duplicate ID, missing target, self-edge, cycle, same-wave or forward dependency | Reject before dispatch with the affected task IDs. |
| One task owns `src/api/`; another owns `src/api/reader.py` or a symlink resolving there | Refuse overlap. Accept distinct `src/api2/` if its canonical destination is disjoint. |
| New file under a symlink, or destination outside the checkout | Resolve the existing ancestor. Reject an escaping or ambiguous destination. |
| A prerequisite needs repair before a task with retained ordinal-based `scope_extensions` | Repair under the prerequisite's existing task and boundary. Forbid any insertion, deletion or reordering that shifts retained ordinals. Hold for replanning if the repair cannot fit. |
| A handoff quotes a checklist or a boundary | Fence the example. After the active column-zero `## Wave handoffs`, the boundary reader stops and the wave checker validates the tail. |

Inline IDs keep dependency edges stable and the established checklist retains ordinal-based scope evidence. A separate YAML graph keyed by ordinal would redirect an edge when a task is inserted. The CLI compares literal declared boundaries against one another and its static reserved set. On canonical workspace-relative components, reserve the current `<unit>/` tree (including `tasks.md`, `reconcile.md` and `envelopes/`), `.devkit/`, `.claude/`, `.codex/`, `.agents/`, `AGENTS.md` and `CLAUDE.md`. Reject equality, containment and ancestor declarations covering those entries with `SPEC_WAVE_RESERVED_OUTPUT`. Reserve the repository root `.` itself by equality only, so ordinary descendants remain eligible. A declaration resolving to a reserved path through a symlink has the same result. For example, both `<unit>/tasks.md` and the Unit's parent directory are reserved, while `src/consumer.py` is eligible when disjoint from other assignments.

The orchestrator determines project-specific indirect outputs from the proposed tools, generators and build configurations before dispatch. It includes those paths in the co-dispatch intersection check and retains shared generation itself. If it cannot determine a tool's write set, it withholds concurrent execution of that tool. For example, two leaves with disjoint source files can both trigger a viewer build that writes to the same static directory, or bundle sync that writes the same agent projections. Their declared paths can pass the static CLI while the orchestrator reserves the shared output and runs the build or sync after both leaves stop. The checker needs no dependency on generated-asset or distribution services.

Use the shared Markdown `scan` classifier for the complete file. Only the prefix supplies tasks, ACs and boundaries. In the tail, report `SPEC_WAVE_GRAPH_INVALID` for any active checklist, a second handoff section, an active column-zero wave heading or a malformed or repeated attempt heading. An attempt heading is active column-zero text of the form `### Wave N / attempt K — green` or `### Wave N / attempt K — held`, with positive decimal numbers, a declared wave and a unique `(N,K)` pair. Attempts increase per wave in append order. Check the tail even when the prefix would otherwise yield sequential mode. Fenced examples, comments and frontmatter do not contribute active lines. The shared scanner exposes `ScannedLine.task`, which the whole-file task counter and coverage rule already consume (`markdown.py:30` and `task_coverage.py:92`).

### CLI ownership and result contract

Register `wave_group` alongside the other spec commands in `packages/devkit-spec/src/devkit_spec/cli.py:16–38`. The worker feature owns the CLI adapter, `CheckWaveUseCase(BaseUseCase)` and graph admission services. The shared task reader belongs in `features/entrypoints/repositories/bundle.py`. Read the Unit's `tasks.md` directly because `load_bundle` also requires `reconcile.md`, which can be absent before dispatch. Update tests in the existing worker and entrypoints integration directories.

`.devkit/architecture.toml:129–130,141` already declares the worker-to-entrypoints dependency, access to the bundle reader and the entrypoints dependency on the checklist scanner. Existing callers include `features/worker/services/extensions.py:12` and `features/worker/usecases/inputs.py:26` in `devkit_spec`. This direction requires no architecture change.

The proposed signature is `devkit spec wave check --unit <dir> [-w/--workspace-root <dir>] [--format text|json]`. Resolve a relative `--unit` against the selected workspace root. The default root is the devkit project containing the current directory (`CAP-HARN-command-mount` §4.3). During Development, add the wave mount and exit classes to `CAP-HARN-command-mount` §§4.2 and 4.7, identify the feature owner in the third section of `ARCH-05-2-components`, and publish the command interface and codes in `CAP-DLV-spec-bundles` §4. The table specifies the complete success output and the first failure reported. Validate graph structure before canonical paths. Within each phase, report the first conflict in declaration order.

| Exit | Condition | Result and corrective action |
| --- | --- | --- |
| 0 | Valid graph | Default text stdout is `[WAVE_CHECK: valid]`. JSON stdout is `{"status":"valid"}`. |
| 0 | Legacy sequential checklist | Default text stdout is `[WAVE_CHECK: sequential]`. JSON stdout is `{"status":"sequential"}`. |
| 1 | Invalid task identity, graph field or dependency | `SPEC_WAVE_GRAPH_INVALID`. Identify the affected task IDs or checklist locations and the invalid field or edge. Correct the graph and repeat the check. |
| 1 | Escaping, ambiguous or unresolvable destination | `SPEC_WAVE_PATH_ESCAPE`. Identify the task and declared path. Replace it with an unambiguous repository-relative destination inside the worktree. |
| 1 | Leaf declaration intersects a static reserved path | `SPEC_WAVE_RESERVED_OUTPUT`. Identify the task, declaration and reserved path. Remove the output from the assignment and give its production to the orchestrator. |
| 1 | Same-wave assignments intersect | `SPEC_WAVE_OVERLAP`. Identify both tasks and the conflicting destinations. Narrow the declarations or move one task to a later wave with a dependency. |
| 2 | Missing or unreadable Unit or `tasks.md`, including invalid UTF-8 | `SPEC_WAVE_UNIT_UNREADABLE`. Identify the input path. Supply a readable Unit containing UTF-8 `tasks.md` and retry. |

Use the CLI `@boundary` and `AdvisoryError` per `ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`. On failure, text mode leaves stdout empty and writes the advisory with its code and action to stderr. JSON mode writes one `{"error": <AdvisoryError.to_dict()>}` object to stdout.

## Q2. Leaf implementer projections

`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:30` enumerates host-specific projection keys. Its renderer at line 160 omits unsupported roles and annotates emulated/unverified ones. `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py:211` tests the worker's commit authority, and line 419 checks serialized Codex settings and the confinement caveat. `packages/devkit-dist/tests/integration/features/distribution/test_subagent_contracts.py:106` checks generated projections. The Planning and Development worker sources both give the worker commit authority and expose host-specific tool sets at `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/{planning-worker,development-worker}.md.jinja:7`.

Register `[[assets]]` with `id = "implementer"`, `kind = "subagent"` and `source = "subagents/implementer.md.jinja"` in the spec bundle's `bundle.toml`. Add `implementer` to `[presets.core].assets`. The template declares role `implementer`, `x-execution: isolated`, `x-invocation: optional` and `x-git-actions: [read]`. Inherit model and effort. Use the existing spec bundle integration tests in `test_role_contracts.py` for this role.

| Host and contract level | Generated file | Effective host settings |
| --- | --- | --- |
| Claude Code · emulated | `.claude/agents/implementer.md` | `tools: [Read, Grep, Glob, Write, Edit, Bash]`. Omit `Agent`. |
| Codex · emulated | `.codex/agents/implementer.toml` | `sandbox_mode = "workspace-write"`. Codex has no projected `tools` key. |
| Antigravity · unverified | `.agents/agents/implementer.md` | `tools: [view_file, grep_search, replace_file_content, run_command]`, `commandExecutionPolicy: sandbox`, `subagent: true`, `mainAgent: false`. |

An in-memory `read_contract`/`render_projection` probe confirmed the generated filenames and host fields. The host key lists, role parser and serializers at `subagents.py:28–49,86–96,153–219` accept the proposed template unchanged. The `x-git-actions` field records role authority in the source contract. The leaf brief restricts shell use to permitted read-only checks and forbids delegation and Git writes. None of the rendered fields establish per-file confinement or writer attribution. In the two-file probe, A edited both its own file and B's assigned file. The union comparison passed, while a comparison of A's writes alone identified B's path.

The proposed design permits concurrent disjoint leaves on these hosts. The orchestrator first checks canonical scopes, known outputs and reserved records, then verifies actual changes against their union after all leaves stop. For concurrent leaf writes on an emulated host, the orchestrator runs every combined exit and commissions an independent whole-spec `code-reviewer`, including at `activity-effort: low`. This takes precedence over the low-effort author self-review in `CAP-DLV-delivery-workflows` rule 15 and `skills/spec/references/effort.md.jinja:23`. Other code-review effort procedures and all reconciliation procedures retain their existing effort rules. Use independent writer attribution when available. Otherwise record union verification and its limit. An unexplained path outside the union holds the wave. A sibling write entirely inside the union may be visible only to attribution or semantic review. Overlapping assignments are narrowed or serialized. When nested invocation is unavailable, use top-level leaves in direct mode or execute sequentially.

## Q3. Resume at the commit introducing a green handoff

The Unit already has implementation tasks. By contrast, `packages/devkit/src/devkit_agt/features/workflow/models/envelope.py:204` models envelope status, summary, checks, questions and problems. The worker CLI takes run-level evidence (`packages/devkit/src/devkit_agt/features/workflow/cli/envelope.py:191`). The spec procedure requires exactly one worker envelope per run, even on pause (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md:5`).

One orchestrator records each attempt under `## Wave handoffs` in `tasks.md`. A green attempt commits the verified source and handoff together. The commit introducing that entry identifies the checked tree. A separate envelope per wave would change run counts and the meaning of an unresolved worker problem.

Set `tasks` to this Unit's repository-relative `tasks.md` path. Use the shared Markdown scanner above on the committed file at `git show "HEAD:$tasks"`. Replay valid, immutable attempt entries in append order, maintaining each wave's latest attempt, green source commit and eligibility. A held attempt blocks that wave and consumers that depend on it. Only a later green attempt for the same wave clears its hold. A green repair of an earlier wave invalidates every later wave whose green predates the repair. A stale wave must run its checks and commit a fresh green attempt before it can release dependents. Require every prerequisite to have a current green entry with a verified introducing commit.

List committed snapshots in first-parent order using `git log --first-parent --reverse --format=%H HEAD -- "$tasks"`. For each returned commit `C`, scan `git show "$C:$tasks"` and its first-parent snapshot `git show "$C^1:$tasks"` with the same active-line and section rules. Treat an absent parent file as empty only on first creation. Hold if history or a required snapshot cannot be read. Require the parent's sequence of handoff entries and their contents to remain an unchanged prefix of the child's sequence. For every active green heading in the committed file at HEAD, exactly one commit `G` must introduce its `(N,K)` entry, and its entry must match the one at HEAD. A line in a fenced quotation contributes no entry. A rewritten, removed, repeated or ambiguous active entry blocks dispatch. Require `git merge-base --is-ancestor "$start" "$G"` and `git merge-base --is-ancestor "$G" HEAD` to exit 0. The entry supplies `start` and the history supplies the resulting commit hash.

Inspect each intervening commit and the net range, followed by index, working tree and untracked files.

```sh
git log --first-parent --name-status --no-renames "$G..HEAD"
git diff --no-renames "$G" HEAD
git diff --cached --no-renames
git diff --no-renames
git status --porcelain=v1 --untracked-files=all
```

Disabling rename detection exposes both endpoints as a deletion and an addition. Inspect the range from each required wave's verified commit. Recheck changed prerequisites before releasing dependents.

**Worked restart (pilot fixture).** Wave 1 attempt 1 is green at G1. Wave 2 attempt 1 is held at H2. A fenced quotation at H2 contains the exact future text `### Wave 2 / attempt 2 — green`. The scanner finds no active attempt 2 at H2. Its first active occurrence at G2 clears the wave 2 hold. Wave 3 attempt 1 is then held at H3. At G1b, wave 1 attempt 2 records a green repair. On restart, wave 1 is green at G1b, wave 2's G2 is stale and wave 3 remains held. A successful wave 2 attempt 3 at G2b restores wave 2 eligibility. Only a successful wave 3 attempt 2 can clear H3 and release its dependents. A malformed or duplicate active heading anywhere in this history holds dispatch for investigation.

The worker inspection in `packages/devkit-spec/src/devkit_spec/features/worker/usecases/inspect.py:53–70,156–184` and the `worker-records.md:18,25–28,53` procedure distinguish dirty worktrees from outside-range paths. If an unexplained edit survives quiescence, invalidate the wave checks and retain the checkout. The Host holds acceptance on `SPEC_WORKER_WORKTREE_DIRTY`, or `SPEC_WORKER_SCOPE_OUTSIDE` for committed outside paths. Report the last committed HEAD, dirty paths and status of the sole problem envelope. An emergency commit may include only admitted paths and the problem envelope. If safe staging is impossible, report the absent or uncommitted record and preserve the foreign change for authorized recovery.

### Pilot cases for recovery

| Observation | Expected disposition |
| --- | --- |
| Every leaf accounted for, actual scope checked, all exits pass on the final combined state | Commit the green entry and source, then release dependents. |
| Shared formatter or generator changes verified files | Inspect generated changes and rerun affected exits on the final tree. Only the orchestrator may perform that step. |
| Leaf disappears or a required exit fails or is skipped | Quiesce all writers, hold dependents and repair within scope. Append the next attempt and repeat required checks. |
| An unexplained change falls outside the admitted union | Preserve the checkout and actual Git evidence. Never commit the foreign path. Escalate the blocked turn to the Host as described in the proposal. |

The in-memory green predicate returned green, held, held and held for combined pass, interrupted writer, skipped exit and failed exit respectively. Two separately passing consumer checks can still fail together. A live S/M/L pilot must exercise the combined failure, interrupted writer, scope violation and restart cases, comparing serial and concurrent runs on matched inputs.
