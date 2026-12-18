---
id: SPEC-sdd-task-entry
title: Run an explicit SDD task in an Adaptive project
summary: Let /spec start one SDD task under an adaptive-dev project default. Apply its lifecycle checks and approvals without changing how unrelated work runs.
status: planned
created: 2026-12-18
depends_on:
  - SPEC-task-approach-policy
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-sdd-task-entry] Run an explicit SDD task in an Adaptive project

## 1. Problem Statement & Motivation

Handed off from proposal PROP-sdd-task-entry on 2026-12-18.
- **Preserved Materials**: `docs/materials/2026-12/20261218-sdd-task-entry`
- Target Docs Blueprint: `PROP-sdd-task-entry-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A team exploring ideas with adaptive development may want SDD for one public API change. The SDD
router checks project policy before entry (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja:12`).
The mutation guard reads the project approach from the root
(`packages/devkit-spec/src/devkit_spec/features/policy/services/lifecycle.py:14`).
Changing only the router would leave the first record creation blocked.

Use the task choice from `SPEC-task-approach-policy` consistently from intake through completion.
This should give the team SDD for the API change while keeping its next ordinary request adaptive.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Run an explicit SDD task in an Adaptive project so that system capabilities are extended.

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

**How does a Host resume without a Unit?** Keep the first task result in the conversation and
handoff, including a session with no files. Recover that result before resuming. The proposal,
worktree or project setting alone cannot recover the choice.

**What must be ready?** The supported agent route needs devkit-spec and synchronized spec and docs
assets. Check the selected workflow and relevant roles, templates and commands before use.
Integration needs no provider selection under `ADR-post-merge-verification`.
The [evidence and option comparison](../../../docs/materials/2026-12/20261218-sdd-task-entry/20261218-sdd-task-entry-evidence.md) trace these answers.

### 3. Proposed Design & Impact

#### Planning decisions

1. Resolve once per new request. Inspect configuration, distinguish a user entry from automatic
   skill routing, assign a fresh nonsecret task ID and run `devkit config task-approach` with
   `mode=new`. Only an explicit new `/spec` supplies that selector. Ordinary intake omits
   `entry`. Honor the returned approach even when the project default differs. Keep
   `devkit-adaptive` separate and leave the reverse entry to `SPEC-adaptive-task-entry`.
2. Before dispatch, retain the exact task object with the project, original request and live
   work identity. Include it in Host resume notes and applicable worker and Git operator payloads.
   Include the Unit and worktree when assigned. On follow-up, retry, depth raise, Planning,
   handoff, resumption and final checks, match the intended task and work independently, then
   continue with all attributable references and no selector. Preserve the ID across the
   proposal-to-spec rename. A selector on live work cannot switch or restart it. Stop on
   ambiguity and recover the original evidence. Use legacy origins only for pre-selection
   work per `SPEC-task-approach-policy`. Retire the reference at completion.
3. Pass a single optional `--task-context JSON` to `devkit spec policy` and the guarded commands
   below. It carries the shared continuation request, for example
   `{"mode":"continue","task_id":"api7","state":"active","evidence":[{"task_id":"api7","approach":"sdd","origin":"/spec"}]}`.
   Offer a corresponding keyword input on public operations. Use the existing policy feature
   and `ResolveTaskApproach`. Preserve raw JSON through duplicate-key validation. Reject intake
   mode here. Keep the project result separate from the verified task. Carry the request through
   nested calls and validate against each participating checkout before its first effect.
   An omitted argument retains legacy project behavior. Hosts must supply context for identified
   work even on an SDD default. The resolver cannot detect an omitted identity or a caller
   misattributing an internally consistent reference.
4. Apply this guard to spec creation, proposal scaffold and extension, PADR creation, direct
   acceptance including eligibility preview, Planning acceptance and handoff with or without
   worktree creation. Check outer and inner operations, including the acceptance callback and
   chained handoff. Validate known prerequisites for the requested effects before starting.
   Retain existing gate authority, stale checks, transaction ordering and partial-effect recovery
   for later failures. At other SDD actions, including workflow records and Git operations,
   the Host checks continuation before dispatch. After Planning acceptance, recover and
   revalidate the same task evidence before using the emitted fresh-process handoff command. Generic commands retain their own contracts.
5. Preserve ownership checks on existing SDD records. In adaptive-default snapshots recognize a
   validated handoff as continuity of ownership, including during a staged handoff commit and
   later branch comparison. Require the accepted source, a unique newly added same-slug SDD
   spec in the matching namespace, matching task kind and carried acceptance decision.
   Check each removed anchor independently. Unrelated loss or a binding stripped in place
   still fails. No selection alone excuses deletion.
   For an authorized exit without handoff, use the existing Backlog decision commit.
   Bind each disposition to the exact proposal and operation as described in the blueprint.
   A staged check precedes the commit message, so supply the same declaration to that
   invocation. Check the actual deletion commit in branch history, including when the range
   begins before acceptance. The Host verifies authority before declaring any disposition.
6. When SDD is unavailable, name the missing package, selection, sync or operation-specific
   prerequisite and its corrective action. Stop before the affected operation. Retry only after
   authorized repair. Never install, select, migrate or enter `sdd-baseline` automatically.
   A missing spec skill cannot diagnose itself. Document the entry prerequisites for callers
   and test a missing skill from the invoking Host.

**Scope excluded.** No shared resolver or configuration changes, new feature edge, task ledger,
environment override, history conversion, implicit approval, provider switch or Adaptive package
change. Regenerate affected projections through sync in Development. Keep `dev_effort: high`
because installed CLI and guidance contracts change.

### 4. Lifecycle & Retirement Criteria

- **Entry.** Compare explicit and ordinary intake under unset, SDD and Adaptive defaults.
  Render the pointer and skill guidance. Check discovery and classification once per eligible
  intake, no implicit entry from assets, existing records or orientation, and no SDD side
  effects on concurrent Adaptive work or the next ordinary request.
- **Continuity.** Run a record-free session, direct spec creation, and a proposal through
  Planning, acceptance, handoff, resumed Development and completion in separate processes.
  Execute the emitted handoff continuation after final checks, including after a default
  change. Compare stage, review, project and document checks, gate outcomes under `ask` and `auto`,
  and final verification with SDD-default controls. Include a valid mid-task default change.
- **Refusal.** Exercise every guarded library and CLI path with omitted context on Adaptive,
  explicit Adaptive evidence on SDD, invalid policy, malformed, inactive, conflicting and
  switched continuations. Simulate missing assets and stale work. Compare bytes, index, refs,
  worktrees, scope records and gate history before and after preflight refusal.
- **Retention.** Test handoff with real staged and branch snapshots. Remove or alter each
  required successor fact and an unrelated anchor in turn. Exercise rejection, decomposition,
  reclassification, authorized draft deletion, supersession and abandonment with and without
  matching retirement evidence. Include a missing feedback move and unrelated deletion. Check retained history validation,
  generic inspection and independent checks. Confirm the task itself changes no project
  settings, selections or Adaptive history.

