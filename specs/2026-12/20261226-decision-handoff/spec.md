---
id: SPEC-decision-handoff
title: Carry required decision sources into development
summary: Carry the original clauses behind settled decisions from SDD acceptance criteria to the developer who must apply them, even after a restart.
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-HARN-agent-guidance, CAP-DLV-proposal-planning, CAP-DLV-delivery-workflows]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-decision-handoff] Carry required decision sources into development

## 1. Problem Statement & Motivation

**Purpose.** A developer with no Planning history can open the exact clauses that govern an edit and preserve what
people decided without repeating broad discovery for unchanged scope. Optional links or a need to consult the
original planner would miss that goal.

A summary can omit an exception. A developer also cannot recover a reading left in nonbinding proposal notes
(`CAP-DLV-proposal-handoff` §4.2). Link the original clause and the check through the scenario ID.

## 2. User Stories

- **US-1** As a planner I can carry a decision and its exceptions through a spec rewrite.
- **US-2** As a developer I can verify the decision for my edit after a restart and continue independent work
  when a source is missing.

## 3. Non-Goals

**Scope Excluded**

This change leaves search algorithms, embeddings, Scout staffing, persistent agents, SDD session artifacts and
approval gate changes out of scope.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Preserve a freedom across edits

**Given** an SDD task to revise shared delegation guidance, **when** a developer starts without Planning history,
**then** they skip broad discovery and read the originals before editing. Apply `CAP-HARN-agent-guidance#recommended-in-adaptive-development`,
`ADR-adaptive-host-discretion` §4 and `ADR-decision-context` §4.
Report other inputs, the clauses applied and the observed results for Adaptive inline work and one-line delegation.
Both must remain possible without prescribed lookup, accepting variation while retaining the user’s goal,
constraints, decisions, required verification and truthful reporting.
Keep the choice of method and govern delegated work under `CAP-DLV-adaptive-development#governing-documents`.
Independent review catches a later check requiring a delegate name and accepts the optional version.

### [AC-02] Start without transferred criteria

**Given** a direct spec or missing input such as a single-file proposal body, **when** drafting the spec, **then** the
spec author discovers and records the same obligations in §4. For a bugfix, capture the decision during `characterize` and map it at
`plan-tasks`. Read it before an affected reproduction test and preserve Red before the fix. An unrelated typo
needs no lookup. Preserve the original over a summary at the cost of a coverage check. Leave wording open
(`ADR-human-decision-authority` §4, `CAP-DLV-proposal-handoff` §4.2).

### [AC-03] Recover a gap

**Given** a missing, superseded or conflicting clause, **when** work reaches it, **then** pause only the affected
choice. Continue independent work. Route targeted lookup through the Host within Development.
Treat an inaccessible instruction as missing evidence. If the Host recovers the original, resolve covered cases
without asking again. Update the affected criterion, plan and assignment before resuming on verified authority.
For added scope, obtain Host review and fresh authorization, then discover decisions for that scope.

Use `ADR-intent-records` §4. The repair method stays open at the cost of delaying that choice.

Repeat after a restart with the source of an Intent record still unavailable. Follow the current rules, leave
the commitment unchanged and report the gap without claiming the source was read
(`CAP-DOCS-documentation-ownership#missing-source`). Verify that independent work proceeds and no unsupported
departure is made. If a change to the commitment remains unjustified, the Host refers only that effect to the
responsible person with the governing limits, affected parties, cost and options for reversal
(`CAP-DOCS-documentation-ownership#unresolved-authority`).

### [AC-04] Preserve special briefs

**Given** a common brief, **when** briefing `moonshot`, **then** send only goals, outcomes, hard invariants and
settled constraints including sizing. Leave the design open at the cost of giving the designer less context.
Exclude sources and rationale
(`CAP-DLV-proposal-planning#moonshot-brief`). Under explicit `/orchestrate`, retain early dispatch and delegate
longer lookups even at extra cost in time and tokens. Leave quick splitting lookups to the coordinator. Exclude added decision lines when weighing one trivial action against briefing time
(`CAP-HARN-agent-guidance#explicit-orchestration-unchanged`).

### [AC-05] Trace a decision after a restart

**Given** a handed-off feature with two tasks covering different decisions, **when** a developer resumes with
only the Unit and a standalone assignment, **then** follow each task’s `_Requirements:` to the same ID in
`spec.md` §4, `plan.md` §1 and §6. Require the original clause, trigger, protected outcome, accepted cost, open
choices and check to survive the rewrite. Read `ADR-decision-context` §4. Accept a longer brief for relevant decisions and leave reversible means open.
Verify direct work and a delegated edit separately. The brief includes
only applicable readings. Observe a source read before the edit and a passing check afterwards. Exclude a run
that depends on copied Planning history (`CAP-HARN-agent-guidance#no-assumed-isolation`).

### [AC-06] Distinguish a new effect from an unchanged file boundary

**Given** verified coverage for wording in a shared guide, **when** a second edit on the same path introduces
a mandatory delegate field for another entry, **then** withhold that edit, verify the additional effect and
repair the mapping before resuming. Read `ADR-decision-discovery` §4. Spend the additional lookup on the new effect and leave the wording open.
Keep the field optional where the Host may work inline. Check that the
unchanged wording task continues without repeating discovery. A checked choice with no applicable decision
names where the author looked. A missing search result caused by unreadable evidence takes the gap path in AC-03.
