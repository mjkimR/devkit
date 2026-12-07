---
id: SPEC-spec-wave-execution
title: Intra-spec wave execution within one spec worktree
summary: One orchestrator delegates disjoint tasks in a spec worktree, validates their combined changes and records each verified wave for recovery and whole-spec review.
status: completed
created: 2026-12-07
decomposed_from: PROP-intra-spec-wave-orchestration
related_capabilities:
  - CAP-DLV-spec-bundles
  - CAP-DLV-delivery-roles
  - CAP-DLV-delivery-workflows
  - CAP-HARN-command-mount
related_usecases:
  - UC-drive-development-to-integration
workflow: sdd-spec-feature
---

# [SPEC-spec-wave-execution] Intra-spec wave execution within one spec worktree

## 1. Problem Statement & Motivation

Independent consumers of a verified interface can proceed together, but their changes must pass checks on the same checkout. An interrupted worker also needs to distinguish verified prerequisites from stale results. `ADR-spec-worktree-orchestrator` assigns one activity owner to that checkout and its release evidence. `MAT-spec-wave-execution-spike` records the parser and host probes. The matched pilot measures the effect on elapsed time, context reloaded and review findings.

## 2. User Stories

- As an activity worker, I want to dispatch disjoint consumers after their shared interface passes, then verify the combined tree before dependent tasks start.
- As the Host resuming `UC-drive-development-to-integration`, I want to identify the commit supporting each prerequisite and retain a blocked checkout when its changes need disposition.

## 3. Non-Goals

**Scope Excluded.** `PROP-execution-size-xl-screening` owns S/M/L/XL classification, `decomposition_screen`, Unified XL, attach and handoff eligibility, late-XL holds and the third-wave checkpoint. This feature excludes per-leaf worktrees, changes to independent adaptive writers, new envelope kinds and new human gates.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Preserve sequential task metadata

- **Given** a legacy checklist with no active graph marker in its task section,
- **When** the graph reader and `parse_boundaries` read it with the shared Markdown scanner,
- **Then** they MUST stop collecting task metadata at the first active column-zero `## Wave handoffs` or EOF. Order, scanner ordinals, boundaries, extensions and AC interpretation MUST match the legacy prefix. Frontmatter, fenced examples and comments MUST contribute no active syntax. A valid tail leaves the list sequential.

### [AC-02] Admit only complete, ordered graphs

- **Given** an active column-zero wave heading, a checklist task ID or a graph-only child field before the handoff section,
- **When** the validator examines the entire task prefix,
- **Then** it MUST require consecutive `## Wave N` sections from 1 and each implementation checkbox in a wave to have a unique spec-local `[T-NN]` ID (at least two decimal digits), literal boundary paths, direct-child AC requirements, exactly one `_Depends-On:` field and at least one `_Exit-Check:` command. Dependencies MUST be `none` or distinct existing IDs from strictly earlier waves. Partial graphs, duplicate IDs or edges, missing targets, self-edges, cycles and same-wave or forward edges MUST fail with `SPEC_WAVE_GRAPH_INVALID`. Consumers sharing a new interface MUST depend on its earlier skeleton or boundary test.

### [AC-03] Validate the entire handoff tail

- **Given** a sequential or graph prefix followed by an active `## Wave handoffs`,
- **When** the checker scans the remainder through EOF,
- **Then** any active checklist (`scanned.task is not None`), active level-two wave heading (including a second handoff section), or malformed or repeated attempt heading MUST fail with `SPEC_WAVE_GRAPH_INVALID`. Active attempts MUST be column-zero `### Wave N / attempt K — green|held` with one literal status, positive decimal N and K, a declared wave, and unique pairs with increasing K per wave in append order. Checklist and heading quotations in fences or comments MUST be inert.

### [AC-04] Publish one read-only command result

- **Given** `devkit spec wave check --unit <dir> [-w/--workspace-root <dir>] [--format text|json]`, invoked at the root or from a subdirectory,
- **When** it selects the explicit workspace or defaults to the project containing the current directory,
- **Then** it MUST resolve relative Unit and boundary paths against that workspace, report workspace-relative paths and require only a readable Unit and UTF-8 `tasks.md`, including before reconciliation. Exit 0 text stdout MUST be one line, `[WAVE_CHECK: valid]` or `[WAVE_CHECK: sequential]`. JSON stdout MUST be one object, `{"status":"valid"}` or `{"status":"sequential"}`. Missing, unreadable or undecodable input MUST exit 2 with `SPEC_WAVE_UNIT_UNREADABLE` and identify the input to supply. Each of the four validation errors MUST exit 1. On failure, default text mode MUST leave stdout empty and emit the coded advisory and corrective action on stderr. JSON stdout MUST contain only `{"error": <AdvisoryError.to_dict()>}`.

### [AC-05] Resolve the destination through existing ancestors

- **Given** a graph with literal declarations, including a new file below a symlinked directory,
- **When** the checker admits paths,
- **Then** it MUST validate graph structure and the tail first, resolve each destination through existing ancestors and symlinks, then check static reservations before same-wave overlap. Within each step it MUST report the first defect in declaration order. An escaping, ambiguous or unresolvable destination MUST yield `SPEC_WAVE_PATH_ESCAPE` identifying its task and path and directing replacement with an unambiguous workspace path. A structural defect MUST identify the affected tasks or checklist locations and field or edge to repair.

### [AC-06] Refuse reserved and intersecting declarations

- **Given** canonical paths relative to the selected workspace,
- **When** the checker compares path components,
- **Then** declaring the root itself (`.`), or equaling, enclosing or descending from the current Unit directory (including `tasks.md`, `reconcile.md`, `envelopes/`), `.devkit/`, `.claude/`, `.codex/`, `.agents/`, `AGENTS.md` or `CLAUDE.md` MUST yield `SPEC_WAVE_RESERVED_OUTPUT`. The advisory MUST identify task, declaration and reservation and assign the output back to the orchestrator. Same-wave equality or ancestor/descendant overlap, including aliases, MUST yield `SPEC_WAVE_OVERLAP` naming both tasks and destinations to narrow or order in separate waves with a dependency. Sibling components such as `src/api` and `src/api2` MUST pass this comparison.

### [AC-07] Preserve retained ordinal evidence during repair

- **Given** a task with integer ordinal evidence in `scope_extensions`,
- **When** an earlier wave needs repair or a follow-up is proposed,
- **Then** reordering, inserting or deleting tasks MUST preserve every retained scanner ordinal. Repair MUST stay within the existing task's admitted boundary. An impossible repair MUST hold for authorized Host replanning before edits. A later task may be appended only if its edges preserve wave order and frozen ordinals.

### [AC-08] Assign one orchestrator per activity

- **Given** one independently scheduled spec activity,
- **When** it allocates work under `ADR-spec-worktree-orchestrator`,
- **Then** the local Planning or Development worker, or the Host in direct mode, MUST own one activity worktree and its combined result. A leaf inherits that checkout. Planning may parallelize read-only scouts before independent challenge and applicable UX review. Development may dispatch writing leaves. Maximum depth is Host → activity worker → leaf. If nested invocation is unavailable, use direct Host delegation or serial work in the worker. Read-only roles and implementers MUST have Git read authority only. Both activity workers retain `[read, commit]` on their activity branch with no push, merge, rebase, reset or amend. The Host retains lifecycle and integration authority.

### [AC-09] Project the editing leaf into all three hosts

- **Given** the spec bundle core preset,
- **When** role contract tests render its registered `implementer` subagent asset from `subagents/implementer.md.jinja` in `bundle.toml`,
- **Then** `presets.core.assets` MUST include it. The template MUST declare role `implementer`, `x-execution: isolated`, `x-invocation: optional`, `x-git-actions: [read]` and inherit model and effort. Tests MUST compare each generated file and its prompt with the following settings and the edit, check, Git and delegation limits in AC-10.

| Host and contract | Generated file | Required settings |
| --- | --- | --- |
| Claude Code, emulated | `.claude/agents/implementer.md` | Exactly `[Read, Grep, Glob, Write, Edit, Bash]` |
| Codex, emulated | `.codex/agents/implementer.toml` | `sandbox_mode = "workspace-write"`, no projected tool list |
| Antigravity, unverified | `.agents/agents/implementer.md` | `[view_file, grep_search, replace_file_content, run_command]`, `commandExecutionPolicy: sandbox`, `subagent: true`, `mainAgent: false` |

### [AC-10] Assign literal edits and collect a factual return

- **Given** a clean activity HEAD and index,
- **When** the orchestrator dispatches an implementer,
- **Then** it MUST record the baseline and assignments and supply worktree, HEAD, wave and task IDs, ACs, literal scopes, reserved outputs, allowed read-only checks, current interface, prior handoff and settled proposal/PADR decisions in a **Do not re-ask** block. The leaf MUST edit only assigned paths, use shell only for permitted checks, and return actual paths, check results, deviations and blockers. Delegation, Git writes, Unit records and shared formatting, sync, builds or generation belong outside leaf authority.

### [AC-11] Check indirect outputs before dispatch

- **Given** two assignments whose literal scopes passed the static CLI,
- **When** the orchestrator derives write destinations from their tools and configuration,
- **Then** it MUST compare canonical scopes and indirect outputs across assignments and against reservations. Disjoint bounded assignments may run concurrently on emulated hosts. An escape, unbounded output or intersection MUST hold the proposed dispatch. Narrow or serialize assignments, or assign shared generation to the orchestrator. Two disjoint source edits that generate the same file MUST trigger this hold.

### [AC-12] Inspect actual edits before running shared tools

- **Given** that every writer has stopped,
- **When** the orchestrator compares HEAD, index, tracked and untracked edits against the baseline and admitted union,
- **Then** it MUST inspect deletions and both rename endpoints before shared tools run and MUST use independent writer attribution when available. Without it, the record MUST identify union verification and its inability to attribute an edit inside a sibling's admitted scope. An unexplained outside-union path MUST invalidate checks and hold the wave.

### [AC-13] Run every exit on the final combined tree

- **Given** accounted-for leaf returns and verified edit scope,
- **When** the orchestrator runs shared formatting, sync, builds, lint or tests,
- **Then** it MUST inspect resulting changes and run every required exit against the final combined state, deduplicating identical commands in task order. A missing return, failed combined exit or skipped required check MUST hold dependents even if individual leaves passed. A repaired wave MUST repeat verification before release.

### [AC-14] Commit verified source with an immutable handoff

- **Given** a wave attempt ready for disposition,
- **When** the orchestrator appends its unique attempt heading under `## Wave handoffs`,
- **Then** it MUST record starting HEAD, observed base and task IDs followed by five non-checklist items in order: (1) changes by file and task, (2) deviations from plan and reasons, (3) checks and results, including unrun checks and reasons, (4) remaining issues, (5) next-wave inputs, disposition and any user question. Fence quoted checklists. Only the orchestrator may update shared Unit records and checkboxes or commit a wave. It MUST commit a green entry with the verified source before releasing dependents. Held entries grant no release. A worker turn still has one run envelope across all attempts.

### [AC-15] Replay holds and stale greens per wave

- **Given** the committed entries at HEAD in append order,
- **When** an activity resumes,
- **Then** a hold MUST block its wave until a later green for that same wave. A green repair to wave N MUST invalidate every higher-numbered wave's earlier green. Require fresh checks and a committed green in order against the repaired inputs. For example, repairing green wave 1 makes previously green wave 2 stale and leaves a held wave 3 held. An absent green, unresolved hold or stale prerequisite MUST prevent dependent dispatch.

### [AC-16] Locate the commit that introduced each active green

- **Given** the Unit's repository-relative task path and its file from `git show "HEAD:$tasks"`,
- **When** the orchestrator scans each changed version in chronological first-parent history and its first parent's version with the same Markdown scanner,
- **Then** the parent's complete active entries and contents MUST remain an unchanged prefix. An absent parent file is empty only on first creation. For every active green at HEAD require exactly one commit G introducing the pair and matching the full entry at HEAD, with the recorded starting HEAD ancestral to G and G ancestral to HEAD. A fenced or commented quotation cannot introduce an attempt. Missing, unreadable, rewritten, repeated or ambiguous evidence MUST hold release. From each relied-on G, inspect every intervening first-parent change and the net range, index, unstaged edits and untracked files, including both rename endpoints. Recheck changed prerequisites before release.

### [AC-17] Retain unexplained dirty or outside-scope evidence

- **Given** interrupted work or an unexplained outside-scope edit,
- **When** writers quiesce,
- **Then** the orchestrator MUST preserve and report affected paths, invalidate checks and hold dependents. It may retry an authorized in-scope repair after inspection. It MUST neither stage the foreign path, automatically revert it nor expand scope retroactively. If dirt remains at turn end, return blocked/failed to the Host with last committed HEAD, dirty paths and status of the sole problem envelope. Any emergency commit may include only admitted paths and the problem envelope. Report an absent or uncommitted envelope if safe staging is impossible. The Host MUST retain the worktree on `SPEC_WORKER_WORKTREE_DIRTY`, reject committed outside paths on `SPEC_WORKER_SCOPE_OUTSIDE`, and require a clean in-scope range and resolved recorded problems before acceptance.

### [AC-18] Review concurrent emulated-host work independently

- **Given** concurrent emulated-host leaf writes contributing to a spec, including at low activity effort,
- **When** Development closes the combined change,
- **Then** the orchestrator MUST commission an independent whole-spec `code-reviewer` over the actual range, overriding low-effort author self-review for code. Reconciliation and its `reconcile-reviewer` retain the existing effort contract, including low-effort self-verification. The `spec-orchestrate`, `spec-delegate`, `spec-tasks`, `spec-review`, `effort.md.jinja`, worker-records and both worker role instructions MUST agree on their applicable graph, dispatch, recovery and review duties.

### [AC-19] Publish the contracts with their Living Spec owners

- **Given** verified implementation and the target inventory in `PROP-spec-wave-execution-target`,
- **When** the spec is reconciled,
- **Then** `CAP-DLV-spec-bundles` §4 MUST publish grammar, legacy and missing-edge examples, handoff fields and CLI contract. `CAP-HARN-command-mount` §§4.2, 4.3 and 4.7 MUST identify the command, workspace/format behavior and exit-class exceptions. `CAP-DLV-delivery-roles` and `CAP-DLV-delivery-workflows` MUST publish authority, path admission, recovery and the rule 15 exception. `ARCH-04-delivery-strategy` §§2.3 and 5, `ARCH-04-1-ecosystem-boundaries` and `ARCH-04-2-delivery-policy` MUST locate review, depth, actors and per-activity allocation. `ARCH-05-2-components` §2 and numbered §3 MUST identify the mounted worker use case, existing worker → entrypoints edge and isolated-execution supervisor's separate responsibility.

  The delivered use case MUST walk two consumers through a combined failure and repaired handoff. Create DESIGN-spec-wave-execution for the parser, admission, combined exit and committed restart mechanism. Extend `DOMAIN-delivery-relationships` with two specs that each use T-01, distinguishing earlier-wave task dependencies from Unit prerequisites. Create OPS-spec-wave-recovery routing interruptions, changed prerequisites and unexplained dirt to the orchestrator or retaining Host under the delivery workflow contract.

### [AC-20] Compare matched serial and wave executions

- **Given** matched existing S/M/L fixtures, each with the same starting inputs, shared interface and two independent consumers in both runs,
- **When** the pilot runs each fixture serially and with waves,
- **Then** it MUST record actual invocation support by host, attribution availability and limits, elapsed time, prior diffs reloaded and defects first found in whole-spec review. Demonstrate concurrent disjoint edits, canonical overlap and reserved-path refusal, active post-handoff checklist refusal with fenced control, shared generated-output refusal, outside-union detection, combined failure, interrupted writer, dirty-tree retention and restart. Exercise an earlier-wave repair, same-wave hold clearance and a fenced future green in first-parent history. Verify independent whole-spec code review on a low-effort concurrent emulated-host run and its effort-based reconciliation. Preserve observed results for the dependent proposal.
