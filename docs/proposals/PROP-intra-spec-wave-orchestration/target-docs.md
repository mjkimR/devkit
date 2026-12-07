---
id: PROP-intra-spec-wave-orchestration-target
title: Living Spec targets for intra-spec wave orchestration
proposal: PROP-intra-spec-wave-orchestration
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
  - file: docs/architecture/ARCH-04-delivery-strategy.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/domain/delivery/DOMAIN-delivery-relationships.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/usecases/delivery/UC-route-development-intent.md
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
  - file: docs/decisions/2026-10/20261022-proposal-acceptance.md
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
  - file: docs/designs/delivery/DESIGN-spec-wave-execution/design.md
  - file: docs/operations/OPS-spec-wave-recovery.md
---

# Living Spec targets for `PROP-intra-spec-wave-orchestration`

These are Planning drafts for the accepting spec. When applying a replacement, carry forward the existing rule's unrelated clauses, codes, rollback and authorization requirements. Actual acceptance, handoff and integration remain separately authorized.

## CAP-DLV-proposal-planning

1. **Screen draft delivery boundaries**: Replaces **Backlog changes only a draft not in Planning**. WHEN Backlog edits a draft eligible under the existing branch and status guard, the Host MUST route a mixed task kind, independently deliverable goals or `needs_decompose: true` to decomposition.
2. **Estimate execution shape**: WHEN estimating a proposal, Backlog MUST assign S for one bundle in one wave, M for two or three independent bundles in one wave, L for four or more independent bundles in one wave or two to three dependent waves, and XL for at least four dependent waves.
3. **Preserve the legacy XL signal**: IF an XL draft lacks an explicitly authored cohesive screening outcome, THEN the Planning entry and nonaccepted Planning attach checks MUST hold it for Backlog disposition.
4. **Return newly separated outcomes**: WHEN a Planning spike identifies independently deliverable outcomes, the executor MUST use the existing decomposition return with `needs_decompose: true` and retained findings.
5. **Confirm the reviewed delivery unit**: Replaces **Planning review before acceptance**. WHEN presenting the committed Planning source at plan-accept, the Host MUST include the reviewed Unified XL packet for an XL estimate or an explicitly proposed XL contingency.
6. **Single acceptance writer and screened eligibility**: Replaces **One writer of an acceptance**. WHEN recording direction, the acceptance command MUST apply the eligibility of the selected Planning, direct or repair form before its existing atomic status and decision write.

In §4.3 define `decomposition_screen` as an optional scalar with exactly `cohesive` and `split`. A missing value on an old XL means unscreened. Preserve absent/empty size and exact S/M/L compatibility for prior drafts. Explicit split or boolean true overrides cohesive. A new estimate requires the lightweight Backlog screen. Preserve the draft branch check, fetch limitations, return/retirement procedure and session reclassification conditions. Record a unified case with its shared contract, split cost, owner, verification, rollback and wave-three checkpoint. A contingency must explicitly identify which expanded graph it covers.

## CAP-DLV-proposal-acceptance

1. **No direct unified XL**: WHEN checking, executing or repairing direct acceptance of an XL, the acceptance service MUST report ineligibility under the existing direct-form contract.
2. **Unified case before effects**: IF a cohesive XL lacks any required Unified XL item on the reviewed source, THEN plain Planning acceptance and composed acceptance MUST refuse before writing a status, gate or merge result.

Extend §§4.1 and 4.6 with the same check in preview and execution. Retain the committed-source comparison, user/policy provenance and independent handoff authority. The ordinary Planning decision confirms the entire packet once. Validation checks named fields for presence and nonempty values. The Host reviews whether the claimed split cost and rollback actually follow from the design.

## CAP-DLV-proposal-handoff

1. **Carry reviewed unified execution**: WHEN handing off a newly screened XL, both handoff forms MUST require the cohesive screen, reviewed packet and effective bound Planning acceptance before their first write.
2. **Preserve unified safeguards**: WHEN handoff creates the spec, it MUST carry the accepted packet or conditional packet into the spec body for comparison with the actual task graph.

Extend §4.1 and the readiness code table. Keep existing status-only eligibility for eligible historical unbound inputs and effective gate requirements for bound proposals. Preserve the accepted-plan attach exception and existing Development attach identity checks. A screen cannot confer approval.

## CAP-DLV-workflow-definitions

1. **Conditional frontmatter check**: WHEN evaluating `frontmatter-if(file field value required-field allowed)` against readable frontmatter, the workflow engine MUST satisfy it exactly when the first field differs from the specified value or the required field matches one of the pipe-separated allowed values.

Document the five arguments in §2. Use existing path validation and field normalization. Missing file or invalid YAML is unmet. This generic disk primitive carries no proposal vocabulary. Combine it with ordinary field checks in the spec definition; never substitute a runner's assertion. Compare its truth table with the method-specific checks on the same fixtures.

## CAP-DLV-spec-bundles

1. **Opt-in task graph**: WHEN any wave heading, task-ID tag or graph-specific task field occurs in active checklist content, the task reader MUST validate the entire graph using the §4 grammar drafted in this proposal.
2. **Legacy task ordering**: WHEN a list contains no graph markers, the executor MUST preserve sequential checklist order and existing acceptance and boundary interpretation.
3. **Reject invalid edges**: IF a graph contains missing or duplicate IDs, an unknown, repeated, cyclic or non-earlier-wave prerequisite, or missing required fields, THEN the executor MUST identify the offending task or wave before dispatch.
4. **Wave handoff interface**: WHEN a wave attempt ends, the orchestrator MUST append its source-bound five-item handoff under `## Wave handoffs` in the Unit's `tasks.md`.

Extend §4.2 with the exact syntax and example in proposal §3, including direct-child metadata, numbered waves, immutable task tags within the spec and `none` for roots. Repeated exit commands are executed once per combined attempt. Handoff entries are non-checklist prose outside the graph. Keep the skeleton and scope-extension ordinal compatible. Freeze ordinals with retained extension evidence and append follow-up tasks when replanning would move them.

## CAP-DLV-delivery-roles

1. **One orchestrator per spec activity**: WHILE one spec worktree is active, one activity worker in local-orchestrated mode or the Host in direct mode MUST own its assignments and combined result.
2. **Bounded implementer**: WHEN dispatching an implementer, the orchestrator MUST supply the exact task, paths, requirements, allowed read-only checks, worktree identity, current inputs and settled decisions.
3. **Leaf authority**: WHILE assigned an implementation task, a leaf MUST limit actions to assigned edits, permitted read-only inspection/checks and a factual return to the orchestrator.
4. **Emulated writer attribution**: IF effective host evidence cannot confine or independently attribute each concurrent writer's changes, THEN the orchestrator MUST serialize writes with a before/after comparison for each writer.
5. **Unavailable leaf**: IF a trustworthy writing leaf cannot be invoked, THEN the authorized orchestrator MUST execute serially or return the activity to the Host for direct execution at a turn boundary.

Add an `implementer` row in §4.1 with no spawn, Git write, shared Unit record, broad formatter, generator or independent review authority. Include actual paths/checks and unexpected needs in its return. Retain reviewers' independent read-only roles. Planning can dispatch read-only scouts concurrently and commission the challenger on the synthesis. Update decomposer dispatch in §4.1 to follow the screening outcome.

## CAP-DLV-delivery-workflows

1. **One Git writer within a wave**: Replaces **Only the workers write to Git**. WHILE leaves work in an activity checkout, the orchestrator MUST retain exclusive authority over wave commits and shared Unit records within that activity.
2. **Disjoint dispatch**: IF canonical in-worktree destinations intersect by equality, directory ancestry or shared indirect output, THEN the orchestrator MUST narrow, transfer shared output ownership or order the assignments before dispatch.
3. **Quiescent combined verification**: WHEN all assignments stop, the orchestrator MUST inspect actual changes against admitted scope before invoking shared formatters or generators.
4. **Green wave**: WHEN every assignment is accounted for, actual scope is verified and all declared checks pass on the final combined state, the orchestrator MUST persist the green handoff before releasing dependents.
5. **Hold incomplete evidence**: IF a return, writer attribution or required combined check is missing, failed or stale, THEN the orchestrator MUST hold dependent dispatch until verified repair.
6. **Third-wave disposition**: WHEN a fourth dependent wave is ready, the orchestrator MUST record current base drift, remaining whole-spec review/reconciliation scope, rollback assessment and a supported continue, repair or hold disposition before dispatch.
7. **Resume from verified source**: WHEN resuming a wave, the executor MUST reconcile the latest committed handoff with current inputs, decisions and unresolved holds before dispatch.
8. **Review the combined spec**: WHEN implementation waves end, the orchestrator MUST apply the existing effort-specific code and reconcile review requirements to the whole spec.
9. **Late XL disposition**: IF the final task graph first reaches XL outside the reviewed contingency, THEN the orchestrator MUST hold implementation and route the discrepancy to the Host through the existing problem procedure.

Resolve existing ancestors for new paths and refuse an ambiguous or escaping destination before dispatch. Include a symlink alias to another assignment in the pilot.

In §§4.2–4.4 replace the single-field size exit with size enum, screen and split checks, including `frontmatter-if(proposal.md size XL decomposition_screen cohesive)`. Preserve current gates, one worker envelope per run, emergency preservation and guarded lifecycle operations. Within a wave leaves never write Git. Workers still commit only on their activity branch under ordinary hooks. Keep the effort floors and defect reproduction sequence in both spec workflows.

## CAP-HARN-agent-guidance

Update the Backlog procedure and skill table to point to the size and screen owner above. Route decomposer dispatch on mixed outcomes, an existing decomposition return or a user split request. Explain which actor owns the wave brief and which actor verifies each level. Classification axes and playbook intake remain as specified.

## UC-route-development-intent

Revise mixed-intent and Backlog extensions to screen independently from cost. Contrast a parser fix plus a separate feature with a four-stage cohesive migration.

## UC-plan-and-hand-off-a-proposal

Replace extension 1a's automatic XL split with the legacy, mixed and cohesive paths. Show direct refusal, ordinary plan-accept with one rollback unit and handoff carrying the reviewed packet. Keep a negative scenario for incomplete rationale and missing gate evidence.

## UC-drive-development-to-integration

After task writing, show the first-XL hold. In implementation, verify an interface, dispatch two disjoint consumers, fail a combined check, persist a held attempt, repair and run whole-spec review. Add the direct and serial host alternatives and base-drift interruption before wave four. These are existing actor/CLI interactions.

## ARCH-04-delivery-strategy

Update §5's tracked-write restriction for the bounded SDD implementer and its evidence owner. Extend nested execution to a writing leaf with the same depth-two maximum. Use the Host in direct mode for independent review where nesting is unavailable.

## ARCH-04-1-ecosystem-boundaries

Update §§4–5 with one orchestrator per active spec worktree, leaf assignment and return, reviewer independence, and Host approval/integration authority. Keep methodology in devkit-spec, generic workflow primitives in devkit-agt and host projection serialization in devkit-dist.

## ARCH-04-2-delivery-policy

Clarify the allocation diagram's “one per worker” as one per independently scheduled activity. Leaves inherit its checkout. Describe existing direct-mode policy outside the wave path.

## Decisions

Promote the two proposal PADRs at authorized handoff using its date-derived paths. Add the reciprocal partial-supersession pointer to `ADR-proposal-acceptance` with the exact clause text from `PADR-execution-size-screening`. The adaptive worktree ADR already scopes its decision to adaptive writers and needs no reverse pointer.

## DOMAIN-delivery-relationships

Add intra-spec task identity and prerequisite rows beside Unit prerequisites. Show a handed-off Unit edge relocating while two local task IDs still refer to the same spec's graph.

## Design owners

In the prospective `docs/designs/delivery/DESIGN-spec-wave-execution/design.md`, document the graph reader, path comparison, baseline/digest source, ordered attempts, five handoff fields and restart walkthrough. Check its examples against the parser and the reset pilot. In `DESIGN-proposal-handoff`, update the preflight and body-carry examples for the accepted packet, with a failing and passing handoff in both forms.

## Operations owner

In the prospective `docs/operations/OPS-spec-wave-recovery.md`, route a missing leaf, unexpected path, changed source, failed combined check or missing third-wave disposition by discriminating evidence. The orchestrator owns quiescence and repair. An unresolved worker problem routes to the Host. An unclassified observation also returns to the orchestrator for evidence gathering. Normal operation resumes on a committed green handoff, a supported disposition and cleared relevant holds.

## Implementation and comparison

Change bundle **sources** for `spec-orchestrate`, `spec-delegate`, `spec-plan`, `spec-tasks`, Backlog, both activity workers and the leaf. Add the role to bundle selection and contract/projection tests. Reuse the existing projection keys unless the pilot demonstrates an enforceable host capability. Run the source and serialized role tests, graph/coverage tests, legacy/late-XL matrix, interrupted-wave pilot and whole-spec review. Prior execution runs the same fixture serially. Compare time, earlier diffs reloaded and defects found in final review with matched inputs. Actual timings and host isolation measurements belong in Development evidence.
