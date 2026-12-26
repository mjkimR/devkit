---
id: ADR-sdd-delegation-depth
title: Judge SDD delegation by its purpose and authority
summary: "For SDD Planning and Development, we remove the fixed delegation depth limit so authorized specialists can coordinate discovery when useful, accepting the possibility of more handoffs."
status: accepted
created_at: 2026-12-26
proposal: SPEC-sdd-delegation-depth
supersedes: [ADR-spec-worktree-orchestrator, ADR-orchestration-stance-as-docs-skill]
---

# [ADR-sdd-delegation-depth] Judge SDD delegation by its purpose and authority

Superseded in part by `ADR-direct-scout-discovery`: the option in §4 to use an intermediary for SDD document discovery.

## 1. Context & Problem Statement

A worker can ask scouts to find governing documents. A specialist could coordinate those searches and
compare the evidence before the worker reviews it. Counting the calls rules out that comparison even
when the assignment, role and platform permit it.

## 2. Decision Drivers

- Assess the benefit of coordination for the actual question.
- Keep one owner accountable for the activity and its evidence.
- Keep each role within its permissions.

## 3. Considered Options

- **Keep the maximum chain.** It bounds handoffs but excludes a specialist on depth alone.
- **Remove the maximum chain (selected).** The owner can weigh another handoff against the value of synthesis.
- **Prescribe a discovery hierarchy.** It permits coordination but adds work even for a single lookup.

## 4. Decision Outcome

The project owner chose to remove the SDD depth limit and judge an intermediate coordinator on its merits.
The number of handoffs alone says little about the value of the evidence they return.

- SDD Planning and Development impose no fixed delegation depth limit. → `ARCH-04-delivery-strategy` §5 (MUST NOT).
- Each handoff stays within the assignment, role contract and platform limits. → `CAP-DLV-delivery-roles#delegation-authority` (MUST).
- SDD guidance keeps its own delegation rules over the shared stance. → `CAP-HARN-agent-guidance#orchestration-stance-as-base` (MUST).

Supersedes in part `ADR-spec-worktree-orchestrator`: the sentence "The deepest chain is Host → activity worker → leaf." in §4 only.

Supersedes in part `ADR-orchestration-stance-as-docs-skill`: the retention of the SDD delegation depth limit in §4 only.

## 5. Consequences

An authorized intermediary can add a handoff. Direct assignments remain available. The change grants no
role additional authority. Leads still require a user request under `ADR-leads-on-request` as revised by
`ADR-orchestrate-fewer-limits`. The separate choices in `ADR-active-orchestrate-delegation` and
`ADR-adaptive-host-discretion` stand.

## 6. Confirmation

`packages/devkit-development/tests/integration/bundles/spec/test_orchestration_base.py` checks the shared
guidance and the worker contracts. Review the activity owner's authority and the scope of each call.
