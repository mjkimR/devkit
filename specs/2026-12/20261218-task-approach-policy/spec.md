---
id: SPEC-task-approach-policy
title: Resolve one development approach per task
summary: Keep the shared development approach as the default and let a new task choose explicitly. Give agents and commands the same answer across delegation, concurrent work and resumption.
status: planned
created: 2026-12-18
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-task-approach-policy] Resolve one development approach per task

## 1. Problem Statement & Motivation

Handed off from proposal PROP-task-approach-policy on 2026-12-18.
- **Preserved Materials**: `docs/materials/2026-12/20261218-task-approach-policy`
- Target Docs Blueprint: `PROP-task-approach-policy-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

Two contributors share an SDD checkout. One wants an adaptive experiment while the other continues an SDD
change. Editing the shared setting would change what unrelated work inherits. A separate task result lets
both contributors keep their original choices across handoffs, even if the project default changes.

A task here is one user request through completion. It includes follow-ups, retries, delegated work and
transitions between Planning and Development. An individual checklist item or batch does not start a task.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Resolve one development approach per task so that system capabilities are extended.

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

| Question | Planning conclusion |
| --- | --- |
| What identifies work before a Unit exists? | A unique identifier the Host assigns once to the request and carries with the result. No branch, path, latest context or selected package identifies a task. |
| What survives an upgrade or interruption? | Recover a matching active task and its original choice. For pre-selection work, use conclusive historical evidence. If either fact is missing, report what must be recovered. |
| How can inspection remain compatible? | Add a separate JSON command and typed use case. Existing config readers, snapshot parsing and `devkit config show` retain their contracts. |

The worker comparison and inbound references are in `docs/materials/2026-12/20261218-task-approach-policy/20261218-task-approach-policy-evidence.md`.
The brief-only alternatives are in `docs/materials/2026-12/20261218-task-approach-policy/20261218-task-approach-policy-moonshot.md`.

### 3. Proposed Design & Impact

#### Planning decisions

Choose portable task evidence under `ADR-task-approach`. A flag alone would leave each consumer to decide
what omission means. A registry tied to SDD creation misses session-only work. Explicit propagation meets the
requirement for one answer before any workflow records exist. Use the project feature in devkit-dist and
its existing distribution CLI adapter. Add no dependency edge.

| Request | Outcome after validating checkout configuration |
| --- | --- |
| New, ordinary | Capture the project value and its source at intake. |
| New, explicit | Capture `sdd` for `/spec` or `adaptive-dev` for `/adaptive-dev`, even when equal to the default. |
| Continue, delegate, inspect or resume | Validate the evidence against the independently identified live task. Return the original choice and origin alongside the current checkout default and source. |
| Invalid or conflicting continuation | Refuse before dependent actions. Recover the correct task and original evidence, or start a distinct request with a fresh ID. |
| Unrelated work | Start from the current project default or its own explicit entry. Never inherit the preceding task. |

The Host is the single intake authority. It assigns a fresh nonsecret ID, retains the first successful result
before dispatch, and uses continuation for every subsequent call. A lost response before any result was
retained or used can be retried as intake. Concurrent independent intake for the same request is unsupported.
The caller carries the returned task object unchanged in its active session, delegated payloads and existing
resume instructions. Before a fresh resume it checks the project, request and active status against the
current handoff or work record independently of the object. A session without a Unit can pass a resume
instruction containing the object and task identity. Completion retires the ID. A new request never reuses it.

For ongoing work from before task selection, the caller can establish identity from an identified live Unit,
handoff or user-confirmed session. Assign a stable ID once if needed. The caller may supply the historical
approach established by matching records or user confirmation of what was already underway. Preserve the
recovered result for later calls. Missing records alone cannot establish adaptive development. A conflict
requires correcting attribution before retrying. A lost contemporary reference requires restoring its original
fields, including origin. Do not relabel it as legacy work.

The resolver checks supplied facts. It cannot authenticate the caller, detect an omitted conflicting record
or discover completion if the caller falsely asserts live work. The workflows own evidence collection and
the point at which work completes. `PROP-sdd-task-entry` and `PROP-adaptive-task-entry` own entry,
availability checks, storage in their existing handoffs and lifecycle consumption. Until each adopts this
result, its current guards remain in force. No package activation, baseline adoption, policy migration,
automatic routing, mixed lifecycle, approval, publication authority or new task history follows from resolution.

### 4. Lifecycle & Retirement Criteria

Verify the following with dist alone through the library and fresh CLI processes. Keep high Development
effort because external callers will consume the request and result.

| ID | Setup and action | Observable result |
| --- | --- | --- |
| A1 | Cross unset, shared SDD and shared adaptive defaults with ordinary and both explicit entries. | All nine combinations report the correct project source and task origin, including same-value explicit selection. |
| A2 | Interleave opposite tasks, delegate one into another worktree, change the valid default and resume both from saved results without Units. | Both task objects remain identical. The displayed project value follows each checkout. A third ordinary intake sees the current default. |
| A3 | Retry a continuation with no evidence, mismatched ID, divergent origins, conflicting approaches, inactive work or a selector repeating or opposing the original entry. | Each fails without a choice or write. Supplying the matching active evidence succeeds. |
| A4 | Resume legacy SDD and adaptive work with attributable evidence, then try ambiguous and absent evidence. | Only conclusive cases resolve. Follow-up retains recovered provenance. No configuration migration occurs. |
| A5 | Submit invalid shared configuration and a forbidden local table even with explicit or retained choice. Compare project inspection, snapshot validation and file bytes before and after every call. | Existing error codes take precedence. Shared and local bytes and project-only inspection semantics remain unchanged. |
| A6 | Compare malformed input, duplicate fields and incompatible origin/value pairs through the CLI and library. | Refuse invalid data deterministically. Verify the one-object advisory contract and no new files in the fixture. |

Review the diff against the retained-base, independent check and historical Unit consumers in the evidence
inventory. They receive no new authority or implicit input. Retire through the proposal lifecycle.

