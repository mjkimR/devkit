---
id: ADR-execution-size-screening
title: Treat execution size as an advisory estimate that gates nothing
summary: "For proposal routing, we treat size as an advisory bundle/wave estimate and remove every size-driven gate, keeping recorded split decisions, to let cohesive large work and parallel execution through, accepting that splits rest on screening and the user's decision."
proposal: SPEC-execution-size-xl-screening
status: accepted
created_at: 2026-12-07
---

# [ADR-execution-size-screening] Treat execution size as an advisory estimate that gates nothing

## 1. Context & Problem Statement

An XL label currently means "split before Planning" and blocks Planning entry, attach and direct acceptance. A four-stage migration can still have one integration owner and one safe rollback. `size` is a rough estimate, and none of its gates protects against a concrete failure with a meaningful consequence (`MAT-size-restriction-inventory`). The direct-path XL refusal already contradicts `ADR-proposal-acceptance`, which rejected a size limit.

## 2. Decision Drivers

Trust workers and orchestrators to adjust estimates; encourage parallel execution; keep checks only where they prevent a concrete failure (repository guardrail principle); keep the split signal for genuinely independent goals.

## 3. Considered Options

- Decompose every XL (today). This forces coordinated migrations into several acceptance and rollback decisions on an estimate alone.
- Screen XL in Backlog and confirm a cohesive XL with a Unified XL packet at plan-accept. This admits cohesive work but adds a screen field, a packet grammar, reason codes and a workflow extension point, all keyed to an estimate.
- Treat size as advisory and remove every size gate, keeping `needs_decompose` (selected). This removes estimate-driven friction and keeps the recorded split decision.

## 4. Decision Outcome

- `size` is an advisory bundle/wave estimate that the Host, a planning worker or an orchestrator may revise; no lifecycle step reads it. → `CAP-DLV-proposal-planning` §3 (MUST NOT gate).
- Splitting rests on the Host's Backlog screen for mixed task kinds or independently shippable goals, the user's decision and the recorded `needs_decompose: true`, whose refusals stay. → `CAP-DLV-proposal-planning` §3 (SHOULD screen; MUST keep the `needs_decompose` refusals).
- Development continues without a hold when the verified task graph outgrows the estimate. → `CAP-DLV-delivery-workflows` §3 (MUST).

## 5. Consequences

A cohesive large change goes through one ordinary Planning and one rollback boundary, and its design states the invariant, split cost and rollback in normal review. A mis-sized or mixed draft is caught by the screen and Planning review instead of a threshold. Legacy labels keep their old meaning until someone revises them; spec-next still orders by size.

## 6. Confirmation

An XL draft and a malformed size start Planning, attach and pass direct acceptance like any other draft. `needs_decompose: true` is still refused at attach, plain and composed plan-accept, both handoffs and direct acceptance. A Planning return marked `needs_decompose: true` reaches `collect-feedback`. Bundle guidance tests assert that no eligibility rule reads size.
