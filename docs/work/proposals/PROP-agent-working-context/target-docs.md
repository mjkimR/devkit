---
id: PROP-agent-working-context-target
title: Target Living Spec Structure for PROP-agent-working-context
status: draft
proposal: PROP-agent-working-context
created_at: 2026-12-31
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-working-context.md
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
  - file: docs/system/architecture/ARCH-05-1-containers.md
  - file: docs/system/architecture/ARCH-05-2-components.md
  - file: docs/system/architecture/ARCH-05-3-command-plugins.md
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
  - file: docs/system/designs/distribution/DESIGN-working-context/design.md
  - file: docs/reference/development/reference/distribution.md
---

# Working context blueprint

## 1. Capability drafts

### CAP-DIST-working-context (new, distribution)

Own the interface and behavior of optional local notes. Keep task resolution with
`CAP-DIST-sync-and-transactions`, guidance loading with `CAP-DIST-context-and-playbooks` and
published ownership with `INV-request-ownership`.

1. **Optional notes**: Without working notes, agents MUST retain the existing paths to verify, hand off and complete work.
2. **Binding**: WHEN the authorized Host explicitly binds an assignment with verified active task evidence, the command MUST issue a unique generation scoped to repository, worktree, task, assignment, role and caller.
3. **No authority**: A note MUST NOT establish task selection, active ownership, approval, completion or permission.
4. **Private refresh**: WHEN a unique current binding is verified, refresh MUST return only that caller's applicable brief, constraints, corrections, pending work, next action and revision, with evidence links on request.
5. **Independent proof**: WHERE the caller omits explicit confirmation, refresh MUST require the independently delivered current assignment generation and a matching distinct native caller in the bound project and checkout.
6. **Ambiguous lookup**: IF any required evidence is missing, stale, conflicting or ambiguous, THEN refresh MUST withhold all private data and direct the caller to obtain an independently confirmed brief.
7. **Read only**: Context loading and refresh MUST leave bindings, notes, task selection and workflow state unchanged.
8. **Scoped update**: WHEN checkpointing, the command MUST accept only the current writer's permitted fields at the observed generation and revision.
9. **Correction**: WHEN a caller records a replacement instruction, the checkpoint MUST replace the affected next step with the new instruction's verification step in the same update.
10. **Concurrent saves**: The store MUST apply each change atomically without losing a successful update to another assignment.
11. **Retirement**: WHEN a binding is retired or replaced, the store MUST invalidate the prior generation for every later read and update, including after name reuse.
12. **No resurrection**: A checkpoint MUST NOT create or rebind a missing assignment.
13. **Local data**: The store MUST keep notes local to the repository and outside tracked files, sync, boundary records and project handoffs.
14. **Data minimization**: Agents MUST exclude secrets, personal data and transcripts from note inputs.
15. **Unsafe storage**: IF storage is unsafe, inaccessible, malformed or unsupported, THEN the command MUST refuse the operation without exposing or overwriting the stored content.
16. **Recovery preview**: WHEN the authorized Host independently verifies the active task, ownership, assignment and former actor's stop for replacement or retirement, the preview MUST return only the matching generation and revision without requiring a previous receipt.
17. **Conditional mutation**: IF either observed value has changed, THEN the store MUST refuse replacement or retirement without changing the current record.

#### Proposed interface

Use the existing devkit CLI boundary with `--format text|json`, one result per sentinel or one JSON
object, stable codes and actionable advisories. Pass structured inputs as one UTF-8 JSON object on
stdin, never raw notes in arguments or diagnostics.

| Entry under `uv run devkit context` | Input and result |
| --- | --- |
| `bind` | After caller identification, Host-confirmed continuation, project, request reference, worktree, caller, role, assignment key, name, scope, completion condition, brief. Return a scoped receipt and initial revision. Refuse an existing slot. |
| `bind --replace [--preview]` | Independently verified Host, continuation, request, worktree, exact assignment and confirmed former actor and stop. Preview reads only the matching generation and revision. Apply additionally requires that pair and the new caller and approved scope. Recheck under lock before rotating the generation. |
| `refresh [--confirm] [--evidence]` | Native proof or a fresh confirmation with original continuation, live request, checkout, observed distinct caller, current assignment, role and scope from the handoff. Explicit confirmation needs no cached receipt. Return the caller view, observed generation and revision. Include links only with `--evidence`. |
| `checkpoint` | Current proof, expected generation and revision, scoped progress, instruction and rationale, pending questions, next step or evidence links. Return the new revision. |
| `retire [--preview]` | Same Host-only verification and version preview as replacement. After preserving handoff facts, require the observed generation and revision under lock to remove only that note. |

Success exits 0. Missing or ambiguous proof gives `CONTEXT_UNVERIFIED`, obsolete mutations give
`CONTEXT_STALE`, and unavailable storage gives `CONTEXT_UNAVAILABLE` (exit 2). Keep existing argument,
lock, unsafe-path and continuation errors. Never echo a private candidate or input payload.
Document nonsecret receipt and field syntax, recovery examples and codes in the distribution reference.
Test text, JSON and errors against `ARCH-08-1-agent-output`, `CAP-CLI-agent-cli-toolkit` and
`CAP-ADV-agent-advisory-protocol`.

### `CAP-HARN-agent-guidance` (additions)

1. **Working context discovery**: WHERE notes are in use, development guidance MUST show assigned agents how to refresh or obtain a current brief after context loss before acting.
2. **Manual progress**: The guidance MUST leave checkpointing optional and explicit within existing role permissions.
3. **Interrupted recovery**: WHEN resuming interrupted work, the Host MUST reconcile surviving hints with original evidence, live ownership, Git, files and applicable workflow records before repeating a consequential action.
4. **Durable handoff**: WHEN handing off unfinished work, the responsible agent MUST preserve the needed facts and source links in the existing authorized handoff independently of local notes.

Keep Adaptive sequence notes entirely under `CAP-DLV-adaptive-development#host-scratchpad`.
Leave all existing record triggers, ownership, checks, role boundaries and discretion intact.
The brief-only designer receives no context. A reader with no applicable grant uses the brief alone.

## 2. Use case

Extend `UC-route-development-intent` with the continuation branch after context loss. A returning Host
or assigned child locates the latest brief before acting. Exercise verified refresh, explicit confirmation,
a missing checkpoint and a project handoff from another checkout. Keep initial routing unchanged.
No human screen changes.

## 3. Architecture and decisions

Update `ARCH-05-1-containers` and `ARCH-05-2-components` for the neutral project responsibility.
Add the lazy built-in `context` to the reserved list of `ARCH-05-3-command-plugins`.
No installed command plugin named `context` appeared in the Planning checkout. Recheck before rollout and document how a conflicting third-party provider must
rename its entry in `guides/MIGRATION.md`. Preserve built-in precedence. No ADR changes or new feature edge.
Existing context loading, transaction journal, host hooks and Adaptive boundary files keep their owners.

## 4. Implementation and checks

Update the distribution command map, project feature and package README. Put the discovery step in the
development bundle source and details in its common guidance, brief and handoff references. Regenerate
selected assets through sync. Keep approach-specific operations out of distribution.
Check installed and standalone CLI behavior, guidance after reload, continued use without notes,
`just test-dist`, affected bundle and workflow tests, real and simulated recovery separately and
the six proposal scenarios. Add no workflow stage or fixed Adaptive process.

## 5. Before and after

Today a fresh agent depends on a handoff or surviving project evidence. With notes enabled, a verified
caller can also read its latest private next action. Durable recovery and authority keep the same sources.

## 6. Formal responsibilities

| Responsibility | Owner and change | Source and verification |
| --- | --- | --- |
| Domain | Extend `DOMAIN-delivery-relationships` to distinguish original task, assignment, caller, binding lifetime and Unit from a note revision. | Compare the task resolver result and command receipt in a worked example with two children and one replacement. |
| Design | Create DESIGN-working-context in distribution. Own the datasheet for nonsecret file keys, UTF-8 JSON fields, generations, revisions, private paths, validation, lock order and atomic replacement. | Trace bind, refresh, save and retirement against the project use cases. Recheck linked-worktree examples after format or permission changes. |
| Operations | No separate routing document. Each refusal in this single command family already points directly to one recovery action. | Check the command's advisory for each refusal against the CLI reference. The workflow and Adaptive guidance still own restart and verification. |
