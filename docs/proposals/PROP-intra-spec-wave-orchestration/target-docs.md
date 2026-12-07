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
---

# Living Spec targets for `PROP-intra-spec-wave-orchestration`

This Backlog outline assigns each proposed change to its intended owner. Planning will draft the full EARS rules here after checking existing rule names, replacement relationships and evidence. The task graph syntax, handoff storage and checkpoint evidence remain spike questions.

## 1. Capability changes

| Owner | Change to draft in Planning |
| --- | --- |
| `CAP-DLV-proposal-planning` | Define the size bands, provisional estimate, domain-mixing screen, legacy `XL` disposition and Planning return for discovered decomposition. |
| `CAP-DLV-proposal-acceptance` | Make the unified `XL` case reviewable at `plan-accept`. Cover its rationale, owner, verification, rollback and third-wave checkpoint, including the direct-accept eligibility boundary. |
| `CAP-DLV-spec-bundles` | Define how task IDs, dependencies, wave exit checks, `_Requirements:` and literal `_Boundary:` entries are read together and how existing sequential task lists execute. Assign the persisted handoff interface after the storage spike. |
| `CAP-DLV-delivery-roles` | Define the leaf `implementer` payload and forbidden operations, the settled-decisions brief, read-only reviewers and the fallback when a host cannot spawn nested roles. |
| `CAP-DLV-delivery-workflows` | Define orchestrator ownership, dispatch and boundary checks, the green wave, five-item handoff, combined verification and whole-spec review. Cover failure and resume before another dependent wave begins. |

## 2. Use cases

Extend `UC-plan-and-hand-off-a-proposal` with a cohesive `XL` reaching `plan-accept` and a mixed proposal returning to Backlog. Extend `UC-drive-development-to-integration` with disjoint parallel edits, a failed wave that holds a dependent task, and whole-spec review after recovery. These steps use existing agent and CLI interactions without introducing a screen.

## 3. Architecture and decisions

`ARCH-04-delivery-strategy` should distinguish parallel execution across spec worktrees from disjoint writes within one activity. `ARCH-04-1-ecosystem-boundaries` should locate the Spec Orchestrator in each mode and identify the leaf and Host authority boundaries. Planning should draft the successor decision to `ADR-worktree-isolated-parallel-workers`, retaining its isolation policy for independent adaptive writers and inter-spec work. The eventual ADR path is assigned at handoff.

## 4. Development conventions and governance

Use the `devkit-spec` skill and role sources for execution instructions and the proposal and worker checks for eligibility and result verification. Check source and serialized host roles in `devkit-dist`. Exercise legacy drafts through all entry and acceptance paths. Exercise disjoint and overlapping paths, including indirect shared outputs, through the wave pilot.

## 5. Execution example

Today one Development turn carries edits, checks and reconciliation to its final worker report. In the proposed example, the orchestrator first verifies a shared interface. Two leaves then edit separate consumers. After both return, the orchestrator verifies the combined diff and runs the exit checks. The next worker reads the wave handoff and settled decisions. A failed exit holds dependent work until the orchestrator verifies a repair.

## 6. Formal responsibility impact

| Responsibility | Owner and evidence to refine during Planning |
| --- | --- |
| Domain | Extend `DOMAIN-delivery-relationships` with the distinction between an internal task prerequisite and the existing Unit `depends_on` edge. Compare both against one example handed from a proposal to a spec. |
| Design | Inspect the `devkit-spec` task boundary reader and worker result inspection. Identify the design owner for task identity, dependency order and the durable summary format once the storage spike establishes its location. Verify recovery using only committed Unit records and the current inputs. |
| Operations | In the wave procedure, route a missing leaf return, unexpected changed path or failed exit check to the Spec Orchestrator with its evidence. Verify the proposed route with an interrupted wave. The adaptive assignment attention command monitors a different workflow and needs no SDD recovery procedure. |
