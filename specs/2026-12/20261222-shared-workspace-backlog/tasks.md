---
id: TASKS-shared-workspace-backlog
spec: SPEC-shared-workspace-backlog
plan: PLAN-shared-workspace-backlog
---
# Implementation of `SPEC-shared-workspace-backlog`

## Wave 1

- [ ] [T-01] Classify workspace ownership and history, validate pickup evidence and expose shared dependency readiness with unit and index tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents`, `packages/devkit-docs/tests/unit/features/documents`, `packages/devkit-docs/tests/integration/features/documents`
  - _Requirements: AC-01, AC-03, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents_

- [ ] [T-02] Exclude protected anchors before workflow access via a generic methodology constraint, including overrides, and test unrelated workflows
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/features/workflow`, `packages/devkit-agt/tests/unit/features/workflow`, `packages/devkit-agt/tests/integration/features/workflow`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows`, `packages/devkit-spec/src/devkit_spec/bootstrap.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-agt/tests/integration/features/workflow_

- [ ] [T-03] Supply the common Host procedure, templates and Adaptive entry, checkpoint guidance and tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles`, `packages/devkit-adaptive/tests/integration/bundles`, `packages/devkit-docs/tests/integration/bundles/docs`
  - _Requirements: AC-03, AC-05, AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-adaptive/tests/integration/bundles_

- [ ] [T-04] Route SDD backlog, next-work, milestone and pickup instructions to the shared procedure with guide tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/playbooks`, `packages/devkit-spec/tests/integration/bundles/spec`
  - _Requirements: AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec_

## Wave 2

- [ ] [T-05] Apply shared validation, retained ownership checks and safe fixes in docs governance with rule tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules`, `packages/devkit-docs/tests/integration/features/governance`, `packages/devkit-docs/tests/unit/features/governance`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules_

- [ ] [T-06] Exclude valid lightweight records from formal rule checks and fixes while preserving damaged Unit enforcement with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/governance`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules`, `packages/devkit-spec/tests/integration/features/governance`, `packages/devkit-spec/tests/unit/features/governance`
  - _Requirements: AC-01_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules_

- [ ] [T-07] Adopt an existing queued source under guarded SDD intake and refuse inappropriate formal mutations with CLI and library tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/adapters/cli.py`, `packages/devkit-spec/src/devkit_spec/base`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/backlog.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/prune.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/feedback.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/binding.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/adoption.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_scaffold.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_cli.py`, `packages/devkit-spec/tests/integration/features/proposals/test_adoption.py`, `packages/devkit-spec/src/devkit_spec/cli.py`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_adoption.py_

- [ ] [T-08] Protect returned snapshots, live feedback and collisions during formal handoff and creation with regression tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/conflicts.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/specs.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/history.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/conflicts.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/residual.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/models`, `packages/devkit-docs/src/devkit_docs/features/documents/services/handoff.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/rewrite.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`, `packages/devkit-spec/tests/integration/features/proposals/test_settle_conflicts.py`, `packages/devkit-spec/tests/integration/features/proposals/test_returned_history.py`
  - _Requirements: AC-04, AC-07_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_returned_history.py_

- [ ] [T-09] Keep formal providers and attachment bounded and share readiness checks with dependency blockers and tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/scope`, `packages/devkit-spec/src/devkit_spec/features/delivery`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/report.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/planning.py`, `packages/devkit-spec/tests/unit/features/scope`, `packages/devkit-spec/tests/integration/features/scope`, `packages/devkit-spec/tests/integration/features/delivery`, `packages/devkit-spec/tests/integration/features/proposals/test_unit_dependencies.py`
  - _Requirements: AC-01, AC-03, AC-06_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/scope_

- [ ] [T-10] Exercise the shared procedure through real competing clones, return, asset changes, recovery and verified completion
  - **_Boundary**: `packages/devkit-adaptive/tests/integration/bundles/test_shared_backlog.py`
  - _Requirements: AC-03, AC-05, AC-06, AC-08_
  - _Depends-On: T-01, T-03, T-04_
  - _Exit-Check: uv run pytest packages/devkit-adaptive/tests/integration/bundles/test_shared_backlog.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_

## Wave handoffs
