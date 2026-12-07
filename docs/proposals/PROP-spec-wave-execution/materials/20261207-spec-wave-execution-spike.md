---
id: MAT-spec-wave-execution-spike
created_at: 2026-12-07
---

# [MAT-spec-wave-execution-spike] Executing and recovering a verified wave

The parser and CLI observations below come from Planning at `df6ff64fc6050edff7971bcdeec78f40d5a341bc`. The source probe found no local or fetched `dev-*` branch. The confirmed decisions and first challenger review are retained in Git at `2c406ca639899f045c6610b6c37cd7c4bbe75456`. Pilot cases below describe expected results. Live host behavior and elapsed time remain unmeasured.

## Q1. Task identity, dependency order and literal paths

The checklist scanner returns a checkbox and title (`packages/devkit/src/devkit_agt/features/rules/models/markdown.py:30`). Coverage collects title AC tags and direct-child requirements (`packages/devkit-spec/src/devkit_spec/features/governance/usecases/task_coverage.py:92`). Scope inspection keeps a separate ordinal and parses multiline boundaries and extension annotations (`packages/devkit-spec/src/devkit_spec/features/entrypoints/repositories/bundle.py:74`). The scope-extension envelope names a positive task ordinal (`packages/devkit/src/devkit_agt/features/workflow/models/envelope.py:130`). The published task authoring example puts scope, ACs and verification on the checklist item (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md:13`).

The in-memory two-task probe produced `(0, 2)` from `count_tasks` and two correct ordinal/path/AC triples from `parse_boundaries`, even with an unknown T-99 edge. The unmarked list retained ordinals 1 and 2. The reference graph check detected the unknown edge and a two-node cycle. Path-component comparison detected directory/child overlap and a shared generator destination while admitting sibling prefixes. These observations establish why the current readers need a separate graph validation step.

| Input to the proposed `devkit spec wave check --unit <dir>` | Expected result |
| --- | --- |
| Legacy checklist without graph syntax | Keep existing order, AC and scope evidence. |
| Partial graph, duplicate ID, missing target, self-edge, cycle, same-wave or forward dependency | Reject before dispatch with the affected task IDs. |
| One task owns `src/api/`; another owns `src/api/reader.py` or a symlink resolving there | Refuse overlap. Accept distinct `src/api2/` if its canonical destination is disjoint. |
| New file under a symlink, two consumers declare the same generated output, or output escapes checkout | Resolve existing ancestor, compare path components, reserve shared output for the orchestrator and reject escaping or ambiguous destinations. |
| A prerequisite needs repair before a task with retained ordinal-based `scope_extensions` | Repair under the prerequisite's existing task and boundary. Forbid any insertion, deletion or reordering that shifts retained ordinals. Hold for replanning if the repair cannot fit. |
| A handoff quotes a checklist or a boundary | Stop both task metadata and graph parsing at the column-zero `## Wave handoffs` heading outside a code fence. |

Inline IDs keep dependency edges stable and the established checklist retains ordinal-based scope evidence. A separate YAML graph keyed by ordinal would redirect an edge when a task is inserted. The comparison holds only for declared paths and known indirect outputs.

## Q2. Persist one handoff and resume at its Git tree

The Unit already has implementation tasks. By contrast, `packages/devkit/src/devkit_agt/features/workflow/models/envelope.py:204` models envelope status, summary, checks, questions and problems. The worker CLI takes run-level evidence (`packages/devkit/src/devkit_agt/features/workflow/cli/envelope.py:191`). The spec procedure requires exactly one worker envelope per run, even on pause (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md:5`).

One orchestrator records each attempt under `## Wave handoffs` in `tasks.md`. A green attempt commits the verified source and handoff together. The commit introducing that entry identifies the checked tree. A separate envelope per wave would change run counts and the meaning of an unresolved worker problem.

In the reset drill, locate the commit introducing the latest applicable green entry on the activity branch and verify that it is an ancestor of HEAD. Inspect `git diff <wave-commit>..HEAD` and `git status --porcelain --untracked-files=all`. Check intervening commits, staged, unstaged and untracked paths against the affected prerequisites and outstanding holds. A changed verified input or missing return holds dependent work until repaired and checked. Whole-spec reviewers still read their committed scope.

## Q3. Concurrent disjoint leaves on emulated hosts

`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:30` enumerates host-specific projection keys. Its renderer at line 160 omits unsupported roles and annotates emulated/unverified ones. `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py:211` tests the worker's commit authority, and line 419 checks serialized Codex settings and the confinement caveat. `packages/devkit-dist/tests/integration/features/distribution/test_subagent_contracts.py:106` checks generated projections. The Planning and Development worker sources both give the worker commit authority and expose host-specific tool sets at `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/{planning-worker,development-worker}.md.jinja:7`.

Claude Code projects named tools, Codex projects a sandbox mode, and Antigravity projects tools and a command policy. These fields do not establish per-file confinement or independent per-writer change attribution. A two-file probe where A edited both A and B's assigned files passed a union comparison. Comparing A's writes alone identified B's path. The probe establishes the limit of aggregate evidence.

The approved choice permits concurrent disjoint leaves on these hosts. The orchestrator first checks canonical scopes, known outputs and reserved records, then verifies actual changes against their union after all leaves stop. It checks every combined exit and commissions a whole-spec code review. Use independent writer attribution when available. Otherwise record union verification and its limit. An unexplained path outside the union holds the wave. A sibling write entirely inside the union may be visible only to attribution or semantic review. Overlapping assignments are narrowed or serialized. When nested invocation is unavailable, use top-level leaves in direct mode or execute sequentially.

## Q5. Green-wave evidence and recovery

| Observation | Expected disposition |
| --- | --- |
| Every leaf accounted for, actual scope checked, all exits pass on the final combined state | Commit the green entry and source, then release dependents. |
| Shared formatter or generator changes verified files | Inspect generated changes and rerun affected exits on the final tree. Only the orchestrator may perform that step. |
| Leaf disappears or a required exit fails or is skipped | Quiesce all writers, hold dependents and repair within scope. Append the next attempt and repeat required checks. |
| An unexplained change falls outside the admitted union | Preserve the checkout and actual Git evidence. Never commit the foreign path. Escalate the blocked turn to the Host as described in the proposal. |

The in-memory green predicate returned green, held, held and held for combined pass, interrupted writer, skipped exit and failed exit respectively. Two separately passing consumer checks can still fail together. A live S/M/L pilot must exercise the combined failure, interrupted writer, scope violation and restart cases, comparing serial and concurrent runs on matched inputs.
