---
id: PADR-spec-worktree-orchestrator
title: One orchestrator per spec worktree
summary: For concurrent work within a spec, we give one orchestrator exclusive control of disjoint leaf assignments in its worktree, to verify one combined result, accepting serial execution when writer scope cannot be established.
proposal: PROP-intra-spec-wave-orchestration
status: draft
created_at: 2026-12-07
---

# [PADR-spec-worktree-orchestrator] One orchestrator per spec worktree

## 1. Context & Problem Statement

Independent consumers of a verified interface can be edited concurrently. Giving each consumer a branch introduces integration work inside a spec whose checks and rollback boundary already belong together. In a shared checkout an aggregate diff cannot identify which leaf wrote a sibling's path.

## 2. Decision Drivers

- Preserve one accountable owner for the combined checkout, index and checks.
- Make accidental cross-writes detectable before dependent work begins.
- Keep the two-level delegation ceiling and existing approval authority.

## 3. Considered Options

- Separate worktrees for each leaf. Each diff has a writer, at the cost of setup, retention and merge decisions for each assignment.
- One spec worktree with supervised disjoint leaves (selected). Shared contracts can be verified once per wave. Parallel writes depend on enforceable or independently observable writer boundaries.
- One writer throughout. Attribution is straightforward, but independent consumers wait for one another. This remains the fallback.

## 4. Decision Outcome

- One spec activity has one worktree and one orchestrator. The activity worker orchestrates in local-orchestrated mode and the Host orchestrates in direct mode. → `ARCH-04-1-ecosystem-boundaries` §4 (MUST).
- The orchestrator alone dispatches disjoint writing leaves and verifies their combined state. A leaf has no delegation or Git write authority. → `CAP-DLV-delivery-roles` §4.1 (MUST).
- The deepest chain is Host → activity worker → leaf. Independent reviews use sibling leaf calls from the orchestrator. → `ARCH-04-delivery-strategy` §5 (MUST).

`ADR-worktree-isolated-parallel-workers` governs concurrent **adaptive** writers, including nested adaptive writers. Its separate-worktree clause stays in force for every such writer. This decision scopes shared-checkout execution to leaves of the same SDD spec. Independently scheduled specs retain separate worktrees. No clause of the adaptive decision changes.

## 5. Consequences

The orchestrator retains shared records, generators and wave commits. If the host cannot confine or attribute concurrent edits, the orchestrator serializes the writers and compares each before/after state. A missing return can delay the entire wave. The Host retains acceptance, integration and lifecycle authority.

## 6. Confirmation

Review the host capability and a disjoint two-consumer pilot. Introduce a write into a sibling's assigned file, verify the wave stops before formatting, and repeat with an emulated host and one writer at a time. Confirm that a leaf cannot commission a reviewer and that the final independent reviews inspect the combined spec.
