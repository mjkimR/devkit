---
id: PROP-sdd-task-entry-target
title: Target Living Spec Structure for PROP-sdd-task-entry
status: draft
proposal: PROP-sdd-task-entry
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/usecases/delivery/UC-route-development-intent.md
  - file: docs/development/reference/spec.md
---

# [Blueprint] PROP-sdd-task-entry: Run an explicit SDD task in an Adaptive project

## 1. System Capabilities Plan

### `CAP-HARN-agent-guidance`

Update the guidance block description and Approach-aware SDD entry together. Preserve the single
`spec-pointer` line, including intake discovery, and point ordinary requests to the default.
Make explicit new `/spec`, continuation and independent Adaptive checks clear even when the
skill body is unavailable. Apply `CAP-HARN-agent-guidance#classification` to resolved SDD work.
Preserve its axes, timing, effort and authority. Preserve the instruction precedence, nested-role,
docs and steering obligations of `CAP-HARN-agent-guidance#context-first`.

- **Context for SDD tasks**. Replaces **Context first**. WHILE an SDD task is active, each agent
  MUST load `devkit get-context spec` once per agent context before development work and read
  each applicable instruction before its action.
- **Explicit SDD intake**. WHEN a user starts a new task with `/spec`, the Host MUST resolve
  it under `CAP-DIST-sync-and-transactions#explicit-task-choice` before SDD intake under either
  project default.
- **No implicit selection**. WHEN a new development request has no explicit selector, the Host
  MUST follow `CAP-DIST-sync-and-transactions#new-task-default` even if a skill auto-routes,
  assets are present or a previous task used SDD.
- **SDD continuation**. WHEN delegating, retrying or resuming identified work, the Host MUST
  establish matching active work and verify its original task evidence under
  `CAP-DIST-sync-and-transactions#task-continuity` before proceeding.
- **Unavailable prerequisites**. IF required SDD tooling, assets or operation prerequisites
  are missing, THEN the Host MUST stop before the affected operation with instructions to
  supply them without automatic installation, selection, adoption or fallback.

### `CAP-DLV-project-policy`

Revise Development approach inspection and the text and JSON interfaces. Keep the
`DEVELOPMENT_APPROACH` line and `development` object as project facts. With `--task-context JSON`,
follow that line with `[TASK_APPROACH: task_id=api7 approach=sdd origin=/spec]` and add the
corresponding `task` object to JSON. Leave other policy fields unchanged. Preserve the ban on
direct parsing from `CAP-DLV-project-policy#read-through-the-command` and the stop on policy error.

- **Read policy for the current task**. Replaces **Read through the command**. Agents MUST read
  policy through `devkit spec policy` with the continuation request for identified work.
- **Project inspection compatibility**. WHEN no task context is supplied, `devkit spec policy`
  MUST preserve its project-only text and JSON interfaces.
- **Task policy inspection**. WHEN a valid continuation is supplied, `devkit spec policy` MUST
  report the shared task result separately from the current project value and source.
- **Invalid task policy**. IF project or task resolution fails, THEN policy inspection MUST exit
  2 with the applicable advisory and no policy output.

### `CAP-DLV-delivery-workflows`

Keep the Adaptive development applicability heading for incoming references. Replace the
common-approach condition there with these rules. Retain generic workflows, read-only inspection,
independent checks, bound-artifact checks, scoped cleanup and existing approval requirements.
The guarded operations are spec creation, proposal creation or extension, PADR creation,
proposal acceptance including direct eligibility and Planning acceptance, and handoff.
They include library and CLI forms, direct and composed. Name the shared continuation option
and library input in their interface contracts.

- **SDD task lifecycle**. WHILE the resolved task is SDD, the Host MUST apply its classified
  workflow through completion with all applicable checks and approvals under
  `CAP-DLV-delivery-workflows#one-definition-per-classification`.
- **Adaptive task isolation**. WHILE the resolved task is Adaptive, the Host MUST keep that
  work free of implicit SDD classification, Units, stages, approvals and envelopes.
- **Context validation**. WHEN a guarded operation receives task context, it MUST validate the
  continuation through the shared resolver before any mutation, including nested operations.
- **Invalid context refusal**. IF supplied context fails resolution, THEN guarded operations MUST
  refuse before mutation with the same advisory as policy inspection.
- **Inactive mutation**. IF the resolved task is Adaptive or context is absent under an Adaptive
  default, THEN guarded operations MUST refuse before mutation with `SPEC_LIFECYCLE_INACTIVE`
  (exit 2).
- **Legacy SDD callers**. WHEN context is omitted under an SDD default, guarded operations MUST
  retain their existing SDD checks and behavior.

### `CAP-DLV-spec-bundles` and proposal command interfaces

Remove the duplicated common-approach precondition in `CAP-DLV-spec-bundles`. Point its
Approach precondition at `CAP-DLV-delivery-workflows`. Add the optional continuation input and
shared refusals to the interface lists there and in `CAP-DLV-proposal-authoring`,
`CAP-DLV-proposal-acceptance` and `CAP-DLV-proposal-handoff`. Preserve existing output with no
context and preserve authority in both forms. For identified work, render the handoff command
in the JSON continuation and text next action with a shell-safe `--task-context` argument.
Use the validated continuation, never raw user input. Direct the Host to recover current
evidence after fresh final checks and revalidate the live work before executing. Refresh that
argument if more matching references exist. Stop on conflicting evidence. Keep handoff
unstarted and retain the existing authority, effect and recovery fields. The option takes only a shared `mode=continue` request.
Reject `mode=new` with `ARGUMENT_INVALID` after checking configuration. Use the existing
`TASK_APPROACH_UNRESOLVED` advisory for well-formed unresolved continuations. CLI failures
exit 2 and public operations raise the corresponding advisory. Update recovery actions to
distinguish starting separate work from recovering the original active evidence.

### `CAP-GOV-spec-rules`

In Lifecycle applicability during adaptive development, replace the blanket removal paragraph
with the rule below. The validated transfer is an accepted proposal replaced in the checked
snapshot by one newly added SDD spec matching slug, namespace and task kind, with the effective
`plan-accept` decision carried per
`CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name`.
Preserve quoted-key, companion and omission behavior.

A retirement without handoff follows the existing SDD Backlog procedure. Before deletion,
the Host verifies the user decision, eligibility, dependency disposition and open feedback,
including branch-only feedback on rejection. Use the same decision commit and retain its
required reason. No extra file, approval or task registry is involved.

- Identify the precise action and proposal with a `Devkit-Retirement: reject PROP-api7` Git
  trailer. For the staged check only, pass that value as a command-scoped Git setting
  (`git -c devkit.retirement='reject PROP-api7' commit ...`). Read only command scope.
  Ignore persistent settings. This declaration supplies no task choice or authorization.
  Document the syntax in the spec reference and the corresponding Backlog procedures.
- Compare the staged tree with its parent. In CI verify each actual deletion against its
  parent and matching trailer within the checked history ending at the pinned HEAD tree.
  Validate a handoff against its accepted parent even when the range begins on a draft.
  Reject missing, stale, ambiguous or inconsistent evidence. Carry the trailer through squash.
- Match each full removed proposal directory and prior status to the declared action.
  A draft permits `reject`, `delete`, `session` or `decompose` under the existing eligibility
  rules. Also allow `reject` for a legacy `rejected` base anchor under the existing
  `SPEC_PROPOSAL_REJECTED_PENDING` procedure, including reversal of merged Planning changes
  outside the proposal. Test both staged and CI cleanup with unrelated deletion as a negative
  control. Require the children with `decomposed_from` for decomposition. For accepted work
  require a `supersede` successor naming it or an `abandon` rejection ADR. Check the open
  feedback moves by ID, date and status and the disposition of incoming references in that
  change per `CAP-DLV-proposal-planning`. The Host checks branch-only facts while available.
  On rejection, carry each Host-verified exception for overlapping feedback IDs and its
  authoritative Planning branch status in both the staged declaration and the decision
  commit trailer. Test that an item open on the base and settled on the branch needs no
  move after branch removal, and that an undeclared missing move still fails.
  A remaining anchor, stripped binding, unrelated removal or missing required move cannot
  qualify. Test real hook invocation and CI against the same authorized and invalid cases.

- **Retained ownership transfer**. WHEN an Adaptive-default snapshot removes a targeted retained
  SDD anchor or binding, `RULE-spec-lifecycle` MUST report loss of ownership unless that anchor
  has a validated handoff or a matching verified SDD retirement.

## 2. Use Cases Plan

Revise `UC-route-development-intent` preconditions, step 1 and extension 1d for task selection.
Show an explicit SDD API change and an ordinary Adaptive request in the same checkout.
Cover missing tooling before entry, a session without a Unit, verified resumption and refusal
on a live-task selector. Keep `/discovery` and `/deep-research` outside development intake.

## 3. Architecture & Decision Impact

`ADR-task-approach` already decides selection. `CAP-DLV-sdd-baseline-adoption#explicit-entry`
keeps project adoption separate. The architecture search for development approach, Adaptive,
task approach, SDD lifecycle, spec policy, agent guidance and `/spec` confirmed that
`ARCH-05-2-components` assigns resolution to dist and SDD applicability to spec.
`ARCH-07-deployment` preserves independent installation. Existing feature edges suffice.
Keep the Host and delegation limits of `ARCH-04-delivery-strategy` and the session, worktree,
approval and integration requirements of `ARCH-04-2-delivery-policy`. No topology changes.

## 4. Development Conventions & Governance

In the spec reference, give exact invocation and recovery examples, including omitted, valid
and stale context. Keep the shared JSON syntax in the distribution reference. Remove the stale
provider requirement from adoption notes per `ADR-post-merge-verification`. In devkit-spec
update source pointer, constitution, entry, orientation, policy, worker and operator guidance.
Test rendered assets and regenerated outputs. Do not edit managed files directly.

## 5. System Before & After Comparison

A root-only guard blocks `spec new` for an explicit SDD request under an Adaptive default.
With validated evidence, the same call proceeds to its existing checks. An unrelated call
without evidence in that checkout still exits 2. The project setting remains unchanged.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Source and owner | Maintenance and verification |
| --- | --- | --- |
| Domain | `CAP-DIST-sync-and-transactions` and the glossary own task identity. `DOMAIN-delivery-relationships` distinguishes prerequisites and membership. | No new identity, state or dependency relation. Verify the same ID before and after handoff. |
| Design | `DESIGN-proposal-handoff` traces the order in `features/delivery/usecases/native_handoff.py` and `features/proposals/usecases/handoff.py` in devkit-spec. | Update its preflight walk-through for forwarding and revalidation before effects. Verify direct and composed paths and snapshot ownership. No new persisted format. |
| Operations | `UC-route-development-intent` owns intake recovery. The existing policy and resolution advisories discriminate invalid inputs. | No service, operator routing table or additional recovery authority. Check actionable guidance for missing assets, invalid configuration and lost evidence. |
