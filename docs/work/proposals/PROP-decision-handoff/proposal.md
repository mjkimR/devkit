---
id: PROP-decision-handoff
title: Carry required decision sources into development
summary: "Carry the original clauses behind settled decisions from SDD acceptance criteria to the developer who must apply them, even after a restart."
status: reviewing
created_at: 2026-12-26
target_area: behavior/capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-decision-discovery
boundaries:
  owns:
    - docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    - docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    - docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-tasks/SKILL.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md
    - packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py
  excludes:
    - docs/decisions/records/
    - packages/devkit-development/src/devkit_spec/features/proposals/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-decision-handoff] Carry required decision sources into development

**Purpose.** A developer with no Planning history can open the exact clauses that govern an edit and preserve what
people decided without repeating broad discovery for unchanged scope. Optional links or a need to consult the
original planner would miss that goal.

## 1. Background & Hypothesis

At `28596e6c7`, bundle handoff puts Acceptance Criteria in `spec.md` §4. Proposed Design & Impact becomes nonbinding
Carried Proposal Notes (`CAP-DLV-proposal-handoff` §4.2).
See `packages/devkit-development/src/devkit_spec/features/proposals/services/body.py:148` and
`packages/devkit-development/src/devkit_spec/features/proposals/usecases/specs.py:139–172`.

A brief names decisions and sources. Review looks beyond it because a summary can omit an exception
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md:37–42,78–86`).
Can a required reading tied to a specific edit prevent that loss?

## 2. Technical Spike Findings

A file alone cannot bound reuse. A wording change to a shared guide can preserve an Adaptive option while a
mandatory field in that same guide removes it. Compare the entry, actor, choice and combined effect with the
criterion, including constraints that other tasks or unchanged checks impose.

A task already points to a scenario through `_Requirements: AC-01_`. A developer can follow that ID through the
finished plan to the governing clause and the check. A brief alone cannot prove that anyone opened the source.
The reader in `MAT-decision-context-reader-check` could not open it.

## 3. Proposed Design & Impact

### Planning decisions

Use the existing Acceptance Criteria section for each choice a settled decision governs. Planning discovers the
decision. The scenario names the trigger, protected outcome, accepted cost, open choices, original clause to read
before editing and observable check. A full ID plus a section or rule identifies a clause. A task instruction needs
a stable reference the recipient can open. A summary, policy approval or inaccessible conversation cannot replace
the original (`ADR-human-decision-authority` §4 and `ADR-intent-records` §4).

The spec author verifies coverage before and after rewriting §4. Keep the scenario ID, including through any
promotion of a proposal decision to an ADR. For each affected scenario, link the ID to the reading in `plan.md`
§1 and the check in §6. Use `tasks.md` requirements to select the applicable readings. A direct developer follows
those links. A caller gives a developer the same applicable readings under **Do not re-ask** and
checks that the developer may open them. Include the trigger, decision, cost, latitude and check so the brief stands alone.

Reuse verified discovery for covered implementation decisions. Check current authority and compare actual effects
before the edit and on resumption. Revisit only uncovered choices, including a new effect within an approved file.
Preserve overlap and architecture checks, independent review beyond the brief and reconciliation against the diff.

## 4. Acceptance Criteria

### [AC-01] Preserve a freedom across edits

**Given** an SDD task to revise shared delegation guidance, **when** a developer starts without Planning history,
**then** they skip broad discovery and read the originals before editing. Apply `CAP-HARN-agent-guidance#recommended-in-adaptive-development`,
`ADR-adaptive-host-discretion` §4 and `ADR-decision-context` §4.
Report other inputs, the clauses applied and the observed results for Adaptive inline work and one-line delegation.
Both must remain possible without prescribed lookup, accepting variation while retaining the user’s goal,
constraints, decisions, required verification and truthful reporting.
Independent review catches a later check requiring a delegate name and accepts the optional version.

### [AC-02] Start without transferred criteria

**Given** a direct spec or missing input such as a single-file proposal body, **when** drafting the spec, **then** the
spec author discovers and records the same obligations in §4. For a bugfix, capture the decision during `characterize` and map it at
`plan-tasks`. Read it before an affected reproduction test and preserve Red before the fix. An unrelated typo
needs no lookup.

### [AC-03] Recover a gap

**Given** a missing, superseded or conflicting clause, **when** work reaches it, **then** pause only the affected
choice. Continue independent work. Route targeted lookup through the Host within Development.
Treat an inaccessible instruction as missing evidence. If the Host recovers the original, resolve covered cases
without asking again. Update the affected criterion, plan and assignment before resuming on verified authority.
For added scope, obtain Host review and fresh authorization, then discover decisions for that scope.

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
longer lookups. Exclude added decision lines when weighing one trivial action against briefing time
(`CAP-HARN-agent-guidance#explicit-orchestration-unchanged`).

### [AC-05] Trace a decision after a restart

**Given** a handed-off feature with two tasks covering different decisions, **when** a developer resumes with
only the Unit and a standalone assignment, **then** follow each task’s `_Requirements:` to the same ID in
`spec.md` §4, `plan.md` §1 and §6. Require the original clause, trigger, protected outcome, accepted cost, open
choices and check to survive the rewrite. Verify direct work and a delegated edit separately. The brief includes
only applicable readings. Observe a source read before the edit and a passing check afterwards. Exclude a run
that depends on copied Planning history (`CAP-HARN-agent-guidance#no-assumed-isolation`).

### [AC-06] Distinguish a new effect from an unchanged file boundary

**Given** verified coverage for wording in a shared guide, **when** a second edit on the same path introduces
a mandatory delegate field for another entry, **then** withhold that edit, verify the additional effect and
repair the mapping before resuming. Keep the field optional where the Host may work inline. Check that the
unchanged wording task continues without repeating discovery. A checked choice with no applicable decision
names where the author looked. A missing search result caused by unreadable evidence takes the gap path in AC-03.

## 5. Non-Goals

**Scope Excluded**

This proposal leaves search algorithms, embeddings, Scout staffing, persistent agents, SDD session artifacts and
approval gate changes out of scope.

## 6. Lifecycle & Retirement Criteria

After acceptance and authorized handoff, verify the criteria against the rewritten spec before implementation.
On rejection, retire the draft through Backlog and preserve lasting decisions and open feedback.
