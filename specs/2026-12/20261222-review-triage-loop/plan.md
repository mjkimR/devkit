---
id: PLAN-review-triage-loop
spec: SPEC-review-triage-loop
---

# Technical plan for SPEC-review-triage-loop

## 1. Constitution & Invariant Review

Partially supersede `ADR-essential-review-p3` to move ownership while keeping the evidence threshold.
The content-only boundary in `ARCH-05-2-components` and the presets in `ARCH-05-1-containers` stay intact.

## 2. Architecture Overview & Impact

For US-1 and AC-01 remove the local reviewer role and automatic review route. Keep the shared stance identical.
For AC-02 through AC-04 give the existing triage procedure the only grading rubric and fix loop.
Use the verified pre-fix P1 count to decide on another pass, then report final open counts.
Keep delegated reviewers read-only. The coordinator assigns scoped repairs when orchestrating.
Update `CAP-DIST-essential-bundle`, the package README and selection guidance for the write behavior.
The two skill texts define no persisted design format, domain identity or operational recovery process.
There is no runtime migration.

## 6. Verification & Test Plan

Run the essential bundle contract tests for routing (AC-01), repairs, follow-up and reporting (AC-02–04).
Trace P2-only, P3-only, mixed, blocked and second-round cases through the instructions.
Run sync checks, lint, types, affected tests and document checks.
