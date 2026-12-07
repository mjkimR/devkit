---
id: PROP-execution-size-xl-screening-target
title: Living Spec targets for advisory execution-size estimates
proposal: PROP-execution-size-xl-screening
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/usecases/delivery/UC-route-development-intent.md
---

# Living Spec targets for `PROP-execution-size-xl-screening`

These rule drafts remove size-driven gates and make `size` an advisory estimate. `MAT-size-restriction-inventory` lists every current size restriction with its keep, loosen or remove decision.

## CAP-DLV-proposal-planning

1. **Backlog changes only a draft not in Planning, at any size**: Replaces **Backlog changes only a draft not in Planning**. WHEN Backlog edits, splits or deletes a proposal, the agent MUST run `devkit spec proposal check <slug>` immediately before the change. It refuses (`SPEC_PROPOSAL_IN_PLANNING`) while `plan-<slug>` exists locally or as a fetched remote branch, and for a proposal that is no longer `draft`. Fetch first to see a branch made elsewhere. A listing cannot authorize the edit. While that branch exists, `padr` writes only from its checkout. Rejection alone may delete the base draft while discarding its Planning branch.
   - Backlog's only status change is direct acceptance of an eligible draft on the base checkout (rule 14). At pickup the user may explicitly reclassify a draft without PADRs, `needs_decompose: true` or `supersedes` as a session, on the base, preserving its open feedback; its `size` never prevents this.
   - When estimating, and before Planning, direct acceptance or session reclassification of a draft carrying a pre-existing `XL` label, the Host SHOULD screen for mixed task kinds and for goals that can be verified, shipped and rolled back separately, and propose a split to the user when it finds them; otherwise it revises the label. `size` decides no split and no eligibility: an `XL` draft starts Planning, attaches and is accepted like any other. On the user's decision, split with `new --decomposed-from` and retain the parent milestone, or promote three or more children or a long-running theme into a new milestone. The Host MAY consult the read-only `decomposer` for a merged `needs_decompose` return, the user's request or a screen that found separate goals. Verify its result and apply the user's decision. Move open parent feedback through retirement, outside the children.
   - A Backlog draft, milestone exit item or decomposer child that states a count or a claim about existing code or guidance cites its source (`path:line` or the count method) or marks it unverified; a decomposition carries the parent's evidence pointer to each child. Planning's first-turn recheck remains the verification.
   - On discovering separate outcomes during Planning, the executor commits `draft` plus `needs_decompose: true`, retained materials and answers closing pending questions, restoring each target capability file to the branch merge base first. The Host integrates the return, removes local and fetched Planning branch blockers under existing authority and reruns the Backlog check on the base before creating children. Changing status alone is insufficient.
2. **One writer of an acceptance**: Replaces **One writer of an acceptance**. Retain every clause of the current rule except the size condition: a direct acceptance and a repair MUST hold no `needs_decompose: true`, no `supersedes`, no local or fetched `plan-<slug>`, `task_kind` `feature` or `bugfix`, no envelope hold and the base checkout, all reported at once (`SPEC_PROPOSAL_NOT_ELIGIBLE`). `size` is not a condition, as `ADR-proposal-acceptance` states.
3. **Advisory execution estimate**: WHEN authoring or revising `size`, the author SHOULD use the four bundle/wave bands of §4.3. The estimate MUST NOT gate any lifecycle step. The Host or a planning worker MAY revise it on its own judgment; after handoff no size is recorded, and Development follows `CAP-DLV-delivery-workflows` for a grown task graph.

In §4.3 replace the `size` row: `S` one bundle in one wave; `M` (scaffolded) two or three independent bundles in one wave; `L` four or more independent bundles in one wave, or two to three dependent waves; `XL` four or more dependent waves, including a single serial migration. The estimate is advisory; a legacy label stays as written until someone revises it. Remove the rule 13 size predicate, the `intent-proposal` size exit description, the "decompose first" reading and the attach size refusal. The replacement drafts retain the unrelated branch, retirement, form, authority, feedback, failure and rollback clauses, including the decomposition refusal's `SPEC_PROPOSAL_IN_PLANNING` direction to the Host-managed return. On landing, rules 13 and 14 keep their current names so the contract-marker anchors in existing tests stay valid.

## CAP-DLV-delivery-workflows

1. **An estimate never gates Development**: WHEN a spec's verified task graph differs from the proposal's estimate, including growth to four or more dependent waves, the orchestrator MUST continue without a hold (`CAP-DLV-proposal-planning` rule 3) and MAY note the grown estimate in the plan-deviations item of the wave handoff. A changed goal or scope or a newly required direction still follows the rule 11 exception route.

Sequencing: a separate review fan-out spec, already in Development, appends its own rule to §3 first. This rule lands after it, and Development renumbers it and any `rule N` citation of it at landing.

In §4.2 the `sdd-proposal` row's `intent-proposal` exit becomes `anchor-exists` only; drop the XL-unmet sentence. In §4.7 change the `worktree start` row: a `plan-` attach refuses a rejected or `needs_decompose` proposal; drop the size clause. Retain `WORKTREE_ATTACH_REFUSED`, tip-based evaluation and the Development attach identity checks.

## CAP-DLV-delivery-roles

In §4.1 the `decomposer` row: it proposes a split by independent goals or task kinds, never to reach a size, and assigns each design item of the parent (a code change, a guidance change, an ADR revision) to exactly one child; any other child whose scope touches that item names it as a Non-Goal citing the owning child. Shared `boundaries.owns` paths may remain. Children carry the parent's evidence pointers. In the §4.1.2 prose on Backlog delegation, the decomposer triggers become a merged `needs_decompose` return, the user's request or a screen that found separate goals, replacing "an `XL` draft".

## Guidance and use cases

In `CAP-HARN-agent-guidance` update the Backlog decomposition and classification guidance and the spec-next eligibility (`needs_decompose` only; size ordering kept). Align the spec bundle text: the `sdd-proposal` intent exit becomes `[anchor-exists]` and its XL note goes; the Planning step 1 size return (`skills/spec/references/planning.md`); "The XL size gate" and the reclassification XL clause (`skills/spec/references/backlog.md.jinja`), which also gains the evidence-citation sentence; spec-next eligibility and Backlog actions (`skills/spec-next/references/next-work.md`); the spec skill route, proposals catalog and delegate payload; the template's `size` comment; and the decomposer's step 3 and Return (design-item ownership, evidence pointers, any child size). In `UC-route-development-intent` remove XL from the Backlog-action and decompose-before-Planning sentences (current lines 59-60 and 86-87) and compare a parser bug plus an independent feature (split by the screen) with a four-stage migration (one proposal, size XL, ordinary Planning). In `UC-plan-and-hand-off-a-proposal` drop extension 1a (size exit unmet), remove size from extension 2b and Scenario 6, and add an XL draft planned normally beside the `needs_decompose` return.

## Decision, design and maintenance

Promote `PADR-execution-size-screening` at authorized handoff; it supersedes no ADR, because `ADR-proposal-acceptance` already rejects a size limit. No design document changes: `DESIGN-proposal-handoff` and the workflow engine are untouched. The proposal and Unit relationships keep their identity, and no domain relationship changes. No operations procedure changes; the existing exception route covers a changed goal or scope.
