---
id: ADR-project-steering-reading
title: Read project Steering before framing design options
summary: For direction setters, we read all project topics before framing designs, to include goals that relevance filtering could miss, accepting one full read per fresh design context.
proposal: SPEC-project-steering-reading
supersedes: [ADR-adaptive-host-discretion, ADR-decision-context]
status: accepted
created_at: 2026-12-26
---

# [ADR-project-steering-reading] Read project Steering before framing design options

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
- Recommend the read in Adaptive. This preserves scheduling freedom but allows a
  designer to define success before seeing a project goal.
- Require the full project read at design triggers in both approaches (selected).
  Each fresh deciding context pays for the read. Routine implementation stays lightweight.

## 4. Decision Outcome

Use the project collection directly so the first design alternatives account for all
project goals. Existing local sources and the summary provider retain their own scopes.

- One flat collection holds project goals. → `CAP-DOCS-document-model` the **Project Steering topics** draft (MUST).
- SDD planners and agents making design choices read the whole collection before framing options. → `CAP-HARN-agent-guidance` the **SDD design reading** draft (MUST).
- Reuse depends on fresh sources in the same context. → `CAP-HARN-agent-guidance` the **Reading reuse** draft (MUST).
- Human authority still follows the commitment. → `CAP-DOCS-documentation-ownership#protected-changes` (MUST).

The project owner chose this timing for all future Adaptive tasks. A missed goal is
a possible loss. The owner expressly made this one exception to the certain-loss test
so that project direction can inform success criteria and the first experiment.

Supersedes in part `ADR-adaptive-host-discretion`: the Host's freedom to delay the full project Steering read past the outset of a delegated outcome or the framing of a new or reopened design in an outcome or specific action, and the certain-loss test for this reading order alone.

Supersedes in part `ADR-decision-context`: the recommendation in §4 on Adaptive discovery only for reading active project Steering before setting direction.

- For a delegated outcome the direction setter reads all active project Steering before defining success, framing options or choosing the first experiment. → `CAP-DLV-adaptive-development` the **Adaptive design input** draft (MUST).
- A specific action triggers this read only before a new or reopened design choice. → `CAP-DLV-adaptive-development` the **Specific action design** draft (MUST).
- Each fresh designer reads all active topics before design, including after transfer or loss of context. → `CAP-HARN-agent-guidance` the **Fresh reading** draft (MUST).
- The Host retains all other choices of orchestration and order. → `CAP-DLV-adaptive-development` the **Order outside design reading** draft (MAY).
- Other settled-decision methods remain recommendations in Adaptive. → `CAP-HARN-agent-guidance` the **Adaptive recommendations outside Steering** draft (SHOULD).

## 5. Consequences

Each independent designer pays for the whole collection and freshness checks. Keep topics
short and point to details in background. A later cap would need representative evidence.
General discovery stays optional in Adaptive. Scoped sources require no transfer.

## 6. Confirmation

Replay the proposal scenarios with delegated and routine work. Inspect synchronized entry
guidance, compare choice and context output, and review actual reading order in walkthroughs.
