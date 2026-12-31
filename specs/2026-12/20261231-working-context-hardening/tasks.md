---
id: TASKS-working-context-hardening
spec: SPEC-working-context-hardening
plan: PLAN-working-context-hardening
---

# Task Breakdown for `SPEC-working-context-hardening`

## Wave 1

- [ ] [T-01] Serialize first lookup and diagnose corruption
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py`, `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/project/test_context_store.py_
- [ ] [T-02] Apply one direction and exact conditional updates
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/unit/features/project/test_working_context.py_
- [ ] [T-03] Present bounded reminders and CLI help
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/src/devkit_dist/features/project/services/working_context.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`
  - _Requirements: AC-01, AC-02, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/cli/test_context.py_
- [ ] [T-04] Exercise recovery across processes and checkout reuse
  - **_Boundary**: `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-04, AC-05, AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/e2e/cli/test_working_context.py_
- [ ] [T-05] Install optional binding, independent proof and recovery examples
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/test_working_context.py_
- [ ] [T-06] Preserve and retire before SDD cleanup
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-integrate/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review-proposal/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/worktree.md.jinja`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/proposal-rejection.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-orchestrate/references/git-operator-dispatch.md`, `packages/devkit-development/tests/integration/bundles/test_context_retirement.py`
  - _Requirements: AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/test_context_retirement.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base eae0da9d853ab6ae010086f3fb018693d19b390b_
  - _Exit-Check: uv run devkit rules check_
