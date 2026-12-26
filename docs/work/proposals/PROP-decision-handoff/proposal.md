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
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md:36,77–85`).
Can a required reading tied to a specific edit prevent that loss?

## 2. Technical Spike Questions

- Which evidence lets a developer distinguish unchanged scope from a new effect on the same file?
- After a restart, can an existing task reference recover the exact clause and check without copying decision text?

## 3. Proposed Design & Impact

Planning owns discovery. For each applicable decision, put the trigger, protected outcome, accepted cost, open choices,
original clause and required check in a proposal acceptance criterion. Require reading before the affected edit.
Use a full ID and rule slug or section, or a stable reference to an explicit user instruction.
The original remains authoritative.

Verify each criterion in the drafted spec. Map its ID to readings in the finished `plan.md` §1 and checks in §6.
Use `tasks.md` requirements to give each developer only the applicable readings under **Do not re-ask**.
Revise lookup guidance to allow verified Planning evidence for unchanged scope and effects.
Keep overlap, architecture, independent review and diff-based impact checks.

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

**Given** a direct spec or missing input such as a single-file proposal body, **when** drafting the spec, **then** the spec author discovers and
records the same obligations. For bugfixes, map them at `plan-tasks`. An unrelated typo needs no lookup.

### [AC-03] Recover a gap

**Given** a missing, superseded or conflicting clause, **when** work reaches it, **then** pause only the affected
choice. Continue independent work. Route targeted lookup through the Host within Development.
Resume on verified authority. For added scope, obtain Host review and fresh authorization, then discover decisions
for that scope.

### [AC-04] Preserve special briefs

**Given** a common brief, **when** briefing `moonshot`, **then** send only goals, outcomes, hard invariants and
settled constraints including sizing. Exclude sources and rationale
(`CAP-DLV-proposal-planning#moonshot-brief`). Under explicit `/orchestrate`, retain early dispatch and delegate
longer lookups. Exclude added decision lines when weighing one trivial action against briefing time
(`CAP-HARN-agent-guidance#explicit-orchestration-unchanged`).

## 5. Non-Goals

**Scope Excluded**

This proposal leaves search algorithms, embeddings, Scout staffing, persistent agents, session artifacts and
approval gate changes out of scope.

## 6. Lifecycle & Retirement Criteria

After acceptance and authorized handoff, verify the criteria against the rewritten spec before implementation.
On rejection, retire the draft through Backlog and preserve lasting decisions and open feedback.
