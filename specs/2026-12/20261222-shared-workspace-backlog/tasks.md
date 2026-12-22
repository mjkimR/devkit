---
id: TASKS-shared-workspace-backlog
spec: SPEC-shared-workspace-backlog
plan: PLAN-shared-workspace-backlog
---
# Implementation of `SPEC-shared-workspace-backlog`

## Wave 1

- [x] [T-01] Classify workspace ownership and history, validate pickup evidence and expose shared dependency readiness with unit and index tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents`, `packages/devkit-docs/tests/unit/features/documents`, `packages/devkit-docs/tests/integration/features/documents`
  - _Requirements: AC-01, AC-03, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents_

- [x] [T-02] Exclude protected anchors before workflow access via a generic methodology constraint, including overrides, and test unrelated workflows
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/features/workflow`, `packages/devkit-agt/tests/unit/features/workflow`, `packages/devkit-agt/tests/integration/features/workflow`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows`, `packages/devkit-spec/src/devkit_spec/bootstrap.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-agt/tests/integration/features/workflow_

- [x] [T-03] Supply the common Host procedure, templates and Adaptive entry, checkpoint guidance and tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles`, `packages/devkit-adaptive/tests/integration/bundles`, `packages/devkit-docs/tests/integration/bundles/docs`
  - _Requirements: AC-03, AC-05, AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-adaptive/tests/integration/bundles_

- [x] [T-04] Route SDD backlog, next-work, milestone and pickup instructions to the shared procedure with guide tests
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
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py`, `packages/devkit-spec/src/devkit_spec/base`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/backlog.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/prune.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/feedback.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/binding.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/adoption.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_scaffold.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_cli.py`, `packages/devkit-spec/tests/integration/features/proposals/test_adoption.py`, `packages/devkit-spec/src/devkit_spec/cli.py`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_adoption.py_

- [ ] [T-08] Protect returned snapshots, live feedback and collisions during formal handoff and creation with regression tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/conflicts.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/specs.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/history.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/conflicts.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/residual.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/models`, `packages/devkit-docs/src/devkit_docs/features/documents/services/handoff.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/rewrite.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`, `packages/devkit-spec/tests/integration/features/proposals/test_settle_conflicts.py`, `packages/devkit-spec/tests/integration/features/proposals/test_returned_history.py`
  - _Requirements: AC-04, AC-07_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_returned_history.py_

- [ ] [T-09] Keep formal providers and attachment bounded and share readiness checks with dependency blockers and tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/scope`, `packages/devkit-spec/src/devkit_spec/features/delivery/usecases`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/report.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/planning.py`, `packages/devkit-spec/tests/unit/features/scope`, `packages/devkit-spec/tests/integration/features/scope`, `packages/devkit-spec/tests/integration/features/delivery`, `packages/devkit-spec/tests/integration/features/proposals/test_unit_dependencies.py`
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

### Wave 1 / attempt 1 — green

Starting HEAD `4905f5abef8057981e40a25ab3b7a67a212d36c8`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-01, T-02, T-03, T-04.

1. T-01 — `packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_inputs.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/dependencies.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py`, `packages/devkit-docs/src/devkit_docs/features/documents/models/workspace.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/workspace.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/workspace.py`, `packages/devkit-docs/tests/integration/features/documents/test_workspace.py`, `packages/devkit-docs/tests/unit/features/documents/test_workspace.py`.
   T-02 — `packages/devkit-agt/src/devkit_agt/features/workflow/models/binding.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/models/definition.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/models/errors.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/repositories/definitions.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/repositories/unit/binding.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/answers.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/evaluate.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/handoff.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/units.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/workspace.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-bugfix.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md`, `packages/devkit-agt/tests/integration/features/workflow/test_binding_exclusions.py`.
   T-03 — `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/current-context.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/templates/current-context.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`, `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/shared-backlog.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/adaptive-spec.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/queued-proposal.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_shared_backlog.py`.
   T-04 — `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/playbooks/feedback-hygiene/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/post-handoff.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/classification.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/completion.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/milestone-completion.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposals-catalog.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/roadmap-catalog.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_next_snapshot.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_task_intake.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_unit_dependency_guidance.py`.
   `.devkit/installation.json` (sync output).
   Orchestrator — `.devkit/architecture.toml`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `specs/2026-12/20261222-shared-workspace-backlog/plan.md`, `specs/2026-12/20261222-shared-workspace-backlog/tasks.md`.
2. Registered the shared instruction in the docs manifest. Corrected wave 2 CLI path to the delivery adapter and narrowed T-09 accordingly. The adoption guide uses the option with a help check until T-07 delivers the command.
3. Task exits passed (549, 589, 74 and 726 tests), as did just lint-check, just check, devkit rules check, devkit sync --check and just test-affected --base 4905f5abe (5703 passed). No changed E2E files. Scope comparison used the admitted union without independent writer attribution.
4. No open failures or deferred deliverables.
5. Use the workspace service and workflow exclusions for T-05 through T-10. No user question.
