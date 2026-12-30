---
id: KN-indirect-acceptance-clauses
type: pattern
title: Find exceptions outside direct task links
summary: Task links can omit clauses governing shared behavior, prerequisites and exceptions.
when:
- Selecting a subset of acceptance criteria for an implementation agent.
terms:
- AC coverage
- task scope
- indirect requirements
- exception handling
---

# [KN-indirect-acceptance-clauses] Find exceptions outside direct task links

Start with the task's own acceptance criteria. Trace prerequisites and shared interfaces.
Check exceptions in the original rules and preserve broader evidence when applicability is uncertain.

In a parallel replay, selecting directly linked clauses missed an independently identified clause
for 26 of 28 assignments. The clone-transfer test needed the live-feedback exception in a separate
history clause. The cache task also needed the independent check's cache bypass.
A clause missing from the selected set can still appear in another document.

Evidence: `MAT-parallel-task-evidence` | Indirect clauses | d118cace4 | 2026-12-30 | Manual indirect set and prerequisite checks, no defect count
