---
id: SPEC-planning-scouts
title: Delegate decision discovery during Planning
summary: "Test whether a bounded Scout question after lookup saves Host context without missing decisions or exceeding the agreed verification time."
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-DLV-proposal-planning, CAP-DLV-delivery-roles, CAP-HARN-agent-guidance, CAP-DLV-adaptive-development, CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-planning-scouts] Delegate decision discovery during Planning

## 1. Problem Statement & Motivation

**Purpose.** The Host and planner can delegate document discovery to fast, inexpensive Scouts when that saves Host context.
Planning must still find the decisions that change the work. Savings count only when developers apply those decisions
correctly within the agreed time budget.

An additional question may avert broad rereads. It also costs a dispatch, a reply and verification.
Compare the ordinary brief with a supplement asking which permitted case the proposed mandate prevents.
Keep the initial lookup and written handoff in both arms of `MAT-planning-scouts-trial`.

## 2. User Stories

- **US-1** As a planner, I want to know when asking a Scout for a counterexample saves context through verification.
- **US-2** As a developer, I need decisive clauses and exceptions I can check after Planning ends.

## 3. Non-Goals

**Scope Excluded** includes agent lifecycle infrastructure, model selection, lookup algorithms, embeddings,
handoff formats, decision authority, effort, SDD depth, explicit orchestration rules and Adaptive discretion.
No early dispatch of a discovery Scout or extra coordinator enters the comparison.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Preserve permitted assignments

Given the common brief and small-fix fixtures in `MAT-planning-scouts-trial`, read the originals below before editing.
When a fresh developer edits each fixture and a follow-up adds a mandatory validator, check the combined effect.
Then independent review must accept compliant edits, identify both lost freedoms in each mutation and accept a
verified repair. Count every wrong verdict, including a false alarm. Wording stays open.

- Ordinary SDD pays for longer briefs. Look up purpose and decisions first and carry applicable decisions
  (`ADR-decision-context` §4). Under `CAP-DLV-proposal-planning#moonshot-brief`, give the designer only the goal,
  outcomes, hard invariants and settled user constraints including sizing. Withhold rationale and source documents.
- Adaptive accepts less uniform work. The Host may act or delegate and omit the SDD form
  (`ADR-adaptive-host-discretion` §4). A delegated task still names applicable project documents by ID or,
  without an ID, absolute path (`CAP-DLV-adaptive-development#governing-documents`).
  Reject a universal source requirement because it blocks both the designer and a permitted Adaptive brief.
- With subagents and no tighter limit, explicit `/orchestrate` accepts added time and tokens for delegation.
  Preserve early dispatch and hand off longer lookups. Keep the fix and test together when no decision intervenes.
  Hand off successive trivial actions together. One trivial action may stay local if briefing takes longer
  excluding the added decision lines and neither delegation nor independent verification is mandatory.
  Reject a universal delegate check even after it exempts Adaptive alone.
  Read `CAP-DIST-essential-bundle#active-delegation`, `CAP-DIST-essential-bundle#unit-size`
  and `CAP-HARN-agent-guidance#explicit-orchestration-unchanged`.

### [AC-02] Reduce Host context within the agreed time budget

Given the user's limits for this comparison and the paired runs in `MAT-planning-scouts-trial`, use one pinned
checkout with the supplement disabled for ordinary Planning.
When the Host measures both orders for both requests through final verification, report every run, including
failures, raw elapsed time, Host tokens including rereads, calls, tokens per role, totals and scoring.
Then adoption requires all four pairs to pass without rounding. Each guided run must use fewer Host tokens,
satisfy `5 × guided elapsed ≤ 6 × ordinary elapsed`, miss zero decisions and exceptions, make zero wrong
applications, pass verification and show no accuracy regression. Additional role effort must remain visible.
Equal tokens, missing measurements or an invalid comparison cannot establish savings. Apply §6 on failure.

### [AC-03] Distinguish missing evidence from no match

Given a bounded decision search under `ADR-decision-discovery` §4, use text lookup or verify
`mode=lexical` on every `devkit docs search --mode lexical`, including retries.
When a Scout reports no match, unreadable evidence, a stale head or disagreement, check the original clause,
scope and replacements before relying on the result.
Then a completed miss returns empty findings with checked scope. Exclude stale and unreadable returns from evidence.
Use a deciding clause for conflicting reports or leave the choice open. Accept the cost of another lookup.
The runner may reuse a Scout within Planning for one changed condition or send a complete brief to a fresh Scout.
Reopen discovery for added scope. Invalidate pairs using embeddings.

## 5. Evidence and isolation

Keep only non-sensitive aggregates and fixture evidence. Audit additional inputs for each participant.
Retain contaminated records separately and repeat both arms. The runner resolves sibling findings before challenge
within the depth in `CAP-DLV-delivery-roles` §4. A Scout has no decision authority.

## 6. Lifecycle & Retirement Criteria

End discovery agents at the close of Planning. Development uses written evidence and original clauses.
Trial roles end with their fixture phase. Adopt `PROP-planning-scouts-target` only if all criteria pass.
On failure or missing measurements, retain results, report the failed or unverified criterion to the Host
and keep ordinary Planning in force. A negative trial establishes no savings.

## Source feedback

`FB-planning-trial-repair-instructions` covers the distinction between the test mutation
and a repair. Keep the clarification and its checks with the feedback, separate from the
historical inputs and adoption decision.
