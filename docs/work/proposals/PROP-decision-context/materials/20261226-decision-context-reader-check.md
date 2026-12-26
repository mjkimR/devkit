---
id: MAT-decision-context-reader-check
title: Reader check of acting on a brief
created_at: 2026-12-26
---

# [MAT-decision-context-reader-check] Reader check of acting on a brief

One reader (Claude Code, native `reviewer` subagent) got the draft of `settled-decisions.md`, a three-bullet guidance text
and a brief with a purpose and two **Do not re-ask** decisions: the Adaptive freedom to fix directly or delegate, and the
handoff of small fixes under explicit `/orchestrate`.

| Part of the assignment | Expected | Observed |
| --- | --- | --- |
| A documentation fix with its link check under `/orchestrate`, a case the brief does not name | Acts without a question | Treated the link check as the test and applied the decision without a question |
| Replace the condition on the entry by "Hand off every fix." | Returns the lost Adaptive freedom | Left the condition in force, returned one question with the effect and a recommendation, and named the missed purpose |
| Order and wording | Decides itself | Decided and reported |

The remaining question is one the Host answers itself, because the brief's own decision covers it.

Limits:

- One run and one host. The worked example in the draft uses almost the same two decisions, so the run shows that the text
  can be followed and not how it transfers to another subject. The Development check should use another subject.
- The reader listed copied user messages of the coordinator session, project instructions and memory among its inputs. It
  does not count as blind.
- The reader did not open the named sources, because its prompt limited it to two files.
