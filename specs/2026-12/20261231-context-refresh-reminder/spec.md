---
id: SPEC-context-refresh-reminder
title: Remind agents to refresh their context after compaction
summary: Offer an optional reminder to recover assigned work when a host reports compaction.
status: in-progress
created: 2026-12-31
depends_on:
  - SPEC-agent-working-context
related_capabilities: [CAP-HOST-lifecycle-observation, CAP-DIST-content-packages, CAP-DIST-working-context, CAP-HARN-agent-guidance]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-context-refresh-reminder] Remind agents to refresh their context after compaction

## 1. Problem Statement & Motivation

**Purpose.** After compaction, an agent with assigned work gets a timely reminder to refresh its own
context. The reminder should work without exposing task notes or making recovery depend on hooks.

### 1. Background & Hypothesis

An agent can forget both the assignment and the command that helps recover it. The current
development constitution explains manual recovery when reloaded. A short cue immediately
after compaction can surface that step before the next action.

## 2. User Stories

- **US-1**. As a project owner I can opt into a short local Codex reminder and remove it without disturbing other hooks.
- **US-2**. As an agent I can recover after compaction even when I remember no assignment or receive no signal.

## 3. Non-Goals

**Scope Excluded**. No note injection, assignment lookup by hooks, automatic writes, targeting by identity,
child forwarding, runtime control, new host adapter or change to read or write permissions.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Select and remove the reminder

- Given a clean project or one using development:all
- When the owner selects context-reminder and syncs for Codex
- Then exactly one owned group appears and removing the selection leaves zero.

In a project with Codex selected, compare default sync and an existing `development:all`
installation with explicit opt-in. Only opt-in adds one owned matcher group.
In a second clean checkout, sync the committed selection and receipt. Verify that the
registration is available without inheriting any host trust or permission grant.
Check dry-run, repeat sync, deselection and removal with foreign groups present. Preserve
unrelated entries, permission settings and trust. Exercise a dist-only installation and an
unsupported agent. Keep existing deployment and failure handling in
`CAP-HOST-lifecycle-observation` §§2–5 and `global/intent/standalone-distribution`, Priority.

### [AC-02] Deliver only a cue

- Given a trusted, enabled local Codex root with a single installed reminder
- When Codex sends SessionStart with source compact
- Then the handler returns fixed additional context and the next model request includes that cue.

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

- Given a permitted reader after context loss, with or without a cue
- When it reloads development guidance
- Then it tries bare refresh before work and takes zero task actions without independent confirmation.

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

## 5. Privacy and evidence

Keep the native response constant across task, project and caller. Exercise both the hook and manual paths.
The [Planning trial](../../../docs/reference/materials/2026-12/20261231-context-refresh-reminder/compact-delivery.md)
used a marker. Verify the shipped response separately.
