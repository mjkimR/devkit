---
id: MAT-wave-execution-spike
created_at: 2026-12-07
---

# [MAT-wave-execution-spike] Task graphs, worker boundaries and proposal screening

Source checkout: `plan-intra-spec-wave-orchestration`, commit `df6ff64fc6050edff7971bcdeec78f40d5a341bc`. No local or fetched `dev-*` branch matched. Paths and line numbers below identify that source. The CLI and parser observations are current behavior. The decision tables are design walkthroughs for Development to turn into regression cases.

## Q1. Represent dependencies without changing task identity for current consumers

The checklist scanner returns a checkbox and title (`packages/devkit/src/devkit_agt/features/rules/models/markdown.py:30`). Coverage collects title AC tags and direct-child requirements (`packages/devkit-spec/src/devkit_spec/features/governance/usecases/task_coverage.py:92`). Scope inspection keeps a separate ordinal and parses multiline boundaries and extension annotations (`packages/devkit-spec/src/devkit_spec/features/entrypoints/repositories/bundle.py:74`). The scope-extension envelope names a positive task ordinal (`packages/devkit/src/devkit_agt/features/workflow/models/envelope.py:130`). The published task authoring example puts scope, ACs and verification on the checklist item (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/SKILL.md:13`).

**Selected:** inline task IDs, dependency edges, explicit wave headings and per-task combined exit commands as shown in the proposal. Reuse the Markdown scanner, AC ownership and boundary reader. Keep graph interpretation in devkit-spec. Ignore code, comments and frontmatter when detecting graph syntax. Preserve the task list's order for current ordinal consumers, including scope extensions. Reject partial opt-in. The extra syntax is visible at review and a task can move without changing its graph ID.

**Alternative:** put a second YAML graph in frontmatter keyed by task ordinal. The graph is easy to deserialize, but inserting a checklist task silently redirects edges and checks. A separate mapping by stable ID avoids the ordinal hazard at the cost of duplicating task ownership. Implicit topological layers alone also hide the point at which a shared interface is verified.

| Input | Expected dispatch result |
| --- | --- |
| Old list of two unmarked checklist tasks with current boundary/AC metadata | Process in document order with existing verification. No graph validation, automatic bundling or required migration. |
| T-02 depends on missing T-99, or duplicates T-01 | Reject before writing. Identify the referring item and missing or duplicated ID. |
| T-01 → T-02 → T-01 or a self-edge | Report cycle members. A forward or same-wave dependency is also invalid. Do not silently drop edges. |
| Same wave owns `src/api/` and `src/api/parse.py` | Overlap by path component. Narrow scopes or add a dependency and move the later task. `src/api2/` is disjoint. |
| Two independent inputs both regenerate `viewer/static/index.js` | Include transitive outputs before admission. Reserve the generator/output for the orchestrator after quiescence. |
| An assigned directory symlinks to the other consumer or outside the checkout | Resolve existing ancestors of all outputs, including new files. Reject intersecting, escaping or ambiguous destinations. |
| Task 2 has a recorded scope extension and a failed wave needs replanning | Preserve ordinal 2 through worker inspection. Append a follow-up task instead of moving task 2. |
| Shared interface and two independent consumers | Green interface unlocks both consumers. Host capacity can serialize the consumers inside the same logical wave without affecting the estimate. |

A read-only probe passed a two-task graph containing unknown T-99 through current `count_tasks` and `parse_boundaries`. It produced `(0, 2)` and two correct ordinal/path/AC triples. Removing the ID tags gave the same result. This establishes reader compatibility for the example and demonstrates why graph validation is still needed.

## Q2. Persist once per wave and resume at a known source

The Unit already has implementation tasks. By contrast, `packages/devkit/src/devkit_agt/features/workflow/models/envelope.py:204` models envelope status, summary, checks, questions and problems. The worker CLI takes run-level evidence (`packages/devkit/src/devkit_agt/features/workflow/cli/envelope.py:191`). The spec procedure requires exactly one worker envelope per run, even on pause (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md:5`).

**Selected:** append non-checklist attempts to the owning Unit's `tasks.md`. Changes, deviations, checks, issues and next inputs stay beside current assignments. Only the orchestrator writes them. Append at quiescence, keep history when retrying, and commit the verified source and handoff together. The cost is growth of a shared file. Headings under `## Wave handoffs` do not add tasks, dependencies or coverage.

**Alternative:** one worker envelope per wave provides immutable numbering and typed checks, but changes run counts, effort and the meaning of a pending worker question. Making each wave a separate worker turn imposes restart overhead even for a two-minute local check. Reusing a generic review envelope would also conflate implementation and independent verification.

**Reset drill.** A committed wave-one attempt identifies T-01, its changed interface and test, no deviation, the passing combined command, no open issue and the consumer inputs. A fresh orchestrator finds that commit, compares current source and checkpoint digest, reads the accepted decision and T-02's AC and boundary, and inspects outstanding worker holds. With matching evidence it can dispatch T-02. A missing handoff, dirty implementation input, reopened prerequisite or missing leaf return holds dispatch until the actual changes and checks are reconciled. Independent code review reads the whole range even when routine resume needs only this handoff.

## Q3. Identify the writer before accepting edits

`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:30` enumerates host-specific projection keys. Its renderer at line 160 omits unsupported roles and annotates emulated/unverified ones. `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py:211` tests the worker's commit authority, and line 419 checks serialized Codex settings and the confinement caveat. `packages/devkit-dist/tests/integration/features/distribution/test_subagent_contracts.py:106` checks generated projections. The Planning and Development worker sources both give the worker commit authority and expose host-specific tool sets at `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/{planning-worker,development-worker}.md.jinja:7`.

| Effective host | What projection establishes | Leaf admission |
| --- | --- | --- |
| Claude Code | Named tools and omitted Agent can narrow tool/delegation access. A Write/Edit tool list does not restrict each leaf to its assigned files. Unrestricted Bash would also admit mutation. | Omit spawn tools. Admit shell checks only with effective read-only execution or run them centrally. Require independent attribution or actual path confinement for simultaneous writers. |
| Codex | A read-only sandbox can inspect. A writable `sandbox_mode` is worktree-wide. Current role tests explicitly describe assignment boundaries as emulated. | Baseline and compare each serial writer unless the runtime separately proves confinement/attribution. |
| Antigravity | Tool list and sandboxed command policy can be serialized. Working-directory behavior in the current worker contract is unverified. | Verify effective capability before use. If it cannot be verified, use the orchestrator as single writer. Unsupported roles have no native projection. |

**Selected:** admission from observed effective permissions and evidence. A trusted journal must identify writes by leaf and subprocess, including creates, deletes and both rename endpoints. Independently compare aggregate changes to the admitted union, including untracked files and the index. Do not accept self-report as provenance. The cost is serialized writing on many hosts.

**Alternative:** trust leaf return lists plus the aggregate diff. If A changes B's file and B reports it, every path can still belong to the union. The orchestrator cannot detect the cross-write from that evidence. Per-leaf worktrees provide attribution but conflict with the selected SDD checkout boundary.

**Walkthrough.** In a confined parallel run, attempt A→B's file. A denied write or independent writer-tagged event identifies the violation. On an emulated host, serialize A and B: after A returns, B's file is outside A's individual snapshot boundary, even though it belongs to the future union. Hold before formatting. In direct mode the Host applies the same test to top-level leaves. If a usable leaf cannot be invoked, the orchestrator executes in order with independent review at its established stage. Source scope and result checking already sit in `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md:18`; `spec-orchestrate/SKILL.md.jinja` in the same skills directory assigns scheduling and committed-range acceptance to the Host. Development adds a pre-commit worktree comparison for leaves alongside that final acceptance.

## Q4. Screen composition independently from cost

`packages/devkit-spec/src/devkit_spec/base/axes.py:29` and `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md:23` both encode absent/S/M/L. A direct probe returned no blocker for absent size and the same XL blocker with or without explicit false `needs_decompose`. Lowercase `xl` was blocked. Attach reads the requested tip and distinguishes accepted Planning and Development paths (`packages/devkit-spec/src/devkit_spec/features/delivery/usecases/attach.py:106`). Direct and repair use size checks that Planning acceptance does not call (`packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py:152`, line 287). Composed acceptance checks the source separately (`packages/devkit-spec/src/devkit_spec/features/delivery/usecases/native_plan_accept.py:148`). Both handoff paths check acceptance and decomposition (`packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py:377`, `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/native_handoff.py:157`).

**Option 1:** preserve the absolute XL blocker. One predicate is cheap, but a four-stage migration with one rollback unit gets split artificially. **Option 2 (selected):** screen independently, keep an unscreened legacy XL blocked, evaluate a positive cohesive case once at plan-accept, checkpoint before wave four. A version date or freshly scaffolded default would silently reclassify old drafts copied or edited later. Use an explicitly authored screen. See `PADR-execution-size-screening`.

| Case | Workflow entry and attach of nonaccepted Planning source | Direct / repair | Planning acceptance | Plain and composed handoff |
| --- | --- | --- | --- | --- |
| Legacy absent/S/M/L, no split marker | Existing route | Existing eligibility | Existing review | Existing accepted-source guards |
| XL, screen absent | Hold for Backlog screening | Refuse | Refuse | No new acceptance to carry |
| Any size, mixed outcomes, screen split or needs_decompose true | Hold for decomposition, including contradictory cohesive + true | Refuse | Return to Backlog with evidence | Refuse before writes |
| XL, explicitly cohesive | Enter Planning | Refuse even if other guards pass | Require complete Unified XL packet and ordinary recorded decision on the reviewed source | Revalidate packet and accepted evidence in both paths before effects |
| Malformed size or screen | Refuse with field/value | Refuse | Refuse | Refuse new invalid input |
| First XL in tasks after handoff | Already in Development | No historical shortcut | No retroactive acceptance | Apply reviewed contingency if it covers this graph, otherwise stop before production edits and route the worker problem to the Host |

A legacy decision already valid at its accepted source keeps its existing handoff eligibility. Do not infer a screen from a date, a changed branch name or acceptance status alone. Preserve the accepted-plan attach exception and dev-attach identity checks. For a newly screened XL require bound Planning acceptance and its packet. An unbound/single-file historical handoff follows the old status-only contract unless it opts into the new screen. An accepted XL without a gate cannot exploit repair to manufacture a Planning decision.

**Mechanical entry.** The current disk check reads one field as a string; a simple broadened value list would admit every legacy XL. The registry only admits runner and human checks from workflow declarations (`packages/devkit/src/devkit_agt/features/workflow/models/checks.py:29`; `services/evaluation/primitives.py:55` under the same feature). Extend the generic disk vocabulary with a conditional field comparison, keeping SDD meaning in the spec bundle. Combine the size enum, optional cohesive screen, absence/false split marker and “if XL, require cohesive” at intent. Keep historical acceptance handling in lifecycle reads. Exercise the same fixtures through workflow next (unmet, no new gate), attach against tip, plain/check/composed acceptance and both handoffs. Validate completeness before writes; the Host judges the substance. Existing tests start in `packages/devkit-spec/tests/integration/features/proposals/test_size_gate.py:60`.

## Q5. Establish green and decide whether wave four is safe

**Selected:** verify the combined tree after all returns, inspect changes before shared tools run, then verify orchestrator-generated changes and checks. A green wave costs a combined check but catches semantically incompatible changes to disjoint files. **Alternative:** advance on green leaf checks and review at the end. Independent consumer tests can both pass while their combined registry fails; later waves then depend on an invalid contract. Requiring user approval for each wave would change the existing decision authority without establishing correctness.

| Observation | Orchestrator disposition and evidence |
| --- | --- |
| Both leaves stop, boundaries match, combined command passes | Record both paths, command/result, source identity and downstream interface. Commit and release the next wave. |
| One leaf disappears or a check fails/is skipped | Stop dispatch and establish quiescence. Preserve dirty changes, name missing evidence and actual attempts in a held entry. Repair from observed state, repeat affected checks, append a new attempt. An unresolved turn-level blocker takes the existing worker problem/resolution route. |
| Third green wave, original base A now B | Pause before wave four. Inspect A..B for changes to the verified interfaces, rollback unit and outstanding review/reconcile targets. Record A, B, affected paths and remaining checks in handoff item 5. Unaffected drift can continue with evidence. A changed shared interface requires bounded revalidation against B; missing authority/evidence holds. Never fetch, merge or change base without existing authority. |
| Context lost just before wave four | Read the last committed handoff. Re-observe the base and compare it with recorded B. A changed base or missing disposition requires a fresh checkpoint before dispatch. |

The current worker record carries questions/problems and the matching answer/resolution identity (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md:5`). The checkpoint adds a disposition inside the wave record. It changes neither the gate nor the one-worker-record-per-run contract. The reset and moving-base examples are design traces. Live host isolation, combined-check failures, interruption recovery and elapsed-time comparisons require the Development pilot.


## Read-only probe results

A second in-memory probe used the repository's checklist and boundary readers on an unmarked two-task list. Its ordinals were 1 and 2. A graphlib reference check returned unknown T-99 and the cycle T-01 → T-02 → T-01. Path-component comparison flagged the directory/child and identical generator destinations and accepted the distinct sibling prefix. In a two-file content map where A changed both files, the union comparison passed and the serial A-only comparison identified B's file. A green predicate applied to combined pass, interrupted writer, skipped exit and failed exit returned green, held, held and held. These probes exercised the design cases in memory; the current package implements only the cited scanners and legacy guards.
