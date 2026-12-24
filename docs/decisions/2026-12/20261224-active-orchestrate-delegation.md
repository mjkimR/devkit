---
id: ADR-active-orchestrate-delegation
title: Active delegation as the only orchestrate behavior
summary: "For the orchestrate skill, we hand off all hands-on work, keep decision-free steps in one unit and define no mode, to restore early parallel delegation, accepting that very small tasks can take longer than inline work."
status: accepted
created_at: 2026-12-24
proposal: SPEC-orchestrate-fast
---

# [ADR-active-orchestrate-delegation] Active delegation as the only orchestrate behavior

## 1. Context & Problem Statement

`ADR-orchestration-stance-as-docs-skill` names aggressive parallel delegation and a lean main context as a driver. Up to
v0.2.1 `orchestrate` had no exception for inline work. Commit `4e1aee5cb` let the coordinator keep small work inline and
recorded no reason. The skill also did not say when to split a task or what the coordinator does while subagents run, so
coordinators read deeply first and handed off late. Comparing the worktree around every single reader added a step for
each subagent.

## 2. Decision Drivers

- Early parallel delegation and a coordinator context free for the plan and decisions.
- Elapsed time, before token cost.
- No handoff that only makes the coordinator re-examine a result.
- One behavior the user does not have to select.
- No review or rework the user did not ask for.

## 3. Considered Options

- **Active delegation without modes** (selected): one behavior to learn, but a very small task can take longer than inline
  work.
- **Keep the inline exception**: quick for small tasks, but the coordinator keeps judging work small enough to do itself.
- **A balanced default with a `fast` or `proactive` mode**: more subagents on request, but argument syntax for a gain
  the timing runs did not show.
- **Numbered levels**: finer control, but the user has to choose a level for each task.
- **A thorough mode**: more verification, but it bundles in review that the user can request directly.
- **Worktree fan-out that accepts merge conflicts**: more concurrent writers, but resolving conflicts adds work and gives
  up one owner per file.

Two timing runs per case informed the choice. Every run returned a correct result. Times are in seconds:

| Task | Arrangement | Run 1 | Run 2 |
| --- | --- | --- | --- |
| Defect with an unknown cause | Investigation and fix split between subagents | 143 | 111 |
| Defect with an unknown cause | One `implementer` for the whole chain | 60 | 47 |
| Defect with an unknown cause | Previous skill text | 34 | 87 |
| Three independent questions | Active delegation | 83 | 110 |
| Three independent questions | Previous skill text | 97 | 86 |
| Three independent questions | About twice as many scouts | 96 | 91 |

The sample is small, and runs of the same case differ by up to 53 seconds. It supports keeping the defect chain in one
unit. It shows no gain from more scouts and does not show that active delegation is faster than the previous text.

## 4. Decision Outcome

We make active delegation the only behavior of `orchestrate`, because it restores the original driver with nothing for the
user to select.

- The coordinator hands off every unit of hands-on work and keeps a closed list of its own actions. →
  `CAP-DIST-essential-bundle#active-delegation` (MUST)
- Steps that need no coordinator decision between them, such as finding a cause, fixing it and checking the fix, stay in
  one unit. → `CAP-DIST-essential-bundle#unit-size` (MUST)
- The coordinator splits a task before deeper reading and sends all ready handoffs together. →
  `CAP-DIST-essential-bundle#early-dispatch` (MUST)
- It takes on no hands-on unit while subagents run. →
  `CAP-DIST-essential-bundle#coordination-while-subagents-run` (MUST)
- The skill has no mode, level or argument syntax. → `CAP-DIST-essential-bundle#plain-invocation` (MUST)
- A user who wants more subagents asks in plain words. →
  `CAP-DIST-essential-bundle#broader-delegation-on-request` (MUST)
- Readers, and writers on a host without native projection, are compared once per concurrent batch. →
  `CAP-DIST-essential-bundle#batch-comparison` (MUST)
- A failed required check gets one repair, which counts as unfinished work and not as rework. →
  `CAP-DIST-essential-bundle#bounded-repair` (MUST)
- Review and rework still start only on request. → `CAP-DIST-essential-bundle#review-timing` (MUST)

## 5. Consequences

- **Positive**: The user gets early delegation without choosing a setting, and a defect chain has no handoff between its
  steps.
- **Negative / Risks**: A very small task can take longer than inline work, and more subagents use more tokens. The owner
  accepts this. A batch comparison cannot name which subagent of the batch made a change.
- **Follow-ups**: If delegated tasks prove slower in regular use, repeat the timing runs with a larger sample before
  changing the rule.

## 6. Confirmation

`bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py` checks the skill text. Review
only: whether a coordinator follows it.
