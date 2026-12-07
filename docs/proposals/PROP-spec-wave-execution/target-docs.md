---
id: PROP-spec-wave-execution-target
title: Living Spec targets for intra-spec wave execution
proposal: PROP-spec-wave-execution
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
  - file: docs/architecture/ARCH-04-delivery-strategy.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
  - file: docs/domain/delivery/DOMAIN-delivery-relationships.md
  - file: docs/designs/delivery/DESIGN-spec-wave-execution/design.md
  - file: docs/operations/OPS-spec-wave-recovery.md
---

# Living Spec targets for `PROP-spec-wave-execution`

These drafts cover execution of eligible S/M/L work. `PROP-execution-size-xl-screening` owns screening and attach policy.

## CAP-DLV-spec-bundles

1. **Validate opt-in wave graphs**: WHEN an active wave heading, checklist task ID or graph-specific field opts a task list into wave execution, `devkit spec wave check --unit <dir> [--format text|json]` MUST validate task identity, fields, dependency order and canonical disjointness before dispatch.
2. **Preserve sequential tasks**: IF the list contains no graph marker, THEN the task reader MUST preserve checklist order and existing ordinal, boundary and AC interpretation.
3. **End task metadata before handoffs**: WHEN the first active column-zero `## Wave handoffs` heading is reached, both `parse_boundaries` and the graph reader MUST stop reading task metadata.
4. **Retain scope-extension identity**: WHEN a task has retained ordinal-based extension evidence, the graph editor MUST preserve its scanner ordinal through replanning.

Extend §4 with the proposal grammar, a legacy example, a missing-edge case and the five handoff fields. The parser ignores examples in fences, comments and frontmatter. A repair to an earlier wave stays inside the existing task boundary. An impossible repair holds for authorized replanning.

## CAP-DLV-delivery-roles

1. **One orchestrator per activity**: WHILE a spec activity runs, one activity worker in local-orchestrated mode or the Host in direct mode MUST own the assignments and their combined result.
2. **Settled decisions in leaf briefs**: WHEN assigning a leaf, the orchestrator MUST supply its worktree, baseline, task IDs, ACs, allowed checks, literal scopes, reserved outputs, prior handoff and settled decisions.
3. **Leaf authority**: WHILE implementing, the leaf MUST restrict its actions to assigned file edits, scoped read-only checks and a factual return.
4. **Use available attribution**: WHEN the host provides independent writer attribution, the orchestrator MUST use it in addition to aggregate scope verification.

Add the leaf to §4.1. Verify the generated Claude Code named tools, Codex workspace sandbox and Antigravity tools and command policy against the projection matrix in `MAT-spec-wave-execution-spike`. Emulated scope permits concurrent disjoint assignments. Overlap requires narrower scopes or serialization. If nested spawning is unavailable, use direct Host delegation or sequential work in the activity worker. Keep review roles independent and the maximum delegation depth at two.

## CAP-DLV-delivery-workflows

1. **Activity Git authority in a wave**: Replaces **Only the workers write to Git**. Read-only roles and the editing leaf implementer MUST retain `x-git-actions: [read]` and never stage or commit. The two activity workers retain `x-git-actions: [read, commit]`, write their own records and commit only on their activity branch. Neither worker may push, merge, rebase, reset or amend. In direct mode the Host acts under its existing authority. Only the activity's orchestrator writes shared Unit records and wave commits.
2. **Pre-dispatch disjointness**: IF canonical declared paths or indirect outputs intersect or escape, THEN the orchestrator MUST refuse co-dispatch until assignments are disjoint.
3. **Inspect aggregate changes**: WHEN all leaves stop, the orchestrator MUST compare actual edits, including untracked paths and both rename endpoints, with the admitted union before running shared tools.
4. **Green wave release**: WHEN every assignment is accounted for, boundaries are verified and every required exit passes on the final combined tree, the orchestrator MUST persist a green handoff with the verified source before releasing dependents.
5. **Block unsafe turns**: IF unexplained outside-scope changes remain, THEN the orchestrator MUST preserve the evidence and return a blocked result to the Host under the dirty-tree and committed-range inspection contracts.
6. **Resume at a verified commit**: WHEN resuming, the orchestrator MUST trace the unique green attempt heading in the committed Unit handoffs to its introducing commit on the activity branch. Before releasing dependents, it MUST inspect the subsequent commits, index and working tree and resolve outstanding holds.
7. **Review combined work**: WHEN concurrent emulated-host writes have contributed to a spec, the orchestrator MUST commission an independent whole-spec code review.

Keep worker envelope and final reconciliation procedures. A held wave grants no release authority. The code review reads the actual range. Whole-spec reconcile verification follows the effort contract. The attach procedure and the third-wave reassessment belong to `PROP-execution-size-xl-screening`.

## Use case, architecture and responsibility

| Owner | Change and verification |
| --- | --- |
| `UC-drive-development-to-integration` | From a green interface, dispatch two disjoint consumers, stop on a combined failure and resume from a repaired, committed handoff. Verify independent whole-spec review. |
| `ARCH-04-delivery-strategy` and `ARCH-04-1-ecosystem-boundaries` | Describe depth-two leaf execution, actor responsibilities in both modes, and Host-only lifecycle decisions. Check projections and actual caller/leaf behavior in the pilot. |
| `ARCH-04-2-delivery-policy` | Clarify that worktree allocation applies per independently scheduled activity. A leaf inherits the spec checkout. |

## Formal design, domain and operations impact

`PADR-spec-worktree-orchestrator` records the authority decision. Development reconciles the following statements with their sole document owners.

| Owner and maintenance action | Source and verification |
| --- | --- |
| Create `docs/designs/delivery/DESIGN-spec-wave-execution/design.md` for the mechanism connecting task parsing, canonical path admission, combined exits and the committed handoff. | Trace the boundary reader in `features/entrypoints/repositories/bundle.py` of `devkit_spec` and the cases in `MAT-spec-wave-execution-spike`. Walk two disjoint consumers from a green prerequisite through a retry and a restart with multiple handoff commits. |
| Extend the relationship table and worked example in `DOMAIN-delivery-relationships`. A task ID belongs to one spec, and a task dependency names a prerequisite in an earlier wave of that spec. | Compare the proposed task grammar in the `CAP-DLV-spec-bundles` draft above with the existing Unit prerequisite in `DOMAIN-delivery-relationships`. Verify that two specs can each use T-01 and retain their distinct Unit dependencies. |
| Create `docs/operations/OPS-spec-wave-recovery.md` to route interrupted writers, changed prerequisites and unexplained dirty paths. Point to the orchestrator for in-scope verification and the Host for a retained blocked worktree. Recovery authority stays with `CAP-DLV-delivery-workflows` and its worker procedure. | Use the green/held handoff and the dirty-tree and committed-scope results from `features/worker/usecases/inspect.py` of `devkit_spec`. Exercise each route in the restart pilot, then verify a clean in-scope checkout, resolved holds and passing affected exits before release. |
