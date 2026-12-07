---
id: PROP-execution-size-xl-screening
title: Advisory execution-size estimates without size gates
summary: "Estimate execution size from independent implementation bundles and dependency waves as an advisory label anyone may revise. Remove every size-driven gate; keep recorded split decisions and Backlog screening for independent goals."
status: reviewing
created_at: 2026-12-07
target_area: capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
task_kind: feature
decomposed_from: PROP-intra-spec-wave-orchestration
depends_on: [SPEC-spec-wave-execution]
workflow: sdd-proposal
boundaries:
  owns:
    - docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    - docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    - docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    - docs/capabilities/harness/CAP-HARN-agent-guidance.md
    - docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    - docs/usecases/delivery/UC-route-development-intent.md
    - packages/devkit-spec/src/devkit_spec/base/axes.py
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - packages/devkit-spec/src/devkit_spec/features/delivery/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposals-catalog.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/templates/proposal.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/decomposer.md
    - packages/devkit-spec/tests/integration/features/proposals/
    - packages/devkit-spec/tests/integration/features/delivery/
    - packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py
    - packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py
  excludes:
    - packages/devkit-spec/src/devkit_spec/features/worker/
    - packages/devkit/src/devkit_agt/features/workflow/
    - packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py
---

# [PROP-execution-size-xl-screening] Advisory execution-size estimates without size gates

## 1. Background & Hypothesis

A four-stage migration can have one useful end state and one rollback boundary. Today's XL label blocks that migration from Planning, attach and direct acceptance, even when dividing it would duplicate a contract or expose an unsafe intermediate state. `size` is a rough estimate of the overall work, and no size gate protects against a concrete failure with a meaningful consequence (`MAT-size-restriction-inventory`). The direct-path XL refusal even contradicts `ADR-proposal-acceptance`, which rejected a size limit. Treating size as an advisory estimate that workers and orchestrators may revise, while keeping recorded split decisions, should let cohesive large work through and encourage parallel execution without losing the signal for genuinely independent goals.

## Source feedback

- `FB-decomposed-children-share-design-items`: the decomposer assigns each design item of the parent to exactly one child, and every other child whose scope touches it names it as a Non-Goal citing the owner.
- `FB-backlog-draft-premises-unverified`: Backlog drafts, milestone exit items and decomposer children cite the source (`path:line` or the count method) of a head-pinned count or claim about existing code or guidance, or mark it unverified. This is a wording requirement; Planning's first-turn recheck stays the proof.

## 2. Technical Spike Questions

1. Which lifecycle restrictions depend on `size` or an execution estimate, and which protect against a concrete failure? Answered by `MAT-size-restriction-inventory`: code gates size only at the `sdd-proposal` intent exit, plan attach and direct/repair acceptance; nothing in Development, waves, retries, effort, review or integration depends on size.
2. Can removing the size gates keep an active Planning return marked `needs_decompose: true` reaching `collect-feedback`? Yes: the intent exit stops reading frontmatter beyond the anchor, and `needs_decompose` stays enforced at attach, plan-accept, handoff and direct acceptance, none of which runs during the return.
3. The earlier questions on a shared screening predicate, the Unified XL packet and the third-wave checkpoint are withdrawn with those mechanisms (Planning decisions). `MAT-xl-screening-spike` keeps the evidence.

## 3. Proposed Design & Impact

At Backlog, estimate the work as independent implementation bundles delegable at baseline concurrency and dependency waves whose predecessors require verification. Ignore physical worker count, retries, waiting for review and capacity-driven serialization. Keep the classification, planning depth and activity effort independent.

| Size | Execution shape |
| --- | --- |
| S | One bundle in one wave. |
| M | Two or three independent bundles in one wave. This is the typical proposal default. |
| L | Four or more independent bundles in one wave, or two to three dependent waves. |
| XL | Four or more dependent waves, including a single serial migration. |

The estimate is advisory. No lifecycle gate reads it: Planning entry, attach, plain, composed, direct and repair acceptance, handoff, Development, review and integration behave the same at every size. The Host or a planning worker may revise it on its own judgment, and an orchestrator whose verified task graph outgrows it simply continues; parallel waves are encouraged. An orchestrator may note a grown estimate in the plan-deviations item of the wave handoff; no record is required. A changed goal or scope or a newly required direction still goes through the existing scope and exception routes.

Decomposition rests on recorded decisions, not size. When estimating, and before Planning, direct acceptance or session reclassification of a draft carrying a pre-existing `XL` label, the Host screens for mixed task kinds and for goals that can be verified, shipped and rolled back separately, and proposes a split to the user when it finds them. `needs_decompose: true`, set by a Planning return or the user's split decision, keeps every existing refusal at attach, plan-accept, handoff and direct acceptance. A large cohesive change goes through ordinary Planning; its design states the invariant, split cost, verification and rollback as part of normal review.

Backlog drafting and decomposition carry the two wording requirements from the source feedback: each decomposer child owns each of the parent's design items exactly once, others naming it as a Non-Goal, and a head-pinned count or claim cites its source or is marked unverified, with each child carrying the parent's evidence pointer.

**Planning decisions.**

- Trust-based sizing (user direction, turn 2; confirmed in turn 3): `size` is a rough estimate that workers and orchestrators may adjust without being blocked. Under the repository guardrail principle every size gate is removed: the intent-exit size condition, the attach size clause and the direct/repair XL blocker, along with `size_blocker` once unused, plus the guidance that routes by size (Planning return, Backlog XL gate, session reclassification, spec-next eligibility, decomposer child sizes). spec-next ordering by size, the default `size: M` and the target-docs recommendation stay because they block nothing. The full list with keep/loosen/remove reasons is `MAT-size-restriction-inventory` (`envelopes/scout-03.yaml`).
- `decomposition_screen` and the Unified XL packet are dropped (user decision, turn 3). With no XL gate, `cohesive` unlocks nothing and `split` duplicates `needs_decompose: true`; the screen stays as the Host's Backlog judgment with no field. The packet existed to confirm a cohesive XL at plan-accept; its content becomes ordinary design review. The four proposed reason codes are dropped.
- Screening hook (turn 1 answer, superseded by the turn 3 decision): the user chose a package-registered, fail-closed entry-point check for the screened-XL condition. With no size condition left, the intent exit reads only the anchor and needs no hook, so no workflow extension point is added and devkit-agt is unchanged.
- Legacy XL labels (user decision, turn 3): a draft carrying a pre-existing `XL` label gets one advisory Backlog screen before Planning, direct acceptance or session reclassification; the Host then revises the label or proposes a split.
- Late growth (q3 of turn 1): no hold anywhere; the orchestrator may grow the estimate and continue.
- Fourth-wave checkpoint (q2 of turn 1): dropped entirely, with no follow-up proposal, because the whole-spec review at the end of Development covers drift and rollback.
- plan-accept policy (q4 of turn 1): ordinary policy, `auto` included, for every size.
- `needs_decompose` refusals stay: they guard a recorded split decision, and handing such a proposal off would create a spec for the wrong unit.
- `ADR-proposal-acceptance` needs no change: removing the direct-path XL refusal restores its "No size limit applies" clause, so the PADR supersedes nothing.
- Size: re-estimated from L to M under the proposal's own bands: three independent bundles in one wave (code gate removal with tests, bundle guidance, Living Spec text).

**Ownership and Non-Goals.** This child owns size interpretation, the removal of size-driven gates and guidance, Backlog screening and the decomposer and Backlog wording from its source feedback. `SPEC-spec-wave-execution` owns task graph syntax, validation, wave records and recovery; consume them unchanged. Non-Goals: any new gate, field, reason code or workflow extension point; a fourth-wave checkpoint; a late-XL hold; changes to `needs_decompose` refusals; review fan-out, which a separate review fan-out proposal owns.

## 4. Lifecycle & Retirement Criteria

The prerequisite `SPEC-spec-wave-execution` completed and integrated, so Planning started. Planning resolves the spike questions against the inventory, records the implementation boundary and reviews `PADR-execution-size-screening` at ordinary plan-accept. On authorized handoff carry the blueprint and materials and promote the decision through the existing lifecycle. Development verifies that an XL draft and a malformed size start Planning, attach and pass direct acceptance like any other draft; that `needs_decompose: true` is still refused at attach, plan-accept, handoff and direct acceptance; and that a Planning return marked `needs_decompose: true` reaches `collect-feedback`. Bundle guidance tests assert the decomposer's design-item ownership and evidence-pointer wording, the Backlog evidence-citation sentence and the absence of size-based eligibility in `next-work.md` and `planning.md`. If rejected, preserve reusable evidence and apply the existing proposal retirement procedure.
