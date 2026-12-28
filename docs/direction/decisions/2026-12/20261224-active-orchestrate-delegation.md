---
id: ADR-active-orchestrate-delegation
title: Active delegation as the only orchestrate behavior
summary: "For the orchestrate skill, we hand off all hands-on work, keep decision-free steps in one unit and define no mode, to restore early parallel delegation, accepting that very small tasks can take longer than inline work."
status: accepted
created_at: 2026-12-24
proposal: SPEC-orchestrate-fast
---

# [ADR-active-orchestrate-delegation] Active delegation as the only orchestrate behavior

Superseded in part by `ADR-orchestrate-fewer-limits`: the clauses "Readers, and writers on a host without native projection, are compared once per concurrent batch" and "A failed required check of a change gets one repair" as fixed limits only; a repair stays unfinished work and not rework.

## 1. Context & Problem Statement

`ADR-orchestration-stance-as-docs-skill` names aggressive parallel delegation and a lean main context as a driver. Up
to v0.2.1 `orchestrate` had no exception for inline work. Commit `4e1aee5cb` let the coordinator keep small work
inline when a brief would duplicate it, without weighing that against the driver. The skill also did not say when to
split a task or what the coordinator does while subagents run, so coordinators read deeply first and handed off late.
Comparing the worktree around every single reader added a step for each subagent.

## 2. Decision Drivers

- Early parallel delegation and a coordinator context free for the plan and decisions.
- Elapsed time, before token cost.
- No handoff that only makes the coordinator re-examine a result.
- One behavior the user does not have to select.
- No review or rework the user did not ask for.

## 3. Considered Options

- **Active delegation without modes** (selected): one behavior to learn, but a very small task can take longer than
  inline work.
- **Keep the inline exception**: quick for small tasks, but the coordinator keeps judging work small enough to do
  itself.
- **A balanced default with a `fast` or `proactive` mode**: more subagents on request, but argument syntax to learn,
  and once the default delegates actively the owner no longer needs it.
- **Numbered levels**: finer control, but the user has to choose a level for each task.
- **A thorough mode**: more verification, but it bundles in review that the user can request directly.
- **Worktree fan-out that accepts merge conflicts**: more concurrent writers, but integration stays serial and
  semantic conflicts surface only after the merge.

Headless timing runs with two runs per case informed the choice. Every run returned a correct result. Times are in
seconds:

| Task | Skill text | Run 1 | Run 2 |
| --- | --- | --- | --- |
| Defect with an unknown cause | Previous text | 34 | 87 |
| Defect with an unknown cause | Draft with active delegation | 143 | 111 |
| Defect with an unknown cause | Draft in the rejected `fast` mode | 60 | 47 |
| Defect with an unknown cause | Accepted design | 96 | 111 |
| Three independent questions | Previous text | 97 | 86 |
| Three independent questions | Draft with active delegation | 83 | 110 |
| Three independent questions | Draft in the rejected `fast` mode | 96 | 91 |
| Three independent questions | Accepted design | 137 | not run |

In both `fast` runs on the defect the coordinator found the cause within its quick lookups and handed off only the
fix; no rule specific to that mode was used. The 34-second run used no subagent. The sample is small, and runs of the
same case differ by up to 53 seconds. It shows no gain from about twice as many scouts, and it does not show that
active delegation is faster than the previous text: on this small defect it was slower. In the 137-second run two
scouts stopped at a role file the test repository lacked and were started again.

## 4. Decision Outcome

We make active delegation the only behavior of `orchestrate`, because it restores the original driver with nothing for
the user to select.

- The coordinator hands off every unit of hands-on work and keeps a closed list of its own actions. →
  `CAP-DIST-essential-bundle#active-delegation` (MUST)
- Dependent steps that need no coordinator decision between them, such as finding a cause, fixing it and checking the
  fix, stay in one unit. → `CAP-DIST-essential-bundle#unit-size` (MUST)
- The coordinator splits a task before deeper reading and sends all ready handoffs together. →
  `CAP-DIST-essential-bundle#early-dispatch` (MUST)
- It takes on no hands-on unit while subagents run. →
  `CAP-DIST-essential-bundle#coordination-while-subagents-run` (MUST)
- The skill has no mode, level or argument syntax. → `CAP-DIST-essential-bundle#plain-invocation` (MUST)
- A user who wants more subagents asks in plain words. →
  `CAP-DIST-essential-bundle#broader-delegation-on-request` (MUST)
- Readers, and writers on a host without native projection, are compared once per concurrent batch. →
  `CAP-DIST-essential-bundle#batch-comparison` (MUST)
- A failed required check of a change gets one repair, which counts as unfinished work and not as rework. →
  `CAP-DIST-essential-bundle#repair-of-failed-checks` (MUST)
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
