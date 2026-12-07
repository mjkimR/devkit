---
id: PADR-execution-size-screening
title: Screen delivery boundaries independently of execution size
summary: "For proposal routing, we separate execution size from the split decision and confirm cohesive XL work at plan-accept, to preserve a single verifiable delivery boundary, accepting explicit legacy screening and a third-wave checkpoint."
proposal: PROP-execution-size-xl-screening
supersedes: [ADR-proposal-acceptance]
status: draft
created_at: 2026-12-07
---

# [PADR-execution-size-screening] Screen delivery boundaries independently of execution size

## 1. Context & Problem Statement

An XL label currently describes work to split and blocks Planning. A four-stage migration can have one integration owner and one safe rollback. Reinterpreting an unscreened draft would erase its previous split signal.

## 2. Decision Drivers

Preserve historical decisions, separate independently shippable outcomes and assess the verification and rollback cost of a long-lived spec before its fourth dependency stage.

## 3. Considered Options

- Decompose every XL. This preserves the old signal but forces coordinated migrations into several acceptance and rollback decisions.
- Screen in Backlog and confirm a cohesive XL in Planning (selected). This admits one rollback unit and makes its safeguards independently reviewable.
- Admit every XL to Planning. This sends obvious mixtures to a Planning turn and silently changes the meaning of old drafts.

## 4. Decision Outcome

- Bundle count and verified dependency depth determine the estimate. A separate lightweight screen governs decomposition. An unscreened legacy XL remains held. → `CAP-DLV-proposal-planning` §3 (MUST).
- Every XL is ineligible for direct acceptance and repair. The ordinary committed-source plan-accept decision confirms the unified invariant, split cost, integration owner, whole-spec verification, rollback and checkpoint. → `CAP-DLV-proposal-acceptance` §3 (MUST).
- Handoff preserves the accepted packet in a dedicated spec section. → `CAP-DLV-proposal-handoff` §3 (MUST).
- A first XL estimate after handoff raises a worker problem. For authorized XL work the orchestrator records drift, review and rollback disposition before wave four. → `CAP-DLV-delivery-workflows` §3 (MUST).

Supersedes in part `ADR-proposal-acceptance`: the “No size limit applies” clause for every XL proposal in both direct acceptance and repair, regardless of its screening outcome.

## 5. Consequences

Cohesive changes can share one verified integration boundary. Legacy drafts need an explicit screen. A revised estimate after handoff can pause implementation. The Host resolves that pause against the actual graph and existing scope authority.

## 6. Confirmation

Replay the matrix in `MAT-xl-screening-spike` against workflow entry, attach, ordinary and composed acceptance and both handoffs. Compare the accepted packet with its dedicated spec section. Verify an active Planning split return, a missing historical gate on XL repair, and a fourth-wave restart with a changed base.
