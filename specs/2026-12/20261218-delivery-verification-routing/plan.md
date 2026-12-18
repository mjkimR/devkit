---
id: PLAN-delivery-verification-routing
spec: SPEC-delivery-verification-routing
---

# Technical Plan: `SPEC-delivery-verification-routing` Verify delegated work and route delivery requests consistently

## 1. Constitution & Invariant Review

No conflicts. Preserve `ADR-proposal-handoff`, `ADR-playbook-retrieval` and `ADR-decision-ledger`.
Medium effort covers two packages with reversible changes and existing authority.

## 2. Architecture Overview & Impact

For `SPEC-delivery-verification-routing`, use one wave because the five boundaries are disjoint. Keep shared
sync, checks and records with the orchestrator. No new feature edges, persistent formats or migration.

- US-1, AC-01/02. The delegation skill compares logical stage records because a temporary index only represents
  working bytes. `CAP-DLV-delivery-roles` owns support comparisons and Host validation of committed ranges.
- US-1, AC-03. The proposal rewrite service uses its relocation plan while source origins are known. Report
  remaining targets through existing unresolved evidence to preserve advisory and JSON handling.
  `CAP-DLV-proposal-handoff` owns this behavior and the post-handoff reference explains manual review.
- US-2, AC-04. The navigator separates diagnostics from idle selection. An immutable local commit keeps inputs
  consistent across edits and ref movement. `CAP-DLV-backlog-and-milestones` owns eligibility and ranking.
- US-2, AC-05. The spec router and distribution guidance use exact retrieval to avoid substitution.
  `CAP-HARN-agent-guidance` owns intake and `CAP-DIST-context-and-playbooks` owns retrieval and authorization.

Maintain affected capability statements and verify against changed sources and regressions in reconciliation.
The delivery and distribution features retain their existing interfaces, domain identifiers and operational recovery.

## 5. Error Handling & Edge Cases

Preserve the checkout on a mismatch, including concurrent edits. Keep unresolved references visible for review,
block uncertain ranking and stop on unavailable exact procedures. Retain current gates and authority.

## 6. Verification & Test Plan

Measure AC-01 and AC-03 by running new regressions before and after production edits.
Run guidance and behavior tests for each task and compare the resulting guidance against the five scenarios.
Run `just lint-check`, `just check`, `just test-affected --base a1d1de043` including selected E2E,
sync, generated, rules and asset hygiene checks. Reuse evidence only for unchanged sources.
