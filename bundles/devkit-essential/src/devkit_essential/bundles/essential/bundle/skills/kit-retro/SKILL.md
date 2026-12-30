---
name: kit-retro
description: >-
  Reviews the skills, tools and workflow used on a task for worthwhile changes.
  Use only when the user explicitly invokes $kit-retro or /kit-retro.
---

# Task retrospective

Run only when the user explicitly invokes this skill.
Work inline and reply in conversation.
Do not delegate, edit files, file feedback or start follow-up work.

## 1. Set scope

For `start [focus]`, acknowledge the focus and keep it in conversation only.
Resume normal work until the next review.
At that review, cover work since start, replace the saved focus if given a new one and end observation.

Otherwise, with no argument, review the latest task and the skills and tools actually used.
With a skill, tool or free-form focus, limit the review to it in the visible conversation.
If no visible evidence covers the focus, say so and stop.

## 2. Assess evidence

Use visible actions, results, workarounds and corrections.
Distinguish tool defects from isolated usage mistakes.
Even on success, look for work a simpler instruction, default or tool could have saved.
Read instructions or implementation only if that would change the verdict.
Skip routine scans, reruns and external research.
Never read host transcripts.

Group observations by cause.
Find the smallest change that could have prevented each problem, including removing a step.
Drop preferences and hypothetical future needs.
Drop suggestions whose upkeep outweighs their benefit.
Keep real defects even if the fix is costly or unclear.

## 3. Reply

Lead with whether a change is worthwhile.
State any evidence gaps and limit conclusions to visible evidence.
Report findings in order:

- P1 — A concrete defect causes a wrong result, breaks a required safeguard or blocks the task.
- P2 — A small change would clearly reduce a demonstrated risk, repeated work or avoidable cost.
- P3 — A minor inconvenience has a simple local fix. Safe to skip.

Give each finding's grade, a brief sanitized example and the smallest useful action or remaining uncertainty.
Label inferred benefits and avoid unmeasured savings claims.

If only P3 remains, recommend no change and summarize the friction in one line.
If nothing qualifies, say so briefly.
End without asking for a decision.
