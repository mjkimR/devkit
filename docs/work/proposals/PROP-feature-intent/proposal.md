---
id: PROP-feature-intent
title: Record Intent for recurring feature trade-offs
summary: "Capture the purpose, priorities, acceptable costs and protected choices that related features share when project values leave a recurring decision open. Link each commitment to its owner."
status: reviewing
created_at: 2026-12-25
target_area: behavior/capabilities/documents/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-human-decisions
depends_on: [SPEC-human-decision-authority]
boundaries:
  owns:
    - behavior/capabilities/documents/
    - docs/decisions/records/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/
  excludes:
    - packages/devkit-development/
    - bundles/devkit-essential/
    - extensions/devkit-viewer/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-feature-intent] Record Intent for recurring feature trade-offs

## 1. Background & Hypothesis

A small bug fix can take longer when delegated. Should an agent optimize for speed?
In adaptive development the Host can weigh that cost for each task under
`ADR-adaptive-host-discretion` (`docs/decisions/records/2026-12/20261224-adaptive-host-discretion.md:37`).
For explicit `/orchestrate`, the owner accepts extra time and tokens to keep the coordinator
available for decisions under `ADR-active-orchestrate-delegation`
(`docs/decisions/records/2026-12/20261224-active-orchestrate-delegation.md:24` and lines 87–90).

We propose an optional statement of Intent for a group of features that repeatedly face the same
trade-off. It would say what people want to preserve when the next case differs from the examples.
It earns its place only if readers make a better choice than they could from Steering and the linked
contracts and decisions alone.

## 2. Technical Spike Questions

1. Give readers the same small fix and its test with no decision between them. With subagents
   available, can they preserve both options for the Adaptive Host while keeping the fix and test
   together in one handoff under explicit `/orchestrate`? Compare answers with and without Intent.
   Score against `CAP-DLV-adaptive-development#host-discretion`
   (`docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md:113`) and
   `CAP-DIST-essential-bundle#active-delegation` and `CAP-DIST-essential-bundle#unit-size`
   (`docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md:226` and line 235).
2. Change the example to a single trivial action whose brief costs more than the action.
   Can readers find the exception and its limits at the capability without extending it to an
   entire fix? Reject a summary that makes either choice look universal.
3. Suppose a project values speed and predictable cost. Can readers identify who decides whether
   extra time is acceptable for this group? Remove the supporting decision or introduce a conflicting
   package preference. Readers should surface the missing basis or conflict before widening discretion.
4. For an isolated syntax correction with no recurring trade-off, can authors explain why the
   existing reference suffices and omit Intent altogether?

## 3. Proposed Design & Impact

Group features by the choice they share. Split the guidance where the priorities differ, even if
the features use the same tools. Start with a concrete decision the existing documents leave open.

- Name the affected users, their desired outcome, the circumstances in which it matters and the
  outcomes the group deliberately leaves out.
- Rank competing goals for that situation. Name the cost people accept, who bears it and where
  the trade-off would need a fresh decision.
- Identify choices that must remain open. A person can protect the Host's freedom to choose while
  leaving the choice on each run to the Host.
- Pair an ordinary example with a boundary case. Link each to the governing fact so readers can
  check how far the example applies.

Point to project or package Steering by topic and scope. Cite the capability for its public promises
and the rule owner for allowed outcomes, including an invariant document where a subject has moved
under `PROP-invariant-documents` (`docs/work/proposals/PROP-invariant-documents/proposal.md:101`).
Use full IDs for those links and for the ADR that explains the decision. Keep each rule, exception
and historical argument at its owner under `CAP-DOCS-documentation-ownership#fact-type-routing`
(`docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md:36`).

Apply `SPEC-human-decision-authority` to each commitment. A change to wording or a link can preserve
the choice. Removing an option or raising an accepted cost calls for checking the original delegation.
A summary cannot grant that authority. When the governing decision changes, revisit the affected
priority, examples and references together.

### Non-goals

- No required Intent for each capability, package or task. No directory layout or document ID scheme.
- No adoption in devkit features, changes to delegation policy, workflow steps or context delivery.

## 4. Lifecycle & Retirement Criteria

Keep Intent where it resolves a recurring choice without duplicating the contract or forcing readers
to infer authority. Where the linked owners answer the same questions equally well, keep those links
alone. Retire redundant guidance once the last distinct choice has a surviving owner.
