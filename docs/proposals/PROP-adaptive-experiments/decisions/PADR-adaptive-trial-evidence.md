---
id: PADR-adaptive-trial-evidence
title: Evidence for retaining an adaptive experiment
summary: For uncertain implementation choices in adaptive development, we compare locally verified candidates against a recoverable result and revisit the method when evidence changes, to avoid misleading gains, accepting extra work for discriminating trials.
proposal: PROP-adaptive-experiments
# supersedes: [ADR-<slug>]   # write Supersedes in part `ADR-<slug>`: <the replaced clauses>. in Decision Outcome
status: draft
created_at: 2026-12-18
---

# [PADR-adaptive-trial-evidence] Evidence for retaining an adaptive experiment

## 1. Context & Problem Statement

A faster search that omits files is an incorrect result. Even a correct search may miss the target
if most time goes into a stage the agent has ignored. Repair guidance alone misses that case.

## 2. Decision Drivers

- Preserve the strongest reproducible result while trying uncertain changes.
- Transfer useful upstream knowledge without assuming the same workload or authority.
- Redirect work while further evidence can still change the outcome.

## 3. Considered Options

- Keep bounded repair alone. A passing command below target need never trigger investigation.
- Require a separate research phase. A fixed phase adds work for clear fixes and misses later evidence.
- Extend implementation decisions in place (selected). The Host pays comparison costs when a choice
  remains open and can act on observations at any point.

## 4. Decision Outcome

Use the existing evidence reference to guide each uncertain choice. A local comparison can expose
costs or failures hidden by an upstream benchmark.

- Uncertain choices invite open-source investigation. → `CAP-DLV-adaptive-development` the **Upstream investigation** draft (SHOULD).
- The upstream mechanism informs a testable local prediction. → `CAP-DLV-adaptive-development` the **Local prediction** draft (SHOULD).
- Code and dependency reuse depend on verified suitability and authorization. → `CAP-DLV-adaptive-development` the **Reuse eligibility** draft (MUST).
- A trial targets the least costly evidence that can change a choice. → `CAP-DLV-adaptive-development` the **Trial selection** draft (SHOULD).
- A trial protects the strongest verified version at risk. → `CAP-DLV-adaptive-development` the **Recoverable result** draft (MUST).
- A gain requires comparable evidence under the original constraints. → `CAP-DLV-adaptive-development` the **Comparable gains** draft (MUST).
- Each trial ends at its own bound. → `CAP-DLV-adaptive-development` the **Trial limit** draft (MUST).
- A shortfall prompts a distinct useful investigation when affordable. → `CAP-DLV-adaptive-development` the **Method revision** draft (SHOULD).
- Selection keeps the strongest verified result in use, preserving an eligible incumbent on uncertainty. → `CAP-DLV-adaptive-development` the **Candidate selection** draft (MUST).
- Final selection leads to representative use or an explicit verification gap. → `CAP-DLV-adaptive-development` the **Retained result check** draft (MUST).

## 5. Consequences

Comparisons can cost extra runs and local storage. If a safe comparison is unavailable,
the Host can still investigate read-only and explain which improvement remains unverified.

## 6. Confirmation

Review only for agent judgment. Replay the search, interruption, bounded stop and direct change
scenarios in `UC-advance-an-idea` against deployed guidance. Bundle integration tests verify delivery.
