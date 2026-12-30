---
id: KN-moonshot-baseline
type: method
title: Ground a Moonshot comparison in observed work
summary: A staged replay can measure excerpt selection while overstating savings available in a live workflow.
when:
- Evaluating a proposed workflow change against an assumed starting procedure.
terms:
- Moonshot experiment
- synthetic baseline
- time to first edit
- implementation readiness
---

# [KN-moonshot-baseline] Ground a Moonshot comparison in observed work

Trace the current path before assigning costs to a proposed change.
If an idea already exists in part, isolate the missing behavior and check its use.
Preserve other work in each mixed tool call when estimating removable calls.

In four annotated tasks, merging selected excerpts saved 27.4% against a staged fixture.
Grouping full windows already reached the same read count. The fixture supplied the applicable ranges.
In a separate observed handoff, all three reads also carried other work.
A recent-response filter saved 166 of 78,798 tool-output tokens without eliminating a call.

Report benchmark success, incremental benefit and adoption cost separately.
These measurements use different denominators and do not establish a speedup to the first edit.

Evidence: `MAT-disclosure-fixture` | Corrected comparison | 8a9cc2767 | 2026-12-30 | Four annotated tasks
Evidence: `MAT-disclosure-fixture` | Baseline limits | 8a9cc2767 | 2026-12-30 | Manual source selection
Evidence: `MAT-handoff-observations` | Replay against the trace | 5879ca31e | 2026-12-30 | One raw trace with mixed calls
