---
id: PROP-orchestration-intent
title: Protect the different promises of Adaptive development and explicit orchestration
summary: "Record why Adaptive development leaves delegation to the Host and why explicit /orchestrate delegates even small units. Test both decisions against the same edits to shared guidance."
status: draft
created_at: 2026-12-25
target_area: behavior/capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-human-decisions
depends_on: [PROP-feature-intent, SPEC-purpose-grouped-docs]
boundaries:
  owns:
    - docs/
    - packages/devkit-development/tests/
    - bundles/devkit-essential/tests/
  excludes:
    - packages/devkit-development/src/
    - bundles/devkit-essential/src/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-orchestration-intent] Protect the different promises of Adaptive development and explicit orchestration

## 1. Background & Hypothesis

A user asking for a small fix in Adaptive development leaves the Host free to do the work directly.
A user invoking `/orchestrate` for the same fix chooses active delegation, even when a handoff takes
longer. Both runs can return the correct patch and still leave the user with different experiences.

`ADR-adaptive-host-discretion` lines 37–55 protect the Host's choice of pattern, reviewers and worktrees.
The user can still specify a pattern. Permissions, required checks and protection of unfinished work bind
every assignment (`CAP-DLV-adaptive-development#host-discretion` and
`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md:3-28`).

`ADR-active-orchestrate-delegation` and `ADR-orchestrate-fewer-limits` lines 39–56 retain early handoff
and a single owner per file. They leave room for judgment about repairs, lookups and nesting. A writer's
actual changes still need checking. The skill spells out the exceptions to handing off work
(`CAP-DIST-essential-bundle#active-delegation` and
`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md:86-110,138-148,161-163`).

Existing checks examine the wording of each skill and the shared stance
(`packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py:128-160` and
`bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py:51-57,95-106`).
They provide evidence about instructions. A run showing the agent's choices needs separate evidence.

**Hypothesis.** Two linked Intent records and paired regression cases will expose a change that takes
away either user's choice, even when each individual edit looks like a reasonable simplification.

## 2. Technical Spike Questions

- **Q1.** Which expectations follow from the accepted decisions, which are implementation choices and
  which still need a human decision? Can a reader tell the difference starting at either skill?
- **Q2.** Which outcomes can a repeatable test establish from the shipped text? What observation of an
  actual handoff, write or verification step would establish the rest?
- **Q3.** Can review attribute a change in shared guidance to every affected feature while respecting
  the narrower limits of an assignment or workflow (`CAP-HARN-agent-guidance#orchestration-stance-as-base`)?

## 3. Proposed Design & Impact

Use the format from `PROP-feature-intent` and the homes from `SPEC-purpose-grouped-docs` to publish
real devkit records for both features. Capture the cost each accepts, the discretion it protects and
the limits of that discretion. Link the governing decisions and current rule owners. Identify any
unconfirmed expectation separately so a test cannot turn an assumption into policy.

Run the same small defect from diagnosis to a verified fix under both entries. Give the host subagents
and require no intervening decision. Record who found the cause, edited the file and ran the check.

| Case | Adaptive development | Explicit `/orchestrate` |
| --- | --- | --- |
| Small fix with its test | Direct work and delegation both pass. | One implementer gets diagnosis, fix and check together. |
| Two changes to the same file in one worktree | Serialize writers. One agent commits after the others stop. | Serialize writers and check each result. |
| Separate worktrees permitted | The Host may isolate overlapping edits or run them in sequence. | Keep one owner per file. Separate worktrees alone grant no exception. |
| Additional worktrees forbidden | Respect the limit and serialize overlapping edits. | Keep the handoffs and serialize overlapping edits. |

For explicit orchestration, retain planning, decisions, integration, communication and quick lookups
needed to split work. Test one trivial action whose brief would take longer than the action. It may
stay inline unless delegation or independent verification is required. Several such actions together
go to a delegate. Replace a missing role with an available substitute under the same limits and report
the change. With no subagents, report that limitation and work directly where authorized.

## 4. Lifecycle & Retirement Criteria

Pair each record with regression cases and evidence from the two runs. In a test copy, edit the shared
stance to favor delegation, then make every Adaptive fix require it. Separately widen the trivial-action
exception until a whole small fix stays inline. Compare each cumulative result with the last human
decision. Review should name the first lost choice, its owner and the affected case in each sequence.
A change to grouping independent assignments that preserves both choices should pass without escalation.

**Non-goals.** Preserve the shipped delegation behavior and existing SDD precedence. Exclude new
workflow gates, mandatory reviews, fixed repair counts and any attempt to make the two entries uniform.
