---
id: ADR-adaptive-host-discretion
title: The adaptive Host chooses its own orchestration
summary: "For adaptive development, we let the Host choose any orchestration that reaches the goal and fix a limit only where breaking it surely wastes work, to keep the approach fast and flexible, accepting less uniform runs."
status: accepted
created_at: 2026-12-24
proposal: SPEC-adaptive-shared-worktree
supersedes: [ADR-worktree-isolated-parallel-workers, ADR-lead-shared-worktree, ADR-coordinator-led-adaptive-delegation, ADR-adaptive-check-tiers, ADR-adaptive-batch-sequence, ADR-adaptive-trial-selection, ADR-adaptive-single-trial, ADR-spec-worktree-orchestrator, ADR-adaptive-kernel-recast, ADR-leads-on-request, ADR-adaptive-steering, ADR-adaptive-extension-points, ADR-adaptive-doc-first-direction, ADR-adaptive-requires-document-system, ADR-adaptive-trial-evidence, ADR-orchestration-stance-as-docs-skill, ADR-adaptive-development-and-research]
---

# [ADR-adaptive-host-discretion] The adaptive Host chooses its own orchestration

Superseded in part by `ADR-project-steering-reading`: the Host's freedom to delay the full project Steering read past the outset of a delegated outcome or the framing of a new or reopened design in an outcome or specific action, and the certain-loss test for this reading order alone.

## 1. Context & Problem Statement

Adaptive development exists to reach a goal without the process of SDD. Its decisions had nevertheless fixed how the
Host works: one worktree per writer, roles that never delegate, a recorded boundary and brief for each task, a fixed
order of checks with a reviewer and a documenter for every batch, and independent reproduction of every trial. Some of
these rules were stricter than SDD, whose waves run several writers in one worktree. Each rule answered a possible
risk, but few prevented a loss that occurs in most runs, and together they slowed simple work and blocked useful patterns.

## 2. Decision Drivers

- The result counts: the user's goal, checked and reported truthfully.
- The Host sees the actual task and can judge cost and risk better than a fixed rule.
- New orchestration patterns need no change to the kernel.
- A limit costs every run, so it must prevent a loss that is nearly certain without it.

## 3. Considered Options

- **Host discretion with few fixed limits** (selected): fast and flexible, but runs differ and a poor choice by the
  Host shows only in the result.
- **Loosen single rules when they get in the way**: smaller changes, but the next strict rule returns by the same route.
- **Keep the fixed procedure**: uniform and easy to audit, but slower than the work often needs and stricter than SDD.

## 4. Decision Outcome

We leave orchestration to the Host, because it can weigh cost and risk for the task at hand.

- The Host chooses the pattern, the subagents and their nesting, the worktrees, the boundary records, the reviews and
  the order of work. → `CAP-DLV-adaptive-development#host-discretion` (MAY)
- Two agents never edit one file in one worktree at the same time, because the edits overwrite each other. →
  `CAP-DLV-adaptive-development#one-writer-per-file` (MUST NOT)
- Agents that write in one worktree share its index and HEAD, so one of them commits after the others stop. →
  `CAP-DLV-adaptive-development#one-committer-per-shared-worktree` (MUST)
- Unfinished work of others is never discarded to clear the way. →
  `CAP-DLV-adaptive-development#unfinished-work-kept` (MUST NOT)
- Discretion covers how the Host works, not what it may do. The user's goal, constraints and permissions, the project's
  required verification, declared extension checks included, and truthful reports stay binding. →
  `CAP-DLV-adaptive-development#role-boundaries` (MUST), `CAP-DLV-adaptive-development#verified-landing` (MUST),
  `CAP-DLV-adaptive-development#truthful-verification` (MUST)
- Recommendations stay recommendations. A new fixed limit on orchestration is added only when breaking it surely
  wastes work or loses it, and its decision names that loss. A possible risk or a tidier process is not enough.
- The `devkit adaptive boundary` and `plan` commands are aids that the Host may use. The tier names `task`, `batch` and
  `gate:<name>` group the checks an extension declares, and a gate runs on demand. →
  `CAP-DLV-adaptive-development#named-gates` (MUST)
- `boundary check` compares tasks of one worktree, and `boundary audit` leaves out what another recorded task of the
  worktree changed inside its own scope. → `CAP-DLV-adaptive-kernel#scope-overlap` (MUST),
  `CAP-DLV-adaptive-kernel#shared-worktree-attribution` (MUST)
- A sequence of landings keeps one pointer in current context, and working notes stay in an ignored directory. →
  `CAP-DLV-adaptive-development#sequence-pointer` (MUST), `CAP-DLV-adaptive-development#host-scratchpad` (MUST)
- If no competing candidate passes its required checks, the last verified result stands. →
  `CAP-DLV-adaptive-development#selection-fallback` (MUST)

Supersedes in part `ADR-worktree-isolated-parallel-workers`: every decision clause, the separate worktree per concurrent writer, the serialized fallback and the fixed integration order.

Supersedes in part `ADR-lead-shared-worktree`: every decision clause, the lead's shared-worktree procedure and the separate worktrees of the Host's writers.

Supersedes in part `ADR-coordinator-led-adaptive-delegation`: every decision clause, the coordinator's fixed ownership of integration and the assignment authority chain.

Supersedes in part `ADR-adaptive-check-tiers`: every decision clause, the mandatory task and batch steps, the reviewer and document passes per batch and the bounded repair procedure; the tier names of `devkit adaptive plan` and on-demand gates are restated above.

Supersedes in part `ADR-adaptive-batch-sequence`: every decision clause, the order of planning and landing, the whole-sequence reviewer pass and the handoff rules; the sequence pointer and the ignored scratchpad are restated above.

Supersedes in part `ADR-adaptive-trial-selection`: every decision clause, direct coordination, the verification reserve and the mandatory independent reproduction; the fallback to the last verified result is restated above.

Supersedes in part `ADR-adaptive-single-trial`: every decision clause, who compares a single trial and the mandatory independent and batch reviews.

Supersedes in part `ADR-spec-worktree-orchestrator`: the clause "`ADR-worktree-isolated-parallel-workers` retains its separate-worktree decision for independent adaptive writers, including nested adaptive writers" only.

Supersedes in part `ADR-adaptive-kernel-recast`: the clause "Roles never delegate, never address one another and return only to the Host; no role lead, parent chain or child budget exists" and the reviewer check in "Governing documents stay named in each brief and are checked by the reviewer and the Host, not by a command", and "stays Host-authored" for `.devkit/adaptive-dev.md` as a fixed limit, only.

Supersedes in part `ADR-leads-on-request`: the adaptive clauses on a lead's single boundary record, the Host's retained review, serial writers, the three-tier limit and independent comparison, and the fallback to direct assignment with a notice, for adaptive development only; leads on request and every `orchestrate` clause remain in force.

Supersedes in part `ADR-adaptive-steering`: the clause "Independent comparison stays in force" only.

Supersedes in part `ADR-adaptive-extension-points`: the statement in the worked example that the Host dispatches a domain subagent "under the same hub-only rule as a kernel role" only.

Supersedes in part `ADR-adaptive-doc-first-direction`: clause 2 as a requirement; recording a shared interface that outlives its assignment stays available.

Supersedes in part `ADR-adaptive-requires-document-system`: the clause that `ADR-worktree-isolated-parallel-workers` "stays in force unchanged" only.

Supersedes in part `ADR-adaptive-trial-evidence`: the clause "Each trial ends at its own bound" as a requirement only.

Supersedes in part `ADR-orchestration-stance-as-docs-skill`: the clause "Spec and adaptive-dev cite the skill as their base and keep only what their layer adds" for adaptive-dev only, whose Host follows the stance only where it agrees with this decision.

Supersedes in part `ADR-adaptive-development-and-research`: the clause "Only the coordinator updates it" as a fixed limit; the Host keeps the current context and may hand an update to a role.

## 5. Consequences

- **Positive**: Simple work needs no records or fixed passes, and the Host can combine leads, parallel implementers,
  competing attempts and reviews freely.
- **Negative / Risks**: Runs differ in how much they check, so a defect that an independent review would find can land
  when the Host judges the review unnecessary.
- **Negative / Risks**: Git does not record who wrote a path, so an unreported write into another task's file stays
  undetected.
- **Follow-up**: When the same loss recurs across runs, propose a limit that names it.

## 6. Confirmation

`packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py` pins the limits, the Host's freedom
and the absence of the retired requirements. `packages/devkit-development/tests/integration/features/boundary/` checks
the two commands. Review only: whether an agent chooses well.
