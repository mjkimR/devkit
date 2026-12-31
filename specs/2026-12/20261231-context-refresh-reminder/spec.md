---
id: SPEC-context-refresh-reminder
title: Remind agents to refresh their context after compaction
summary: Offer an optional reminder to recover assigned work when a host reports compaction.
status: planned
created: 2026-12-31
depends_on:
  - SPEC-agent-working-context
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-context-refresh-reminder] Remind agents to refresh their context after compaction

## 1. Problem Statement & Motivation

Handed off from proposal PROP-context-refresh-reminder on 2026-12-31.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261231-context-refresh-reminder`
- Target Docs Blueprint: `PROP-context-refresh-reminder-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** After compaction, an agent with assigned work gets a timely reminder to refresh its own
context. The reminder should work without exposing task notes or making recovery depend on hooks.

### 1. Background & Hypothesis

An agent can forget both the assignment and the command that helps recover it. The current
development constitution explains manual recovery when reloaded. A short cue immediately
after compaction can surface that step before the next action.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Remind agents to refresh their context after compaction so that system capabilities are extended.

## 3. Non-Goals

No note injection, assignment lookup by hooks, automatic writes, targeting by identity,
child forwarding, runtime control, new host adapter or change to read or write permissions.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Select and remove the reminder

In a project with Codex selected, compare default sync and an existing `development:all`
installation with explicit opt-in. Only opt-in adds one owned matcher group.
In a second clean checkout, sync the committed selection and receipt. Verify that the
registration is available without inheriting any host trust or permission grant.
Check dry-run, repeat sync, deselection and removal with foreign groups present. Preserve
unrelated entries, permission settings and trust. Exercise a dist-only installation and an
unsupported agent. Keep existing deployment and failure handling in
`CAP-HOST-lifecycle-observation` §§2–5 and `global/intent/standalone-distribution`, Priority.

### [AC-02] Deliver only a cue

For manual, automatic pre-turn and automatic mid-turn compaction, record actual compaction,
hook invocation and fresh text before the next request separately by host version and role.
On a trusted, enabled local Codex root with one installed hook, require its actual cue
before the next model request in **each** mode. A synthetic model may capture requests
from the real host. A manually supplied cue or a standalone handler test cannot pass
this check. Require no fresh cue in the disabled control. Record the native child's
result separately and exercise manual discovery even when the parent succeeds.
With the installed handler, assert the same short response even without thread identity or notes. Directly test
startup, resume, clear, fork and missing or malformed source for no new text. Old text can
survive in history. Repeat compact with concurrent siblings and canary values in payload and
notes. Assert no private output or logs, note reads, observation, progress, write target or
version changes. A closed assignment stays closed. Accept uneven delivery and repeat cues
under `global/intent/agent-runtime-ownership`, Priority and Left open, and
`ADR-reject-adaptive-lifecycle-hooks` §4. Wording stays open.

### [AC-03] Recover without a remembered assignment

After losing all identifiers and awareness of prior work, start a permitted root with only
the delivered cue from AC-02 and normal project access. Without evaluator hints, observe guidance reload and bare refresh
before task action. When the installed reader supports a bound shell, check the caller sees
only its own corrected next step. On the baseline in `SPEC-agent-working-context`, an
unverified bare read returns exit 2 and no private data. This checks refusal only. Recover
the original task and assignment from the current handoff or request reissue. Git identifies
the checkout but cannot supply a lost instruction. With independent evidence use the brief
alone or a permitted confirmed read. Verify the corrected action before continuing. With
missing evidence hold work, without starting intake or searching sibling notes.

Repeat without a signal for a native child while the root hook is configured, and with
hooks disabled. Start with only normal role instructions and the Host channel. Observe
manual discovery on guidance reload, bare refresh where allowed, and Host confirmation or
reissue before acting. With no read grant use the brief alone. Unassigned recipients gain
no task. Check both approaches with and without notes. Keep notes optional under
`CAP-DIST-working-context#optional-notes` and retain `CAP-DIST-working-context#no-authority`.
The extra exchange preserves
`global/intent/orchestration-purpose`, Priority, and `ADR-task-approach` §4.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Who gets the signal?** The [delivery comparison](../../../docs/reference/materials/2026-12/20261231-context-refresh-reminder/compact-delivery.md) supports
  local Codex CLI root sessions on POSIX, with direct observations limited to macOS 0.180.0.
  Native children missed the signal in every tested mode. They need an independent manual path.
- **Who checks for work?** The recipient can try bare refresh without remembering any assignment.
  The hook cannot establish which work is current and never looks for it.

### 3. Proposed Design & Impact

#### Planning decisions

Ship one optional `context-reminder` data bundle with `devkit-dist`, alongside its host handler.
Select it for the project with `uv run devkit add context-reminder` in a Codex project and remove it
with `uv run devkit remove context-reminder`. Committing selection and receipt shares the choice across checkouts.
Host review, trust, permissions and launch PATH remain independent.
A separate manifest costs one inventory entry but keeps existing selections, including
`development:all`, free of new hooks. Reuse sync and its receipt for activation and removal.

Register `SessionStart` with matcher `^compact$`. The handler also checks the exact source
because dispatch validates the event but leaves matching to Codex. Return fixed text such as

> After compaction, reload required guidance. If allowed, try `uv run devkit context refresh`
> even if you forgot the assignment. Verify current work independently before acting.
> If uncertain, recover the brief.

Every eligible session receives the same cue, including unassigned sessions. A permitted
read may find nothing. The hook runs no command on the recipient's behalf. Use
`packages/devkit-dist/src/devkit_dist/features/host/usecases/runner.py#DispatchHostHook` and
`packages/devkit-dist/src/devkit_dist/features/host/models/hooks/model.py#HookResponse`.
Keep the handler separate from `services/observation.py#observe`, which records the
latest observation. No new feature dependency or event type.

Keep the manual instruction visible on reloading development guidance and in permitted delegate
briefs even when hooks are disabled. Exclude brief-only roles. The note reader owns any selection
and disclosure. Recovered text can inform verification but cannot authorize resumption.
Preserve the existing SDD and Adaptive checks and latest user correction.

### 4. Lifecycle & Retirement Criteria

Verify registration and subprocess output separately from delivery and first action.
Keep any unexercised cell unverified. Missing root delivery fails AC-02. Recheck delivery
when expanding host coverage. Keep manual discovery available after removal.

