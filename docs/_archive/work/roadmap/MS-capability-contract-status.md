---
id: MS-capability-contract-status
title: Status-marked capability contracts with rule-level evidence
summary: "Makes capability documents status-marked target contracts whose rules carry stable IDs, contract-marker test evidence and computed status, assembled at lookup; done when all nine decomposed proposals are delivered."
status: done
created_at: 2026-12-03
depends_on: []
---

# [MS-capability-contract-status] Status-marked capability contracts with rule-level evidence

## Goal

Advances `ARCH-01-introduction-and-goals` §1.2 (Repository Governance & Deterministic Verification) and §3.1
(Deterministic Execution). Capability documents become status-marked target contracts: each rule has a rule-level ID,
evidence comes from `contract` markers on existing tests, rule status is computed rather than written, and a lookup
assembles the rule with its decisions, evidence and planned marker. An agent then reads one contract for both current
behavior and the accepted direction it must stay compatible with, and evidence gaps become measurable.

## Exit condition

- Every capability rule is addressable by a stable rule-level ID through document resolution and references.
- Contract-marker evidence is validated at test collection in every package suite and is the sole evidence source.
- Planned and partial rules carry visible in-text markers; rule status is computed at lookup with no stored state.
- A rule lookup and a per-area status report are generated on demand, and reconcile checks planned-to-implemented
  rules at item level.
- Existing tests that verify a rule are marked; rules without evidence are reported unverified.
- All nine proposals decomposed from the original draft are delivered.

## Non-goals

- **Scope Excluded**: hand-maintained status documents or status fields; stored status reports, test results or
  per-rule verification SHAs; blocking checks for planned rules without work; writing new tests during evidence
  backfill; usecase-derived status display in the viewer.

## Completion review

Decomposition: confirmed
Direct proposal work: confirmed
