---
id: PROP-challenger-and-planning-direction-balance-target
title: Target Living Spec Structure for PROP-challenger-and-planning-direction-balance
status: draft
proposal: PROP-challenger-and-planning-direction-balance
created_at: 2026-12-09
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-idea-discovery.md
  - file: docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md
---

# [Blueprint] PROP-challenger-and-planning-direction-balance: Target Living Spec Structure for Overhaul Challenger and Balance Planning Direction Criteria

This document defines the target blueprint of the Living Spec changes proposal PROP-challenger-and-planning-direction-balance makes if it is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md targets.

---

## 1. System Capabilities Plan (docs/capabilities/)

The direction axes named below are structural coherence and retired complexity, reversibility and lock-in cost, and
recurring cost against immediate cost. "Evidence observable now" is evidence that the cheaper option itself creates or
keeps the later cost: a repeated patch, a recorded pending requirement or `[planned]` rule, a documented recurring
cost, a second statement of one fact or rule that the cheaper option itself creates, or a surface whose later change cannot be undone locally (the `activity-effort` list: a release, a
persisted-data migration, deletion of user data, a contract with external consumers). A new spec-skill reference,
`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/direction-axes.md`, owns both definitions and the meaning of "better";
`references/planning.md` and `roles/challenger.md` cite it.

### `CAP-DLV-proposal-planning`

Replaces the rule `CAP-DLV-proposal-planning#divergence-routing`; on landing the replacement takes the name
**Divergence routing** so the rule ID stays. Adds three rules after it.

- **Direction-weighed divergence routing**: Replaces **Divergence routing**. WHEN `moonshot` returns, the Planning
  runner MUST route each divergence of each returned design and each returned idea from the Planning design by its
  class: a rule-forced one, or a better one a rule blocks, to the user question round with the choices keep the rule,
  a one-off exception or an ADR revision candidate; a better one no rule blocks to a Planning decision in
  `proposal.md`, except one the **Direction tradeoff question** draft for `CAP-DLV-proposal-planning` sends to the
  user; a lacked-context or no-better one to the count only. A divergence is better when, with evidence, it meets the
  goal, a success outcome or a settled decision better or wins on a direction axis, and fails no agreed acceptance
  criterion. A lacked-context divergence resting on a fact the Living Spec does not hold SHOULD also become feedback in
  the run's feedback sweep. `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py`
  Entrypoints: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/direction-axes.md`
- **Direction tradeoff question**: WHEN two viable options of a Planning turn, neither of which a rule forces or
  blocks and a `moonshot` divergence included, diverge so that the option cheaper now is worse on a direction axis with evidence observable now, and the
  proposal's stated drivers and the user's settled decisions do not rank them, the Planning runner MUST put the
  choice to the user in the question round as a question titled `Direction tradeoff: <subject>`, stating each
  option's immediate cost, later cost, reversibility and affected rules with one recommended option. Only the user
  answers it: its `answer` record MUST carry `by: user`, except the `choice: null` closure that ends Planning on a
  return to Backlog for decomposition, and while it is open it holds `plan-accept`, also under
  `plan-accept = "auto"`.
  `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py`
  Entrypoints: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/direction-axes.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`
- **Ranked tradeoff decision**: WHEN two viable options of a Planning turn, neither of which a rule forces or blocks,
  diverge so that the option cheaper now is
  worse on a direction axis with evidence observable now, and the proposal's stated drivers or the user's settled
  decisions rank them, the Planning runner MUST record the choice as a Planning decision in `proposal.md` naming the
  deciding driver or decision.
  `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py`
  Entrypoints: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/direction-axes.md`
- **Minimal and target options**: WHEN a Planning turn compares options at `high` effort, or skips `moonshot` at
  `medium` or `high` effort, and a direction axis is at stake with evidence observable now, the Planning runner MUST
  include the minimal change and the target-structure option among its own compared options in `proposal.md`,
  labelled as its own and never as `moonshot` designs. `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py`
  Entrypoints: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`

`CAP-DLV-proposal-planning#moonshot-in-planning` stays unchanged: the skip and its one-line reason hold; the
**Minimal and target options** draft adds what Planning does without the designs.

### `CAP-DLV-delivery-workflows`

Adds one rule after `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`. That rule's
per-kind `P1` wording ("a failing or conflicting design") stays: a declared supersession whose planned transition
holds is not a conflicting design.

- **Declared supersession severity**: WHEN a `challenger` finds that a Planning design conflicts with an accepted ADR
  or capability rule, it MUST grade the finding `P1` unless the proposal declares the change by a PADR with
  `supersedes` naming that ADR or a `Replaces` rule draft in `target-docs.md` naming that rule; for a declared
  supersession it MUST judge the planned transition (the proposal's edit set, rule drafts and PADRs), never the files
  Development has yet to write, grading `P1` where a changed clause, citation or consumer is left contradicting or
  undeclared, `P2` where the superseded decision's recorded drivers are left unanswered, and `P3` with a
  `suggested_action` starting `Decision needed:` where only the user's tradeoff choice remains.
  `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py`
  Entrypoints: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/challenger.md`

`CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass` stays unchanged: it states no lens content; the
`challenger` lens item sets stay `items 3-5` and `items 1, 2 and 6`.

### `CAP-DLV-delivery-roles`

Adds one rule after `CAP-DLV-delivery-roles#spec-role-files`.

- **Bidirectional challenger**: The `spec` bundle's `challenger` role file MUST direct the challenger, at every effort,
  to read the direction axes and evidence rule the spec skill's direction reference owns, to test a design for both
  unbacked complexity (an abstraction, layer or placeholder without evidence observable now) and an under-scoped
  change (one that ignores a stated driver, duplicates truth or keeps a recurring cost the evidence shows), and to
  recommend the simplest change that meets the agreed acceptance criteria and the proposal's stated drivers, holding
  neither the smaller nor the larger change as the default. `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`
  Entrypoints: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/challenger.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/direction-axes.md`

The `challenger` row of the role table stays unchanged.

### `CAP-DLV-idea-discovery`

Adds one rule after `CAP-DLV-idea-discovery#concrete-proposals`.

- **Minimal and target premises**: WHILE direction is open on an existing codebase or workflow, the coordinator SHOULD
  develop a minimal-change premise beside a target-structure premise when both are plausible, treating existing
  decisions and the absence of current local instances as revision or adoption cost to examine rather than as
  grounds to discard a premise. `packages/devkit-catalog/tests/integration/bundles/test_deep_research.py`
  Entrypoints: `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery/SKILL.md`

`CAP-DLV-idea-discovery#critique-timing` stays unchanged: the idea challenger's added symmetric check (premature
complexity and short-sighted patching) stays within "consequential premises" and keeps zero findings valid.

### Unchanged capabilities

- `CAP-DOCS-docs-bundle`: its one-owner writing rule already makes `decision-writing` the sole owner of ADR driver and
  option wording; the decision-writing edit adds wording inside that owner and changes no capability rule.
- `CAP-HARN-agent-guidance`: states no decision-writing or challenger content (`CAP-HARN-agent-guidance.md:52-131`).
- `CAP-DLV-workflow-envelopes` and `CAP-DIST-agent-projections`: no envelope field, role contract frontmatter or
  `moonshot` contract changes; the `Direction tradeoff:` title prefix is question text, not a field.

---

## 2. Use Cases Plan (docs/usecases/)

No change. `UC-plan-and-hand-off-a-proposal` step 3 already gathers criticism "as the Planning effort requires" and
asks the questions in one round; the tradeoff question is one more question of that round.

---

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

- **PADR**: `PADR-bidirectional-planning-criticism` records the direction axes, the evidence rule, the bidirectional
  challenger, the declared-supersession severity, the direction-weighed routing, the tradeoff question and the
  minimal and target options. It supersedes in part `ADR-brief-only-moonshot-subagent` (the statements that only
  rule-forced and rule-blocked better divergences reach the user and that an unblocked better idea becomes a Planning
  decision); the handoff writes that ADR's "Superseded in part by" line from the PADR's statement
  (`CAP-DLV-proposal-handoff#padr-promotion`), and Development changes nothing else in it. `ADR-review-loop` keeps one Planning `P1` definition, and
  `ADR-moonshot-design-plus-ideas` keeps its decisions (the divergence classes stay).
- **Architecture**: no change. `ARCH-04-1-ecosystem-boundaries` names `challenger` only as a read-only support role.
- **Design, domain, operations**: unaffected. No `DESIGN-`, `DOMAIN-` or `OPS-` document describes challenger
  criteria, Planning severity or divergence routing (`rg -il challenger docs/designs docs/domain docs/operations`
  returns nothing at HEAD 3eaed925b).
