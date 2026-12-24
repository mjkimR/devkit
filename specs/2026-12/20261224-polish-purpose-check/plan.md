---
id: PLAN-polish-purpose-check
spec: SPEC-polish-purpose-check
---

# Technical Plan: `SPEC-polish-purpose-check` Check a polished skill against its purpose

## 1. Architecture Overview & Impact

- Target Area: `devkit-essential`, the text of `polish-skill` and its tests.
- `CAP-DIST-essential-bundle` gains one rule for the purpose check. `#skill-polish-verification` and the rule that a
  redesign stays unapplied hold unchanged. No accepted decision changes, so no ADR is needed.
- Design, domain and operations documents are unaffected: only skill instructions change.

## 2. Component Breakdown & Interface Contracts

| File | Change |
| --- | --- |
| `references/review-checklist.md` | The purpose item under Execution consistency and the kept-work item under Cost and independence |
| `roles/critic.md` | A purpose line in every return, also without findings |
| `SKILL.md` | The purpose verdict in the report |

The critic derives the purpose itself, so the caller passes no conclusion to it. The existing critique carries the check,
so a run needs no extra subagent.

## 3. Verification & Test Plan

- Contract tests in `test_explicit_skills.py` for the checklist items, the critic return and the report.
- `just test essential`, `just lint-check`, `just check`, `just test-affected` and the hygiene check on the skill.
- Critiques by a fresh `reviewer` that is not told the known defects: the `orchestrate` text of commit `79dc0ff13`, whose
  missing trigger and inline exception are known, and the current text, whose bounded exception is deliberate.
