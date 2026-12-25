---
id: SPEC-human-decision-authority
title: Identify who can change a commitment
summary: Distinguish project and package values from background. Show who may change each commitment and what limits that authority, wherever the rule lives.
status: planned
created: 2026-12-25
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-human-decision-authority] Identify who can change a commitment

## 1. Problem Statement & Motivation

Handed off from proposal PROP-human-decision-authority on 2026-12-25.
- **Preserved Materials**: `docs/materials/2026-12/20261225-human-decision-authority`
- Target Docs Blueprint: `PROP-human-decision-authority-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

When an agent finds the rule governing a returned request, how can it tell who may change that rule?

`CAP-DOCS-documentation-ownership#unique-authority` gives each statement one owner
(`docs/capabilities/documents/CAP-DOCS-documentation-ownership.md:30`).
`CAP-DOCS-document-model` treats project and package Steering as background
(`docs/capabilities/documents/CAP-DOCS-document-model.md:108`).
A package's preference for faster recovery alone gives an agent no basis to reopen a returned request.

We propose that people state their priorities and limits on delegation in Steering. An agent should then
be able to distinguish a change to a protected outcome from a choice about how to achieve it, even when
both appear in one rule table. Moving the table should leave that answer unchanged.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Identify who can change a commitment so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

1. Can two readers tell when the owning task may resume a paused workspace? What if another session
   tries to resume it after a published return? Compare the current case in `CAP-DLV-adaptive-development`
   (`docs/capabilities/delivery/CAP-DLV-adaptive-development.md:411`) with the proposed rules in
   `MAT-request-ownership-rules` (`docs/proposals/PROP-invariant-documents/materials/20261224-request-ownership-rules.md:125`).
   Expect the original task to resume after a match in the first case and a fresh pickup in the second.
2. Can the agent derive why a published successor settles a dispute over whether an attempt ended?
   Compare that inference with removing the confirmation for a return ordered from another task.
   `PADR-request-ownership-cases` distinguishes the inference from the user's choices
   (`docs/proposals/PROP-invariant-documents/decisions/PADR-request-ownership-cases.md:42`, clauses 5 and 8).
   Reject a method that lets an agent remove the confirmation as a local optimization.
3. Suppose a package favors low latency. Can a reader distinguish a reversible cache change within
   budget from one that incurs a recurring storage charge beyond the project's limit? What evidence
   would justify the charge for one recovery without changing the default for the next one?

### 3. Proposed Design & Impact

Distinguish descriptive background from Steering values wherever authors record them. A glossary
entry or UX object register gains no authority to constrain a decision by appearing alongside those
values. State where each value applies, which takes priority when values conflict and what risks
and costs the person delegates.
A package could narrow a project choice within the discretion the project grants. An incompatible
local preference would leave the project commitment in force pending a human decision.

Classify the particular commitment that would change. Use the scope and basis at its owner, with
a reference to the governing decision where a reader needs one.

| Authority | What an agent can do |
| --- | --- |
| Human-held | Preserve the agreed outcome or freedom. Refer a proposed change to the person who controls it. |
| Delegated | Choose and revise the means within the stated limits on scope, exposure and reversibility. |
| Derived | Cite the premises and show why the result follows. Revisit it when a premise changes. |

Default to delegation for ordinary reversible choices inside the agreed task and risk limits. A missing
label cannot waive a public guarantee. If a change creates exposure beyond those limits, show who
bears the cost, how to undo it and which decision is missing. Keep a one-off exception with its task
and extent. A durable change revises the governing choice and any affected contract at its owner.

Approval of a recommendation or plan authorizes a lasting reversal of a protected commitment only
if the person responsible explicitly approved that specific change and its lasting effect.

A capability can protect a public interface. An invariant document can contain human-held and derived
commitments alongside delegated details. Preserve the complete transfer of each subject and the model's
role as evidence in the accepted direction of `PROP-invariant-documents`, `PADR-invariant-documents` and
`PADR-invariant-models` (`docs/proposals/PROP-invariant-documents/proposal.md:101` and lines 132–137).
Apply the same test while a capability owns the rules.

#### Planning decisions

Use the human decision and its stated limits at each affected commitment
(`ADR-human-decision-authority`). The comparisons in `MAT-authority-cases` show why
a reference to a whole document can be insufficient. Adding a short explanation
only where the basis is unclear keeps the explanation with the rule and avoids
a second table to maintain on transfer.

A Steering value is a priority a person sets for specific choices. For example,
a project owner can favor fast recovery within existing spend and let each package
choose a tighter budget. Check who made the choice, its scope, precedence and
exposure. A package cannot narrow an explicitly protected freedom. Where the
applicable priorities conflict without a deciding order, keep the existing
commitment and surface just the unresolved effect. Continue independent work.

Use the existing authoritative decision or explicit instruction as the source.
A descriptive Steering file can point to it. A file's title, directory, glossary
terms and UX register entries supply no grant. Keep existing background placement
and discovery intact. The same test applies if a future layout gives the value
its own home. No ordering dependency on that layout or invariant migration is
needed. At a subject transfer, move every rule together with its basis and
repair references. Never split rules by who may change them.

Compare the combined effect with the last applicable human decision. Recommending
delegation twice and receiving approval twice still leaves a protected option
to work directly. A request to remove the option must identify the affected
freedom and its future scope. A standing human decision already covering that
change suffices. A plan approval, a gate policy and a passing model alone do
not establish that intent. Use the existing revision process for lasting
changes and preserve any required ADR for an exception to a MUST.

#### Non-goals

- No approval ledger, universal rule tags or additional execution gate. Permission to land a change
  remains a separate question under `CAP-DLV-delivery-workflows`
  (`docs/capabilities/delivery/CAP-DLV-delivery-workflows.md:77`).
- No change to request ownership, rule migration, model checking or delivery procedures.

### 4. Lifecycle & Retirement Criteria

Keep the distinction if readers can identify the governing choice, make the delegated changes and
flag changes to protected outcomes under either document arrangement. If existing owner references
alone yield the same decisions, retain the examples and drop the extra notation.

