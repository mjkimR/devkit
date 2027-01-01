---
id: PROP-adaptive-workspace-defaults
title: Record long-running Adaptive work by default
summary: Give long-running Adaptive tasks a durable workspace by default so another Host can recover decisions, progress and verification without the original chat.
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-31
target_area: behavior/capabilities/delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - docs/behavior/capabilities/delivery/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - packages/devkit-development/tests/
  excludes:
    - docs/direction/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-adaptive-workspace-defaults] Record long-running Adaptive work by default

**Purpose.** A user leading a large Adaptive task should be able to find the plan, decisions and verification in Git without asking the Host to reconstruct them mid-project. Assumed: a replacement Host should know what to do next without the original chat. Assumed: a folder of stale templates would miss the point.

## 1. Background & Hypothesis

In the reported game-production upgrade, several leads were already producing research, tools and specialist roles when the user asked where the plan and decision history lived. The user had to request a recorded workspace after development started. This is one observed discoverability problem. The frequency of lost work is unknown.

Immediate work may skip a workspace (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/SKILL.md:20-25`). `CAP-DLV-adaptive-development#lightweight-workspace` covers queued pickup. `CAP-DLV-adaptive-development#choice-retention` allows existing notes. The sequence pointer in `CAP-DLV-adaptive-development#sequence-pointer` serves the current handoff and expires at the end of the sequence.

Hypothesis: choosing a durable home when work first needs coordination will let a fresh Host recover the next step, the reason for a disputed choice and the outstanding checks, while keeping a one-step fix cheap.

## 2. Technical Spike Questions

- Can a fresh Host recover those three facts from one compact anchor and links as reliably as from separate files? Compare both on the same partially verified task and count facts that require the original chat or duplicate edits.
- How should a Host distinguish an existing standalone workspace for this request from an unrelated workspace with the same slug? Exercise a retry, a conflicting owner and a restart before the first commit against `INV-request-ownership`.

## 3. Proposed Design & Impact

### Choose a durable home when the need first appears

At intake and when scope changes, prefer a recorded workspace for immediate work with any of these signals:

- The user requests leads coordinating independent workstreams.
- Delivery spans dependent batches, a planned handoff or multiple sessions.
- Research, experiments or competing designs produce evidence that later implementation or acceptance will depend on.

Use an explicit user request for a recorded workspace immediately within write authority. For a short, self-contained action or a project with an equivalent maintained record, retain the lightweight path and identify the existing record when relevant. Keep read-only requests read-only. Avoid thresholds based on elapsed time, agent count or tokens.

This is a recommended default under `ADR-adaptive-host-discretion` and `CAP-DLV-adaptive-development#host-discretion` (Adaptive scope). Making every delegation create a workspace would need a separate owner decision. Do not change the development approach, introduce an SDD gate or require a dedicated worktree.

### Start or promote in place

The Host checks the current owner, active task evidence and existing paths before writing. Reuse a matching workspace. For unrelated or uncertain ownership, preserve both sources and resolve the conflict before writing there. Follow the existing pickup and publication procedure for queued work. Do not invent a queued predecessor or pickup record for immediate work.

For standalone work, create `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md` using the Adaptive template. Keep the original task ID, origin, scope, active assignments and verified evidence. When work grows mid-session, capture earlier decisions from available sources and mark unknowns explicitly. Do not restart intake or interrupt independent work. Tell the user the location and Git state.

### Maintain the record where decisions happen

Use the anchor as an index. For a large effort, the following four files are the suggested layout. A compact workspace may use sections or link existing authoritative documents instead. Give each fact one owner.

| Record | What the Host maintains | Update trigger |
| --- | --- | --- |
| `roadmap.md` | Observable outcome, dependencies, completed and remaining steps, next action | Scope change or batch boundary |
| `decisions.md` | Decision tree linking alternatives, reasons, evidence, decision maker, assumptions and reopening conditions | Consequential choice, reversal or invalidated premise |
| `architecture.md` | Responsibilities, interfaces, ownership and links to maintained project designs | A boundary or cross-team contract changes |
| `validation-matrix.md` | Case, expected signal, source revision, command or interaction, observed outcome, limits and verification gaps | A check runs or a changed input invalidates evidence |

The Host integrates returns using one writer per file. Keep lasting project decisions and current architecture with their existing document owners. Keep the active sequence pointer and recovery facts in `.devkit/adaptive-dev.md`, with a verified link to the workspace. Preserve the existing checkpoint timing and source-commit ordering. Use the project's authorized Git workflow, verify tracking and report uncommitted work accurately. Keep ignored scratch notes out of the recovery chain. Creating a workspace grants no new publishing authority.

## Acceptance Criteria

### [AC-01] Record a coordinated task from the outset

Given an authorized multi-lead effort with a shared decision and staged verification, a fresh reader can locate the recorded outcome, decision branches and pending checks from the checkpoint. A small one-step correction can finish without a new directory.

### [AC-02] Promote a live task safely

Start with a local fix, then expand it into two dependent batches. Capture earlier evidence once under the same task identity. Repeat the promotion and verify one workspace, intact local edits and no synthetic pickup. A conflicting workspace stays unchanged.

### [AC-03] Resume after a change in evidence

Record one passing check, one failed check and one unrun check. Change a premise that affects only the first. A fresh Host without chat history identifies the affected decision, the stale result, the unresolved failure, the unrun check and the next action. Verify links and Git tracking from a fresh checkout after authorized commits.

### [AC-04] Respect existing authority

A queued request still follows its existing ownership transition. A read-only request creates no files. An ignored destination or unavailable commit authority is reported explicitly without claiming durable recovery.

## 4. Lifecycle & Retirement Criteria

During Planning, compare the proposed default with the current optional path on the scenarios above. Retain the smallest guidance that supports recovery. Check the Adaptive skill, checkpoint and sequence guidance against `CAP-DLV-adaptive-development` and `INV-request-ownership`. Include representative workflow tests. A new CLI, mandatory four-file schema and migration of past tasks are outside this proposal.
