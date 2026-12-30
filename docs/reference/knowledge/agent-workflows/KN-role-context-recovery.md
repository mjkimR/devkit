---
id: KN-role-context-recovery
type: case
title: "When shorter role instructions cost an extra read"
summary: "A development context replay separates preserving required passages from detecting when a worker needs the full guide."
when:
- Estimating input token savings from role-specific development instructions.
- Checking whether a delegated agent can recover omitted rules when an unexpected exception arises.
terms:
- role context
- shorter worker instructions
- progressive disclosure
- full context reload
- exception detection
---

# [KN-role-context-recovery] When shorter role instructions cost an extra read

Separate formatting savings from the value of deferring rules.
In a seven-role SDD replay, formatting alone saved 95 of 2,834 common input tokens per reader.
Adding role selection brought that saving to 443 for Implementer and Reviewer and 747 for Scout and Git Operator.
Host, Planning and Development kept the full wording.
The combined saving fell from 13.43% to 8.21% when the comparison included fixed role instructions.

Evidence: `MAT-role-context` | Candidate comparison | ce33449ce | 2026-12-30 | One of each role, partial input accounting

Test whether a worker notices an unexpected change before measuring how well it restores deferred instructions.
The first selector missed required passages for three roles.
The revision preserved 95 overlapping passage checks and restored the full inputs in 63 cases with explicit signals.
A worker that never detects the exception can still miss a rule.

Charge only extra reads caused by the shorter input.
One extra 2,834-token read on 15.63% of routine Implementer or Reviewer starts would erase the combined saving.
For Scout and Git Operator the threshold was 26.36%.
The trial measured neither actual reload frequency nor implementation quality.

Evidence: `MAT-role-context` | Coverage and recovery | ce33449ce | 2026-12-30 | Supplied triggers and hypothetical late reloads
