---
id: ADR-bugfix-cause-before-fix
title: Confirm a bugfix cause before the fix
summary: "For defects that pass Red then Green while only their symptom is hidden, we require a confirmed cause before the fix in both bugfix workflows, to repair the fault at its origin, accepting an extra diagnosis step per bugfix."
status: accepted
created_at: 2026-12-24
proposal: SPEC-bugfix-cause-and-check-loosening
---

# [ADR-bugfix-cause-before-fix] Confirm a bugfix cause before the fix

## 1. Context & Problem Statement

Both bugfix workflows require a reproduction before the fix and a pass after it. A guard, a retry or a swallowed error
that hides the symptom meets both conditions and leaves the fault in place.

## 2. Decision Drivers

- Repair the fault where it starts.
- Keep stages, envelopes and checks unchanged.
- Never block a fix whose cause cannot be observed.

## 3. Considered Options

- Keep Red then Green alone. It adds no step, and a hidden symptom still passes.
- State the cause rule in both workflow bodies (selected). It reaches session and spec bugfixes and rests on the
  implementer's compliance.
- Add a required cause check to an envelope. It makes the claim visible to the engine, but a session has no envelope,
  and the engine cannot judge whether the cause is right.

## 4. Decision Outcome

- The implementer confirms the cause with runtime evidence before the fix, or states what remains uncertain. →
  `CAP-DLV-delivery-workflows#cause-before-fix` (MUST).
- A state that should never exist is repaired where it is produced. →
  `CAP-DLV-delivery-workflows#fault-repaired-at-its-origin` (MUST).
- Changes a refuted hypothesis motivated are reverted. → `CAP-DLV-delivery-workflows#refuted-changes-reverted` (MUST).
- Matching faults are fixed inside the task's scope and reported outside it. →
  `CAP-DLV-delivery-workflows#matching-faults-follow-scope` (MUST).

## 5. Consequences

Each bugfix spends effort on diagnosis, including trivial ones. The two workflow bodies repeat the rule, and one test
checks both copies.

## 6. Confirmation

`packages/devkit-development/tests/integration/bundles/spec/test_bugfix_cause_guidance.py` checks the guidance. Agent
compliance is Review only.
