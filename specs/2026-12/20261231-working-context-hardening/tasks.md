---
id: TASKS-working-context-hardening
spec: SPEC-working-context-hardening
plan: PLAN-working-context-hardening
---

# Task Breakdown for `SPEC-working-context-hardening`

## Wave 1

- [x] [T-01] Serialize first lookup and diagnose corruption
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py`, `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/project/test_context_store.py_
- [x] [T-02] Apply one direction and exact conditional updates
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/unit/features/project/test_working_context.py_
- [x] [T-03] Present bounded reminders and CLI help
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/src/devkit_dist/features/project/services/working_context.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`
  - _Requirements: AC-01, AC-02, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/cli/test_context.py_
- [x] [T-04] Exercise recovery across processes and checkout reuse
  - **_Boundary**: `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-04, AC-05, AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/e2e/cli/test_working_context.py_
- [x] [T-05] Install optional binding, independent proof and recovery examples
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/test_working_context.py_
- [x] [T-06] Preserve and retire before SDD cleanup
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-integrate/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review-proposal/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/worktree.md.jinja`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/proposal-rejection.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/references/git-operator-dispatch.md`, `packages/devkit-development/tests/integration/bundles/test_context_retirement.py`
  - _Requirements: AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/test_context_retirement.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base eae0da9d853ab6ae010086f3fb018693d19b390b_
  - _Exit-Check: uv run devkit rules check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD 6e67ac803f968736f1d19967ad7671dc049ba738. Observed base cb1badbc2879e2d1102276c421e63653e6cc79e4.
Tasks T-01, T-02, T-03, T-04, T-05, T-06.

1. Each task changed exactly its listed files. T-05 and T-06 generated `.devkit/installation.json` (sync output).
   Compared the admitted union, HEAD and real index. Emulated isolation cannot attribute sibling edits independently.
2. For AC-02, local instructions expose `completion_status=reconfirm` instead of treating the next check as
   a completion criterion. Existing outstanding work requires explicit carry or clear to avoid losing other assignments.
   Preserve still-valid pending questions by restating them. For AC-07, move retirement before deleting the draft.
   Living Spec and migration changes follow the code review. No persisted format change.
3. PASS all six test paths plus context source coverage and installed Adaptive consumer, 239 tests.
   Initial regressions reproduced obsolete directions and the absent-store race. With the same sample loads,
   default JSON fell from 114565 to 3178 bytes on the first page of 50 notes and from 33281 to 455 for a single
   32 KiB progress report. PASS lint-check, check, test-affected (full fallback, 11602 passed, 4 skipped), rules check and sync check.
   Selective E2E covered the changed file and installed guidance. No required check omitted.
4. No remaining issues or expected failures.
5. Release this wave to independent review. No user question.
