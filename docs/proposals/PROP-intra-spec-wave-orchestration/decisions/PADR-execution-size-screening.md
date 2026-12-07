---
id: PADR-execution-size-screening
title: Screen delivery boundaries independently of execution size
summary: For proposal routing, we separate execution size from the Backlog split decision and confirm cohesive XL work at plan-accept, to preserve one integration boundary, accepting explicit legacy screening and a third-wave checkpoint.
proposal: PROP-intra-spec-wave-orchestration
supersedes: [ADR-proposal-acceptance]
status: draft
created_at: 2026-12-07
---

# [PADR-execution-size-screening] Screen delivery boundaries independently of execution size

## 1. Context & Problem Statement

The same XL value currently describes work to split and blocks Planning. A four-stage migration can require one rollback and one integration owner. Relabeling existing drafts would erase their earlier split signal.

## 2. Decision Drivers

- Preserve legacy draft intent and expose independently shippable outcomes early.
- Permit a cohesive migration while keeping direction confirmation at plan-accept.
- Detect changes to base or review scope before the fourth dependent stage.

## 3. Considered Options

- Decompose every XL draft. Routing stays simple, but a forced split can duplicate contracts and leave intermediate migrations unsafe.
- Screen delivery boundaries in Backlog and confirm a unified XL in Planning (selected). The Host records a screening result and reviewers examine the rollback case.
- Admit every XL and decide splitting in Planning. This simplifies intake, but spends a Planning turn on obvious mixtures and weakens legacy safeguards.

## 4. Decision Outcome

- Execution size counts independent bundles and verified dependency stages. Backlog decides decomposition from task kind and separable outcomes. An unscreened legacy XL retains its block. → `CAP-DLV-proposal-planning` §3 (MUST).
- A cohesive XL reaches plan-accept with one invariant, integration owner, verification and rollback boundary and third-wave checkpoint. Direct acceptance cannot supply this Planning review. → `CAP-DLV-proposal-acceptance` §3 (MUST).
- Before wave four, the orchestrator evaluates drift and remaining whole-spec review and reconciliation scope. → `CAP-DLV-delivery-workflows` §3 (MUST).

Supersedes in part `ADR-proposal-acceptance`: the absence of a size limit for direct acceptance when a cohesive XL requires Planning confirmation.

## 5. Consequences

Large work may stay together when splitting breaks an intermediate state. Missing or ambiguous evidence holds dispatch. A late XL found in Development uses the existing exception and scope authority, preserving completed Planning history.

## 6. Confirmation

Exercise the legacy, mixed, cohesive and late-XL rows in the spike against entry, attach, both acceptance forms and both handoff paths. Inspect the reviewed rationale at the accepted source and repeat the checkpoint after a simulated base move.
