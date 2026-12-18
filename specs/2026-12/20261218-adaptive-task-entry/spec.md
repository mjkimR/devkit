---
id: SPEC-adaptive-task-entry
title: Run an explicit adaptive task in an SDD project
summary: Let users start, resume and finish one adaptive task while the project continues to default to SDD. Keep project checks and existing SDD obligations intact.
status: planned
created: 2026-12-18
depends_on:
  - SPEC-task-approach-policy
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-adaptive-task-entry] Run an explicit adaptive task in an SDD project

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-task-entry on 2026-12-18.
- **Preserved Materials**: `docs/materials/2026-12/20261218-adaptive-task-entry`
- Target Docs Blueprint: `PROP-adaptive-task-entry-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

An SDD team wants to try `/adaptive-dev Cut test time in half without losing coverage` while a separate
feature follows SDD. The adaptive entry currently stops and points to the shared setting when it sees SDD
(`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md:10-14`).

If the entry uses the task choice from `SPEC-task-approach-policy`, the team can deliver the improvement
under adaptive development without changing how anyone starts or completes unrelated work.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Run an explicit adaptive task in an SDD project so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Which entry applies?** Establish whether the user starts a separate request or continues a live
  goal. A follow-up, retry, assignment or resumed batch belongs to its original task even before a
  Unit exists. Resolve ambiguity with the smallest question about the intended request before acting.
- **Which facts can a returning Host use?** Match the project, request, live status and working tree
  against an attributable handoff or current work record. Compare Git, boundaries and current context
  before relying on a checkpoint. A file, branch, assignment ID or default alone proves no match.

See [entry evidence and options](../../../docs/materials/2026-12/20261218-adaptive-task-entry/entry.md).

### 3. Proposed Design & Impact

#### Planning decisions

1. **Select once.** With the adaptive entry available, the intake Host assigns one fresh nonsecret
   task ID. Run `uv run devkit config task-approach` before product actions. Supply `mode=new` and
   `entry=/adaptive-dev` for an explicit new request. Omit the entry on ordinary intake. If routing
   has already obtained a result, carry it forward. Use the returned `task` for workflow selection
   and keep `project` for inspection. Ordinary SDD work stays with SDD.
2. **Retain one choice.** Keep the first result before dispatch. Pass its exact `task_id`, `approach`
   and `origin` with the goal, project and source identity to each role and in resume instructions.
   Keep assignment and boundary IDs separate. The Host validates continuations in their checkout
   with `mode=continue`, the expected ID, independently established active state and all attributable
   task objects. Never send an entry on continuation. Invoking the skill to resume routes to this
   check. Refuse an attempt to convert an SDD request even if it has no Unit. A role with missing
   or inconsistent evidence returns to the Host before acting.
3. **Resume safely.** At existing checkpoints carry the unfinished task reference with its goal and
   working source in the Host's In flight notes. Use ordinary prose within the current headings.
   Preserve the batch sequence pointer and unrelated facts. Before updating shared context, coordinate
   a single writer and recheck the current version. Stop on competing ownership or mismatched work.
   On return check `devkit adaptive context check`, `devkit adaptive boundary list`, actual worktrees,
   dirty paths and Git landing state. Match assignment IDs to the live request before treating roles
   as interrupted. Leave foreign or unattributed boundaries and worktrees untouched. Treat interrupted
   roles and stale facts as unverified. Recover a missing contemporary reference with its original origin. For live work predating task selection
   follow the [legacy evidence rules](../../../docs/development/reference/distribution.md#task-approach).
   Revalidate affected checks after source drift. Neither scratch notes nor a stale checkpoint establish
   liveness.
4. **Stop before effects.** Report configuration errors first, including forbidden local overrides.
   Distinguish malformed input and unresolved continuity from a valid SDD choice. Preserve product
   files, context, configuration, history and branches. Offer recovery of the original evidence,
   the matching workflow when known or a clearly separate new request. Never retry as fresh intake
   to escape a conflict. Missing adaptive assets require separate setup before work.
5. **Finish the selected task.** Keep extension routes, boundaries, task and batch checks, on-demand
   gates, independent review, document checks and authorized landing with fresh final verification.
   For a delegated outcome continue useful authorized attempts against the original goal and report
   representative evidence and gaps. A pause, batch landing or failed final check leaves the task
   resumable. Keep its reference through repair even when the last sequence pointer drops. Retire
   the ID on completion. A surviving checkpoint cannot reactivate it.

**Scope Excluded**. No project migration, implicit installation, SDD handoff, baseline adoption,
history conversion, registry, new feature edge or changes to the resolver, SDD router, task parallelism
or trial policy. Keep `devkit-adaptive` independently installable. The SDD router and shared agent
guidance are separate work. Reconcile overlapping adaptive sources against the Development head.

### 4. Lifecycle & Retirement Criteria

- **Entry**. Exercise projected guidance and the installed wheel without `devkit-spec`. Test unset,
  explicit SDD and adaptive defaults, both explicit and ordinary intake. Assert exact task origins,
  unchanged configuration bytes and the next ordinary request's default.
- **Continuity**. Walk through the example with a delegated experiment and a pause. Compare identical
  workloads, coverage and timing variation with the change disabled and enabled on the same machine.
  Resume in a fresh process after another commit and a valid default change. Trace the same task
  across assignments and batches. Record actual source, checks, review, approved landing, final
  failure and repair, representative use and remaining gaps. Distinguish simulated Host decisions
  from executed checks. Verify a completed ID cannot resume.
- **Coexistence**. In a dual installation retain a concurrent SDD task and verify its approvals and
  bound artifact checks still apply. The adaptive task creates no Unit, approval or envelope.
  Verify ordinary project and document failures still prevent a green result.
- **Refusal**. Exercise SDD continuation, repeated selector, wrong project or worktree, conflicting
  origins, unknown state, missing evidence, foreign assignment records,
  competing context writes and invalid policy. Compare
  file bytes, index and refs before and after refusal. Check recovery of attributable legacy work.

