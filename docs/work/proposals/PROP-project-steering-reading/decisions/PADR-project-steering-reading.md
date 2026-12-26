---
id: PADR-project-steering-reading
title: Read project Steering before framing design options
summary: For direction setters, we read all project topics before framing designs, to include goals that relevance filtering could miss, accepting one full read per fresh design context.
proposal: PROP-project-steering-reading
supersedes: [ADR-adaptive-host-discretion, ADR-decision-context]
status: draft
created_at: 2026-12-26
---

# [PADR-project-steering-reading] Read project Steering before framing design options

## 1. Context & Problem Statement

A designer may exclude a goal by judging relevance before seeing it. Background summaries
cover different files. Reading all local values for every task adds unrelated context.

## 2. Decision Drivers

- Every project goal reaches the person or agent framing the design.
- Routine work remains inexpensive and scoped sources retain their authority.
- The Host retains control of orchestration outside any explicit exception.

## 3. Considered Options

- Keep summary selection alone. It misses goals outside background.
- Load all roots for every role. This repeats unrelated material on settled tasks.
- Read the flat project collection on design triggers (selected). Each deciding context
  pays the full read. The force of the Adaptive trigger awaits the owner.

## 4. Decision Outcome

Use the project collection directly so the first design alternatives account for all
project goals. Existing local sources and the summary provider retain their own scopes.

- One flat collection holds project goals. → `CAP-DOCS-document-model` the **Project Steering topics** draft (MUST).
- SDD planners and agents making design choices read the whole collection before framing options. → `CAP-HARN-agent-guidance` the **SDD design reading** draft (MUST).
- Reuse depends on fresh sources in the same context. → `CAP-HARN-agent-guidance` the **Reading reuse** draft (MUST).
- Human authority still follows the commitment. → `CAP-DOCS-documentation-ownership#protected-changes` (MUST).

The following proposed exception and the two partial replacements depend on an explicit
owner decision. The risk of missing a goal alone does not meet the current certain-loss
test. If timing stays advisory, remove the supersessions and use recommendations.

Supersedes in part `ADR-adaptive-host-discretion`: the freedom to delay reading project Steering beyond the start of a delegated outcome or any new or reopened design choice within an outcome or a specific action, and the certain-loss requirement for this reading order alone.

Supersedes in part `ADR-decision-context`: the optional nature of Adaptive discovery solely for reading project Steering at a delegated outcome or design choice.

- Read project goals before defining success or starting experiments and refresh before new design choices, including after transfer. → `CAP-DLV-adaptive-development` the **Adaptive design input** draft (MUST).
- A specific action triggers reading only on design judgment. → `CAP-DLV-adaptive-development` the **Specific action design** draft (MUST).
- Other ordering choices stay with the Host. → `CAP-DLV-adaptive-development` the **Order outside design reading** draft (MAY).

## 5. Consequences

Each independent designer pays for the whole collection and freshness checks. Keep topics
short and point to details in background. A later cap would need representative evidence.
General discovery stays optional in Adaptive. Scoped sources require no transfer.

## 6. Confirmation

Replay the proposal scenarios with delegated and routine work. Inspect synchronized entry
guidance, compare choice and context output, and review actual reading order in walkthroughs.
