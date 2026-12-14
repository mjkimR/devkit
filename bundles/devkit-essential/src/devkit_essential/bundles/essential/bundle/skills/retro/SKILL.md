---
name: retro
description: >-
  Review the skills, tools and workflow used on a task and decide what is worth
  changing. Use only when the user explicitly invokes $retro or /retro.
---

# Task retrospective

Run only when the user explicitly invokes this skill.
Work inline and reply in conversation. Do not delegate, edit files, file feedback or start follow-up work.

## Scope

- With no argument, review the latest task and the skills and tools actually used on it.
- With a skill, tool or free-form focus, limit the review to that focus in the visible conversation.
- For `start [focus]`, acknowledge the focus and remember it in conversation only. Continue work as usual.
  At the next review, cover the work since start, use any new focus in place of the saved one and end observation.

## Decide what is worth changing

Use visible actions, results, workarounds and corrections. Even on success, look for work a simpler
instruction, default or tool could have saved. Distinguish a tool defect from an isolated usage mistake.
Read a relevant instruction or implementation only if it would change the verdict. Skip routine scans,
reruns and external research. Never read host transcripts.

Group observations by cause. Ask what the smallest change would have prevented, including removing a step.
Drop preferences and hypothetical future needs. If upkeep outweighs the benefit, drop the suggestion.
Keep a real defect even when the fix is costly or unclear.
Grade the remaining findings in order:

- P1 — A concrete defect causes a wrong result, breaks a required safeguard or blocks the task.
- P2 — A small change would clearly reduce a demonstrated risk, repeated work or avoidable cost.
- P3 — A minor inconvenience has a simple local improvement. Safe to skip.

## Reply

Lead with whether a change is worthwhile. For each finding give its grade, a short sanitized example
and the smallest useful action or remaining uncertainty. Label inferred benefits and avoid unmeasured savings claims.
If evidence is incomplete, state the gap and limit conclusions to what is visible.
If the focus has no visible evidence, say so and stop.

If only P3 remains, recommend no change and summarize the minor friction in one line.
If nothing qualifies, say so briefly. End without asking for a decision.
