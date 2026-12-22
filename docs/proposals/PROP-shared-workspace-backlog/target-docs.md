---
id: PROP-shared-workspace-backlog-target
title: Target Living Spec Structure for PROP-shared-workspace-backlog
status: draft
proposal: PROP-shared-workspace-backlog
created_at: 2026-12-22
targets:
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
  - file: docs/capabilities/delivery/CAP-DLV-cli-and-output.md
  - file: docs/development/reference/workflow.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-document-search.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
  - file: docs/usecases/delivery/UC-route-development-intent.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/domain/delivery/DOMAIN-delivery-relationships.md
  - file: docs/domain/delivery/DOMAIN-feedback-lifecycle.md
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
  - file: docs/steering/glossary.md
  - file: docs/architecture/ARCH-01-introduction-and-goals.md
  - file: docs/architecture/ARCH-04-delivery-strategy.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/development/reference/adaptive.md
  - file: docs/development/reference/spec.md
---

# [Blueprint] PROP-shared-workspace-backlog — Shared backlog

## 1. System Capabilities Plan

### `CAP-DLV-backlog-and-milestones`

Revise the prose in §§3.1–3.3 to distinguish neutral capture from SDD draft intake and
apply the same rank defaults and prerequisite filter before recommending work. Record
authorized ordering exceptions in pickup evidence when the body is empty.

1. **Deferred request**: WHEN asked to defer work under either approach, the Host MUST save
   a neutral proposal with the request and rationale independently of task selection.
2. **Common lookup**: WHEN listing work, the Host MUST show the joined anchor view in Planning
   decisions, including unassigned requests and known bindings, without taking ownership.
3. **Single pickup**: WHEN transferring ownership, the Host MUST publish one validated
   transition against the observed shared base before treating the candidate as actionable.
4. **Milestone evidence**: WHEN reviewing a milestone, the Host MUST count only direct
   proposal members and evaluate their outcomes separately from historical placement,
   transfer or removal. Keep the two user confirmations and existing invalidation rules.
5. **Stale requests**: WHEN reviewing a deferred item, the Host MUST preserve it until
   authorized transfer or disposition. Neither age nor milestone closure authorizes removal.
6. **Retirement safety**: IF a decision, reference, open follow-up or recovery fact lacks
   a durable destination, THEN the Host MUST retain the last valid owner.
7. **Scheduling proof**: WHEN checking a direct prerequisite on the selected local base,
   the Host MUST require a unique valid completed spec. For transferred Adaptive requests
   check the retained outcome and verification destination. Preserve the existing SDD
   status test and explicit ordering exception. Never infer readiness from provenance.

8. **Mixed next work**: WHEN recommending work, the Host MUST present active or paused
   Adaptive work for continuation via original evidence without invoking an SDD stage, exclude returned attempts,
   and include eligible neutral requests beside formal drafts in the existing ordering.

### `CAP-DLV-adaptive-development`

1. **Lightweight workspace**: WHEN Adaptive takes ownership, the Host MUST use the shared
   dated spec path with only ID, title, approach and status required and any body including
   empty. Immediate work MAY omit both queue and workspace.
2. **Durable outcome**: WHEN completing transferred work, the Host MUST retain the verified
   outcome and evidence reference independently of replaceable current context.
3. **Context rotation**: WHEN refreshing the checkpoint, the Host MUST verify links before
   replacing detail and preserve the previous usable facts if verification fails. Keep
   `CAP-DLV-adaptive-development#current-context-record` and
   `CAP-DLV-adaptive-development#unfinished-task-evidence` intact, including inline
   recovery, source, extension and assignment data for each unfinished task.
4. **Choice retention**: WHEN retaining a consequential choice, the Host SHOULD identify
   its source, alternatives, rationale, evidence, shared assumptions, dependencies,
   replacement and reopening conditions in the workspace or existing product notes.
   Keep project decisions with their durable owners and link them from the work.

Align §4 resume guidance with interruption, pause, explicit return and stale-link recovery.
Document the evidence layout for transferred work only. Keep the kernel and extension
heading checks and the no-record path for immediate experiments.

### `CAP-DLV-delivery-workflows`

1. **Neutral pickup**: WHEN starting an unclaimed request, the Host MUST resolve one new
   task from the current default or explicit entry before binding. Resume and retry use
   the original evidence. Saving or listing a request starts no SDD workflow.

Keep the existing guarded command and task isolation rules. Clarify that valid Adaptive
workspaces and neutral proposals are outside SDD Unit attachment and cleanup.

### `CAP-DLV-workflow-orchestration`

1. **Anchor eligibility**: WHEN a methodology excludes an anchor, the workflow engine
   MUST refuse binding and workflow mutations before writing, including explicit,
   default and handoff selection. Preserve unrelated workflows and the existing
   missing-anchor and ambiguous-anchor checks.

### `CAP-DLV-workflow-definitions`

1. **Binding exclusions**: WHERE the SDD workflow would bind a proposal or spec, the
   integration MUST exclude explicitly neutral and Adaptive anchors, including conflicting
   markers, before generic selection can grant workflow access. Keep the check independent
   of installed docs code and apply it to project overrides of the same SDD workflow.

Document the generic constraint in the binding interface. In `CAP-DLV-cli-and-output`
and the workflow reference extend `WORKFLOW_NOT_BINDABLE` (exit 2) with the affected
anchor as target and recovery through the owning entry. Keep other refusals unchanged.

### `CAP-DLV-proposal-authoring`

1. **Formal adoption**: WHEN `new --from-queue` is requested, the command MUST require
   a matching SDD continuation and adopt only the exact neutral source in place under
   the normal creation checks. Fail before mutation if the formal workflow is unavailable.
2. **Neutral protection**: IF another formal mutation targets a neutral or contradictory
   record, THEN the command MUST refuse without changing it.

Extend §4 with the CLI and library adoption option, explicit mutually exclusive creation
options, evidence, output and refusal cases. Preserve ordinary `new` and extensions.

### `CAP-DLV-proposal-handoff`

1. **Adaptive transfer**: WHEN Adaptive assumes ownership, the Host MUST publish a resumable
   successor with origin and carried evidence in the same change that retires the draft.
2. **Return to queue**: WHEN the user returns unfinished Adaptive work, the Host MUST
   retain its inactive attempt and link one fresh queued successor for the remaining scope.
3. **Live prerequisites**: WHEN transferring or returning work, the Host MUST validate the
   projected graph and move live incoming edges across namespaces with the established
   authority in the same change or stop before retirement.
4. **Retry identity**: WHEN resuming an interrupted transfer, the Host MUST reuse a
   matching published successor and stop on a competing claim or unknown ownership.

5. **Outgoing prerequisites**: WHEN moving a request to an Adaptive workspace or
   returning it, the Host MUST preserve the source namespace and outgoing prerequisites
   on the successor anchor and compare resolved targets before publication.
6. **Retained attempts**: WHEN rewriting references or settling conflicts, SDD handoff
   MUST exclude returned history on each relevant snapshot and preserve the feedback
   exception. Keep returned IDs and aliases in all collision checks. Extend §§4.1,
   4.3 and 4.10 accordingly.

Describe the Adaptive path separately from §4.1 SDD moves. Verify open feedback IDs,
repaired links and material paths. Keep the formal handoff mechanism and carry
`pickup.yaml` as existing materials for adopted proposals.

### `CAP-DLV-proposal-planning`

1. **Separate queue edits**: Replaces **Backlog changes only a draft not in Planning**.
   WHEN changing a neutral record, the Host MUST validate the current unclaimed source
   and absence of conflicting branches under the shared publication procedure.
   Preserve every existing guard, split screen and authorized exit for formal drafts.
2. **Validated dependency blockers**: Replaces **Unfinished dependencies**.
   WHEN evaluating direct dependencies, the provider MUST report one blocker per target
   lacking a unique valid completed spec in the checkout, applying the same Adaptive
   evidence condition as scheduling. Preserve the existing source and path rules.

Scope §§4.1 and 4.3 to formal proposals and describe neutral recognition before Planning.
Keep formal providers bounded and preserve their branch precedence. Never attach
invented document paths or pending SDD records to an Adaptive workspace.

### `CAP-DLV-spec-bundles`

1. **Formal binding**: Replaces **Binding**. WHEN creating an SDD spec, the command MUST
   preserve the existing workflow options, validation, errors and legacy unbound fallback.
   Only a valid explicit Adaptive workspace selects lightweight handling.
2. **Active spec discovery**: Replaces **Active spec units**. WHEN reporting open SDD
   specs, the provider MUST keep the existing non-completed test and reconcile or blueprint
   target mapping. Exclude Adaptive workspaces from formal target inference. The common
   view includes active and paused Adaptive work independently of any target overlay.

Scope the skeleton, optional fields and branch rules to formal creation. Apply the shared
slug and alias collision checks to both paths, except the source being replaced.

### `CAP-DOCS-document-model`

1. **Workspace discrimination**: WHEN interpreting a proposal or spec anchor, readers MUST
   apply the explicit marker, path, identity, status and conflict checks in Planning decisions.
   Missing approach retains legacy handling. Invalid metadata cannot select lightweight rules.
2. **Anchor summaries**: Replaces **Summary**. WHERE a valid Adaptive spec omits its
   summary, readers MUST allow omission. Keep all existing English summary requirements
   for supplied summaries and every other kind.
3. **Workspace history**: Replaces **Historical documents**. WHEN classifying history,
   readers MUST include valid returned Adaptive bundles alongside completed bundles.
   Keep the feedback exception, milestone behavior, lookup and explicit targeting.
4. **Live anchor relations**: Replaces **Relation fields**. WHEN validating direct
   prerequisites, readers MUST treat returned attempts as inactive sources and
   unsatisfied targets. Keep existing field grammars, completed terminals, separate
   milestone graph and direct membership. Keep pickup evidence outside the reference graph.

### `CAP-DOCS-document-lookup`

1. **Mixed history filters**: Replaces **Filters**. WHEN listing documents, lookup MUST
   include returned Adaptive bundles in the existing history selection and preserve
   explicit status, namespace and all other filter behavior.
2. **Former request lookup**: WHEN looking up a retired request in the common view, the
   Host MUST follow unique recorded origin and return links or surface an unresolved
   chain. Keep exact `resolve`, `refs`, alias and overlay semantics.

### `CAP-DOCS-document-search`

1. **Mixed candidates**: Replaces **Candidates**. WHEN searching the selected kinds and
   namespaces, search MUST hide returned attempts under the same history filter as
   completed bundles and retain the current feedback exception.
2. **Optional workspace summary**: Replaces **Fields**. WHEN a valid Adaptive workspace
   omits its summary, search MUST use the existing ID-only metadata fallback and keep
   title, area and body in lexical ranking. Keep the ranking of all other documents.

### `CAP-GOV-spec-rules`

1. **Workspace checks**: WHERE the classifier confirms Adaptive ownership, checks and
   fixes MUST retain shared identity, namespace, reference and supplied-field validation
   without requiring a summary, heading, plan, coverage, progress, reconciliation,
   workflow or lifecycle records. Neutral drafts require no formal boundaries or effort.
2. **Uncertain ownership**: IF a marker is malformed or conflicts with formal evidence,
   THEN checks MUST report the conflict and preserve applicable formal checks without
   authoring or fixing a binding or state.
3. **Returned history**: Replaces **History**. WHEN selecting rule targets, the runner
   MUST treat returned Adaptive bundles like completed history with the same feedback
   exception and no history fixes. Preserve all-run formal lifecycle checks for SDD.

Align the rule catalog, command and fix examples, including format, heading, summary,
coverage, progress, lifecycle, boundaries, references and retained-source enforcement.
Validate the discriminator before suppressing validation for historical records.

## 2. Use Cases Plan

In `UC-advance-an-idea`, demonstrate deferral, later discovery and a verified Adaptive
outcome after context rotation. Include linked choices, recovery of a paused task,
immediate work without a directory and explicit return. In `UC-route-development-intent`,
exercise default and explicit pickup, lost acknowledgment, competing owners and resume
after a default change. Include guarded adoption in `UC-plan-and-hand-off-a-proposal`.

## 3. Architecture & Decision Impact

`PADR-shared-request-ownership` narrows `ADR-roadmap-and-milestones-ledger`.
Handoff supplies the reciprocal pointer. Development converts draft traces after delivery.
Update `ARCH-01-introduction-and-goals` for historical placement evidence,
`ARCH-04-delivery-strategy` for neutral capture before SDD classification and
`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-1-containers` and `ARCH-05-2-components`
for shared structural readers. Preserve `ARCH-04-2-delivery-policy` gates,
`ARCH-06-runtime-view` verification and `ARCH-07-deployment` package independence.
No new dependency from Adaptive to SDD. No change to artifact selection or installation.

| Responsibility | Maintenance and verification against the delivered source |
| --- | --- |
| Design | Extend `DESIGN-proposal-handoff` with the difference between a neutral transfer and SDD adoption, a pickup evidence datasheet and an interrupted example. Compare the files in the two-clone fixture with actual handoff output. |
| Domain | Extend `DOMAIN-delivery-relationships` with request, task, attempt and evidence distinctions. Trace a returned dependency and membership. Align `DOMAIN-feedback-lifecycle` with preservation of open observations across this move and compare IDs after retry. |
| Operations | Neither the existing operations guides nor the checkpoint reader routes transfer failures. Keep recovery beside the owning handoff use case and references. Verify that a stale base reports the published owner and a broken link leaves the previous facts intact. |

## 4. Development Conventions & Governance

Use one neutral procedure from docs in both entry guides. Update next-work suggestions,
milestone review, templates, rule guides, glossary and the Adaptive and SDD references.
Differentiate a deferred request from planned direction. Demonstrate how to filter the
common view, find former IDs, verify evidence, recover failed publication and upgrade
readers before writing mixed trees. Keep decision impact analysis separate.

## 5. System Before & After Comparison

An Adaptive team previously needed a formal draft or a replaceable checkpoint to park
a request. It can now keep one proposal unclaimed, bind it once and recover its outcome
from a fresh checkout. Formal drafts and specs retain their original gates.
