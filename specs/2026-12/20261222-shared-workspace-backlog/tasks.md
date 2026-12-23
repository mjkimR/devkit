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

- [x] [T-05] Apply shared validation, retained ownership checks and safe fixes in docs governance with rule tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules`, `packages/devkit-docs/tests/integration/features/governance`, `packages/devkit-docs/tests/unit/features/governance`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules_

- [x] [T-06] Exclude valid lightweight records from formal rule checks and fixes while preserving damaged Unit enforcement with tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/governance`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules`, `packages/devkit-spec/tests/integration/features/governance`, `packages/devkit-spec/tests/unit/features/governance`
  - _Requirements: AC-01_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules_

- [x] [T-07] Adopt an existing queued source under guarded SDD intake and refuse inappropriate formal mutations with CLI and library tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py`, `packages/devkit-spec/src/devkit_spec/base`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/backlog.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/prune.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/feedback.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/binding.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/adoption.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_scaffold.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_cli.py`, `packages/devkit-spec/tests/integration/features/proposals/test_adoption.py`, `packages/devkit-spec/src/devkit_spec/cli.py`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_adoption.py_

- [x] [T-08] Protect returned snapshots, live feedback and collisions during formal handoff and creation with regression tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/conflicts.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/specs.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/history.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/conflicts.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/residual.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/models`, `packages/devkit-docs/src/devkit_docs/features/documents/services/handoff.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/rewrite.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`, `packages/devkit-spec/tests/integration/features/proposals/test_settle_conflicts.py`, `packages/devkit-spec/tests/integration/features/proposals/test_returned_history.py`
  - _Requirements: AC-04, AC-07_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_returned_history.py_

- [x] [T-09] Keep formal providers and attachment bounded and share readiness checks with dependency blockers and tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/scope`, `packages/devkit-spec/src/devkit_spec/features/delivery/usecases`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/report.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/planning.py`, `packages/devkit-spec/tests/unit/features/scope`, `packages/devkit-spec/tests/integration/features/scope`, `packages/devkit-spec/tests/integration/features/delivery`, `packages/devkit-spec/tests/integration/features/proposals/test_unit_dependencies.py`
  - _Requirements: AC-01, AC-03, AC-06_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/scope_

- [x] [T-10] Exercise the shared procedure through real competing clones, return, asset changes, recovery and verified completion
  - **_Boundary**: `packages/devkit-adaptive/tests/integration/bundles/test_shared_backlog.py`, `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`
  - _Requirements: AC-03, AC-05, AC-06, AC-08_
  - _Depends-On: T-01, T-03, T-04_
  - _Exit-Check: uv run pytest packages/devkit-adaptive/tests/integration/bundles/test_shared_backlog.py_
  - _Exit-Check: just test-affected --tier e2e_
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

### Wave 2 / attempt 1 — green

Starting HEAD `421fc440a699e582b7748f2488deaf531b5665eb`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-05, T-06, T-07, T-08, T-09, T-10.

1. T-05 — `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/guide.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/guide.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/guide.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/guide.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests/test_rule.py`, `packages/devkit-docs/src/devkit_docs/features/governance/__init__.py`, `packages/devkit-docs/src/devkit_docs/features/governance/services/documents.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_summary.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/spec_format.py`.
   T-06 — `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/proposal_boundaries/guide.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/proposal_boundaries/tests/test_rule.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/reconcile_contract/guide.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/reconcile_contract/tests/test_rule.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_lifecycle/guide.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_lifecycle/tests/test_rule.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_progress/guide.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_progress/tests/test_rule.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/task_coverage/guide.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/task_coverage/tests/test_rule.py`, `packages/devkit-spec/src/devkit_spec/features/governance/services/applicability.py`, `packages/devkit-spec/src/devkit_spec/features/governance/services/ownership.py`, `packages/devkit-spec/src/devkit_spec/features/governance/services/retirement.py`, `packages/devkit-spec/src/devkit_spec/features/governance/usecases/proposal_boundaries.py`, `packages/devkit-spec/src/devkit_spec/features/governance/usecases/reconcile_contract.py`, `packages/devkit-spec/src/devkit_spec/features/governance/usecases/spec_lifecycle.py`, `packages/devkit-spec/src/devkit_spec/features/governance/usecases/spec_progress.py`, `packages/devkit-spec/src/devkit_spec/features/governance/usecases/task_coverage.py`, `packages/devkit-spec/tests/integration/features/governance/test_ownership.py`.
   T-07 — `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/backlog.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/binding.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/adoption.py`, `packages/devkit-spec/tests/integration/features/proposals/test_adoption.py`.
   T-08 — `packages/devkit-docs/src/devkit_docs/features/documents/services/handoff.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/conflicts.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/conflicts.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`, `packages/devkit-spec/tests/integration/features/proposals/test_settle_conflicts.py`, `packages/devkit-spec/tests/integration/features/proposals/test_returned_history.py`.
   T-09 — `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/attach.py`, `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/cleanup.py`, `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/native_handoff.py`, `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/native_plan_accept.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/planning.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/report.py`, `packages/devkit-spec/src/devkit_spec/features/scope/services/active_work.py`, `packages/devkit-spec/src/devkit_spec/features/scope/services/blockers.py`, `packages/devkit-spec/src/devkit_spec/features/scope/services/declarations.py`, `packages/devkit-spec/src/devkit_spec/features/scope/services/observation.py`, `packages/devkit-spec/tests/integration/features/delivery/test_attach.py`, `packages/devkit-spec/tests/integration/features/delivery/test_cleanup.py`, `packages/devkit-spec/tests/integration/features/delivery/test_handoff_commit.py`, `packages/devkit-spec/tests/integration/features/scope/test_active_work.py`, `packages/devkit-spec/tests/integration/features/scope/test_blockers.py`, `packages/devkit-spec/tests/integration/features/scope/test_inputs.py`.
   T-10 — `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`, `packages/devkit-adaptive/tests/integration/bundles/test_shared_backlog.py`.
   `.devkit/installation.json` (sync output).
   Orchestrator — `.devkit/architecture.toml`, `specs/2026-12/20261222-shared-workspace-backlog/tasks.md`.
2. Registered the document reader edge and formal handoff and adoption modules for preflight reuse. Extended T-10 with the installed wheel test and explicit drop to verify the approved removal and recovery cases. Host decisions and file moves are simulated, publication, lookup, rule checks, deployment and evidence reads are real. Emulated scope checks compare the admitted union and cannot attribute sibling edits.
3. All ten exits passed (549, 589, 81, 726, 434, 130, 24, 10, 159, 7). Lint-check, types, 23 rules, sync and nine deployed rule test sets passed. Six selector checks initially caught an imprecise dynamic fixture path. After literal bundle paths 184 focused tests passed, as did just test-affected (9728 passed, 4 skipped) and --tier e2e (484 passed, 12 skipped), both full fallback. For the same empty completed dated anchor under explicit summary, lifecycle, ID and format checks, the unmarked control had 2 diagnostics, valid Adaptive 0 and a null-workflow conflict 3. Used the head with classification off by omitting the marker, confirming the recorded Planning baseline.
4. No open failures or deferred deliverables.
5. Proceed to independent review. No question.

### Wave 1 / attempt 2 — green

Starting HEAD `36f0b2c60bcda4be2caad05601cfde69c883d8f6`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-01, T-02.

1. T-01 — `packages/devkit-docs/src/devkit_docs/features/documents/models/workspace.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/workspace.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/workspace.py`, `packages/devkit-docs/tests/integration/features/documents/test_workspace.py`.
   T-02 — `packages/devkit-agt/tests/integration/features/workflow/test_binding_exclusions.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-bugfix.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md`.
   `.devkit/installation.json` (sync output).
   Orchestrator — `specs/2026-12/20261222-shared-workspace-backlog/plan.md`.
2. Review 01 expands the existing snapshot impact assessment. Shared validation covers nested text, task and link conflicts and retained sidecars. Spec workflow exclusions also protect returned status.
3. Five new failures reproduced before the fix. Focused checks passed (25), as did lint, types, 23 rules, sync check, declared exits (549, 591, 81, 726) and just test-affected --base 36f0b2c60 (4,830). No changed E2E files.
4. Review 01 findings 1 and 3 remain for T-07, T-08 and T-09. Reflect finding 7 in the graph design at reconciliation.
5. Revalidate wave 2 on the repaired reader and definitions. No user decision.

### Wave 2 / attempt 2 — green

Starting HEAD `1633c14baf76334d00459dd2618f8d95b4cba1f7`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-07, T-08, T-09.

1. T-07 — `packages/devkit-spec/src/devkit_spec/features/proposals/services/adoption.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/binding.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-spec/tests/integration/features/proposals/test_adoption.py`.
   T-08 — `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/specs.py`.
   T-09 — `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/native_handoff.py`, `packages/devkit-spec/tests/integration/features/delivery/test_handoff_commit.py`.
2. Review 01 command checks include the composed handoff before checkout creation. Revalidated unchanged tasks T-05, T-06 and T-10 against both repaired prerequisites.
3. Five new command failures reproduced. Focused tests passed (38), as did all exits (549, 591, 81, 726, 434, 130, 28, 10, 159, 7), lint, types, 23 rules, 9 deployed suites and sync check. Full just test-affected passed (9,738 with 4 skips) and E2E passed (484 with 12 skips). A first run supplied cache_dir via the environment, which nested pytest rejected. Passing that argument only on the outer command fixed both harness failures. The comparison fixture again measured 2, 0, 3 diagnostics.
4. No open failures or deferred deliverables.
5. All review 01 code findings addressed. Require another independent review of the batch and graph impact. No user decision.

### Wave 1 / attempt 3 — green

Starting HEAD `9f9bade3f26fffaa299549fef2d0b549eaef97eb`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-02.

1. T-02 — `packages/devkit-agt/src/devkit_agt/features/workflow/models/binding.py`, `packages/devkit-agt/tests/integration/features/workflow/test_binding_exclusions.py`.
2. Normalize comparison of exclusion values to prevent whitespace or capitalization from bypassing a declared constraint, independent of methodology.
3. Four malformed marker regressions failed before the fix. Passed all four exits (549, 595, 81, 726), lint, types, 23 rules, sync check and 3,061 affected tests against 9f9bade3f. No changed E2E files.
4. Review 02 findings 1 and 2 remain for T-07, T-08 and T-09.
5. Revalidate the generated anchors and dependency checks on this comparison. No user decision.

### Wave 2 / attempt 3 — green

Starting HEAD `ab784ff44723ecf2c70d40886b40810ff86bc76b`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-07, T-08, T-09.

1. T-07 — `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/binding.py`, `packages/devkit-spec/tests/integration/features/proposals/test_adoption.py`.
   T-08 — `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`.
   T-09 — `packages/devkit-spec/tests/integration/features/delivery/test_handoff_commit.py`.
2. Review 02 moves dependency validation ahead of both preflights and checks the generated filename before any write. The malformed dependency fixture models a legacy commit before the current gate.
3. Three regression cases failed before repair, then passed. Passed all exits (549, 595, 81, 726, 434, 130, 29, 10, 159, 7), lint, types, 23 rules, 9 deployed suites, sync check and the diagnostic comparison. Full just test-affected passed (9,745 with 4 skips) and E2E passed (484 with 12 skips).
4. No open failures or deferred deliverables.
5. Revalidated the full graph. Submit the cross-package repairs for independent review. No user decision.

### Wave 1 / attempt 4 — green

Starting HEAD `5dcf7c767175c3c93385e5fbf9f0d3f14316672f`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-02.

1. T-02 — `packages/devkit-agt/src/devkit_agt/features/workflow/repositories/definitions.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/workspace.py`, `packages/devkit-agt/tests/integration/features/workflow/test_binding_exclusions.py`, `packages/devkit-agt/tests/integration/features/workflow/test_conventions.py`.
2. Review 03 preserves constraints on the original and changed anchor without duplicating any public workflow definition.
3. Reproduced the override bypass before the fix. An existing call-count test then referenced the superseded internal loader. Updated its instrumentation, retaining the exact assertion. Passed all four exits (549, 595, 81, 726), lint, types, 23 rules, sync check and full just test-affected (9,745 with 4 skips). No changed E2E files.
4. No open failures or deferred deliverables.
5. Revalidate unchanged downstream tasks against this same combined tree. No user decision.

### Wave 2 / attempt 4 — green

Starting HEAD `44bbff7ef4b046dd9a1438410e89714dcba0ba8b`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-05, T-06, T-07, T-08, T-09, T-10.

1. No changed files for T-05 through T-10. Rechecked the unchanged consumers on the repaired workflow loader.
2. Reused combined verification on this exact source. Only the preceding handoff entry was added after the source and test checks.
3. Passed all exits on the combined source (549, 595, 81, 726, 434, 130, 29, 10, 159, 7), lint, types, 23 rules, nine deployed suites, sync check, comparison, full just test-affected (9,745 with 4 skips) and E2E (484 with 12 skips). E2E and deployed suites ran before the internal test instrumentation correction, on identical production files.
4. No open failures or deferred deliverables.
5. Review the shadowed-layout change across the combined source. No user decision.

### Wave 1 / attempt 5 — green

Starting HEAD `cd42c7af2e3ad827a4e142a2a60482076e8f8b73`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-02.

1. T-02 — `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/workspace.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/answers.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/handoff.py`, `packages/devkit-agt/tests/integration/features/workflow/test_binding_exclusions.py`.
2. Match the identity of existing files for all exclusion consumers so distinct anchors remain independent on case-sensitive systems.
3. Four alias cases failed before repair. All 24 focused checks passed. Wave exits passed (549, 599, 81, 726), full affected tests passed (9,749 and 4 skips). Lint caught one decorator wrap, then passed along with types, rules, sync and a focused rerun. No E2E files changed.
4. No remaining failures or deferred scope. Distinct-case fixture branch runs only on a case-sensitive filesystem.
5. Recheck downstream consumers on the repaired source and request the authorized fresh review. No user decision.

### Wave 2 / attempt 5 — green

Starting HEAD `ed1c067fedd0016f063820e5c529282c05ee5736`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-05, T-06, T-07, T-08, T-09, T-10.

1. No files changed in T-05 through T-10. Rechecked unchanged downstream consumers on the repaired source.
2. Combined verification covers both waves. The only code-adjacent edit during checks was test decorator formatting, followed by a focused rerun.
3. All exits passed (549, 599, 81, 726, 434, 130, 29, 10, 159, 7). Full affected tests passed (9,749 and 4 skips), E2E passed (484 and 12 skips), lint, types, rules including CI, sync and nine deployed rule suites passed.
4. No remaining failures or deferred deliverables.
5. Fresh outside-cap review of the alias repair and affected callers. No user decision.

### Wave 1 / attempt 6 — green

Starting HEAD `2f9246a2b5b5d530168cd87a48eed6cde9c57f6b`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-02.

1. T-02 — `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/workspace.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/handoff.py`, `packages/devkit-agt/tests/integration/features/workflow/test_binding_exclusions.py`.
2. Recompute file identity at the selected and resolved locations, including when applying a workspace-generated plan. Unrelated loops cannot identify the selected file. Retain the existing constructor for library callers.
3. Four real symlink regressions failed before repair. All 28 focused cases, task exits (549, 603, 81, 726), lint, types, 23 rules, sync and full affected suite (9,753 passed and 4 skipped) passed after repair. No E2E files changed.
4. No remaining failures or deferred deliverables.
5. Verify the unchanged downstream consumers on this combined tree before fresh review. No user decision.

### Wave 2 / attempt 6 — green

Starting HEAD `86d94672626eed981eff49374652886d4aa69183`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-05, T-06, T-07, T-08, T-09, T-10.

1. No changed files in T-05 through T-10. Rechecked all consumers of the repaired workflow source.
2. Combined verification covers identical production and test files before and after the preceding handoff.
3. All exits passed (549, 603, 81, 726, 434, 130, 29, 10, 159, 7). Full affected suite passed (9,753 with 4 skips), E2E passed (484 with 12 skips), lint, types, 23 rules, sync check and nine deployed rule suites passed.
4. No remaining failures or deferred deliverables.
5. One authorized fresh round 6 for the alias fixes and affected consumers. No user decision.

### Wave 1 / attempt 7 — green

Starting HEAD `d67b5056563e0e0e71728ad16352b8a9d2e05917`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-02.

1. T-02 — `packages/devkit-agt/src/devkit_agt/features/workflow/usecases/workspace.py`, `packages/devkit-agt/tests/integration/features/workflow/test_binding_exclusions.py`.
2. Resolve each parent through the filesystem before following a file link. A directory link followed by a parent segment can change which protected aliases apply.
3. Both real cases failed before repair. All 30 focused tests passed after repair. Task exits passed (549, 605, 81, 726), lint, types, 23 rules, sync and full affected checks passed (9,755 with 4 skips). No E2E file changed. Retried lint with writable cache access.
4. No carried failures or deferred work.
5. Recheck downstream consumers on this tree. No user decision.

### Wave 2 / attempt 7 — green

Starting HEAD `9750df64e4da4840b1b3b5488246478e52f7d3e3`, observed base `69ba7604eb39a00a865999f693095f9049c4275a`, tasks T-05, T-06, T-07, T-08, T-09, T-10.

1. No changed downstream files. Rechecked consumers against the repaired T-02 input.
2. Combined verification uses identical production and test files across the two attempts.
3. All exits passed (549, 605, 81, 726, 434, 130, 29, 10, 159, 7). Lint, types, full affected (9,755 with 4 skips), E2E (484 with 12 skips), rules including CI, sync and nine deployed suites passed after locating spec_format under docs.
4. No remaining failures or deferred deliverables.
5. One fresh outside-cap review round 7 on the chain repair and affected consumers. No user decision.
