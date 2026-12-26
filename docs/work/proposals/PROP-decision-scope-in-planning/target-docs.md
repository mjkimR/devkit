---
id: PROP-decision-scope-in-planning-target
title: Target Living Spec Structure for PROP-decision-scope-in-planning
status: draft
proposal: PROP-decision-scope-in-planning
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
---

# [Blueprint] PROP-decision-scope-in-planning

## 1. System Capabilities Plan

### `CAP-HARN-agent-guidance`

Extend the summary to cover assessment of alternatives. Add these guidance rules under §3.
The commitment itself stays with `CAP-DOCS-documentation-ownership` §3.1.

1. **Assessment of alternatives**: WHEN a current rule would exclude a plausible way to serve the
   proposal's purpose, SDD guidance MUST direct the planner to assess it against the applicable human
   decision, verified premises, purpose, risks, compatibility and cost of an authorized revision or exception.
   Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
   Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`
2. **Scope carried into work**: WHEN an assessed option affects an SDD Unit edit, guidance MUST keep
   the applicable human commitment or evidence status, binding execution constraint and open choices
   distinguishable in its acceptance scenario and relevant developer assignment.
   Test: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`.
   Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`
3. **Review of exclusions**: WHEN a plan or result excludes a plausible alternative on the basis of a
   rule, SDD guidance MUST direct review to check the stated reason against the original evidence
   and remaining freedoms even if the proposed behavior stays unchanged.
   Test: `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
   Entrypoints: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`

These are additions to the guidance interface. No rule is displaced. Existing decision scenarios,
original readings, gap handling and change review still apply. Leave request ownership with
`INV-request-ownership`. No subject transfer or model change.

## 2. Use Cases Plan

`UC-plan-and-hand-off-a-proposal` §2 steps 3–5 already cover evidence, review and open questions.
Steps 8–9 still transfer the same bundle and check references. No actor, step, screen or result changes.

## 3. Architecture and decisions

Promote `PADR-planning-alternatives` at handoff. Replace its three draft traces with their delivered rule
IDs in the promoted ADR and include that file in reconciliation. The promotion chooses the dated path.
No existing decision is superseded.

`ARCH-04-delivery-strategy` §§4–5 retains the gates, worker evidence, delegation authority and absence of
a fixed depth. `ARCH-04-1-ecosystem-boundaries` retains the package and activity owners.
`ARCH-04-2-delivery-policy` retains branch names. The comparison changes none of these boundaries.

## 4. Development conventions and governance

In the development bundle source, put the comparison in `context/settled-decisions.md`.
Check the affected entry, actor and cumulative effect against original clauses and explicit instructions.
Check project and package Steering, applicable Intent and Invariants and other sources within scope.
Use existing discovery, including work records where attribution is unclear. Separate verified absence
from unavailable evidence. A claim of necessity needs a demonstration that the premises still imply it.
Preserve any authorized outcome and keep execution within current limits until the required change takes
effect. A recommendation alone grants no rights.

Route Planning to that comparison before eliminating options. Keep `CAP-DLV-proposal-planning#divergence-routing`
and `CAP-DLV-proposal-planning#direction-tradeoff-question` intact. The Host resolves covered choices
from their sources. Keep the existing scenario, spec rewrite and task links. In the proposal template
and developer payload, prompt for the distinction only where relevant. Keep design-only constraints
out of claims about what the person decided. Give each affected developer an accessible original.

Have the challenger and `spec-review` reach the exclusion check before the ordinary unchanged-effect
exit. Judge the comparison separately from authorization. A bare veto merits a finding even without
a behavioral change. A valid alternative alone creates no defect. Apply existing conflict severity
to a proposed departure, including the declared transition test. Review fixes and cumulative effects.

Keep instructions generic. Verify bundle budgets, deployment, role references, guidance and body carry.
The semantic checks use the proposal's cases. No CLI, workflow, data format or approval changes.

## 5. Before and after

| Case | Existing gap | Expected evidence |
| --- | --- | --- |
| Keep a rule | Review can stop at unchanged behavior | Comparison or applicable human exclusion |
| Propose revision | A selected design can sound executable | Required authority and transition distinguished from recommendation |
| Resume work | A brief can present an implementation as a decision | Original, execution constraint and open means under the same scenario ID |

## 6. Formal responsibility impact and maintenance

| Responsibility | Source and owner | Verification |
| --- | --- | --- |
| Domain | `DOMAIN-delivery-relationships` retains the same proposal, spec and scenario identities. | Compare the carried ID and task link across rewrite. No lifecycle state changes. |
| Design | `DESIGN-proposal-handoff` still describes `features/proposals/services/body.py`. Only the scenario prose changes. | Exercise the existing body carry and spec rendering. Check §4 independently of notes. |
| Operations | `CAP-HARN-agent-guidance#unresolved-reading` still routes a missing source through the caller to the Host. | Replay an inaccessible clause and verify independent work continues. No new operational symptom or recovery route. |
