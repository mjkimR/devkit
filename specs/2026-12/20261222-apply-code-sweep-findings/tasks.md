---
id: TASKS-apply-code-sweep-findings
spec: SPEC-apply-code-sweep-findings
plan: PLAN-apply-code-sweep-findings
---

# Task Breakdown: `SPEC-apply-code-sweep-findings` Apply the remaining agreed code sweep findings

## Wave 1
- [x] [T-01] Own the task context option once and correct the policy docstring (10, 29)
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/adapters/cli.py`, `packages/devkit-spec/src/devkit_spec/features/policy/cli/commands.py`, `packages/devkit-spec/src/devkit_spec/features/policy/services/config.py`, `packages/devkit-spec/src/devkit_spec/features/delivery/cli/`, `packages/devkit-spec/tests/integration/features/policy/test_task_context.py`
  - _Requirements: AC-04, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/policy packages/devkit-spec/tests/integration/features/delivery_
- [x] [T-02] Share the deletion scan, derive feedback statuses and roll back interrupts (13, 15, 16)
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/governance/services/ownership.py`, `packages/devkit-spec/src/devkit_spec/features/governance/services/retirement.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/feedback.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/specs.py`, `packages/devkit-spec/tests/integration/features/governance/test_ownership.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_feedback.py`, `packages/devkit-spec/tests/integration/features/proposals/test_spec_new.py`
  - _Requirements: AC-02, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/governance packages/devkit-spec/tests/integration/features/proposals_
- [x] [T-03] Use one document membership predicate, declare pyyaml and name the right search extra (12, 14, 31)
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_inputs.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/search.py`, `packages/devkit-docs/pyproject.toml`, `packages/devkit-spec/pyproject.toml`, `uv.lock`, `packages/devkit-docs/tests/integration/features/documents/test_index.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_inputs.py`, `packages/devkit-docs/tests/integration/features/documents/test_search.py`, `packages/devkit-docs/src/devkit_docs/features/documents/__init__.py` (scope extension: exports the predicate), `packages/devkit-docs/src/devkit_docs/features/governance/usecases/spec_format.py` (scope extension: spelled the same membership), `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests/test_rule.py` (scope extension: covers the hidden file), `packages/devkit-adaptive/src/devkit_adaptive/features/plan/repositories/documents.py` (scope extension: spelled the same membership), `packages/devkit-adaptive/tests/integration/features/plan/test_batch_plan.py` (scope extension: covers the hidden file), `packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py` (scope extension: checked hidden files that the index ignores), `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/` (scope extension: guide and test of that rule)
  - _Requirements: AC-01, AC-04, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents packages/devkit-docs/tests/unit/features/documents_
- [x] [T-04] Show failed folder reads and share the viewer link, image and label code (17, 18, 19)
  - **_Boundary**: `extensions/devkit-viewer/frontend/src/`
  - _Requirements: AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: npm --prefix extensions/devkit-viewer/frontend test -- --run_
  - _Exit-Check: npm --prefix extensions/devkit-viewer/frontend run check_
- [x] [T-05] Replace the completed cutover condition and the wrong gate layout (3, 30)
  - **_Boundary**: `guides/INSTALL_GUIDE.md`, `guides/install/bundle-recommendations.md`, `bundles/devkit-essential/README.md`, `docs/usecases/governance/UC-run-a-maintenance-sweep.md`, `docs/capabilities/distribution/CAP-DIST-agent-projections.md`, `docs/capabilities/distribution/CAP-DIST-essential-bundle.md`, `docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md`, `docs/development/reference/gate.md`, `docs/decisions/2026-11/20261102-repository-viewer.md` (scope extension: its removed reference fails the declared exit check), `specs/2026-12/20261222-compact-document-graph-cli/feedback/viewer-decision-cites-removed-milestone.md` (scope extension: disposition of that feedback)
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
- [x] [T-06] Carry sequence outcomes and name the landing exception (4, 20)
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/templates/current-context.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py_
- [x] [T-07] Read the approach of a new request once (9)
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/guidance/spec-pointer.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/guidance/adaptive-dev-pointer.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_task_intake.py`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py_
- [x] [T-08] Remove links to the devkit repository, reduce the seed README and settle unattended intake (21, 22, 23)
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/usecase-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/architecture-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/docs/usecases/README.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/seed/docs/architecture/README.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/`, `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles/docs bundles/devkit-essential/tests/integration/bundles/essential_
- [x] [T-09] Cut duplicated and timing-based test cost (24, 27, 28)
  - **_Boundary**: `packages/devkit-spec/tests/e2e/features/delivery/test_task_lifecycle.py`, `packages/devkit-spec/tests/integration/features/scope/test_collection.py`, `packages/devkit-dist/tests/e2e/cli/test_snapshots.py`
  - _Requirements: AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/e2e/features/delivery/test_task_lifecycle.py packages/devkit-spec/tests/integration/features/scope/test_collection.py packages/devkit-dist/tests/e2e/cli/test_snapshots.py_
- [x] [T-10] Report deferred E2E files and run the complete verification (26)
  - **_Boundary**: `scripts/affected_tests.py`, `packages/devkit-agt/tests/e2e/package/test_affected_tests.py`, `docs/development/ci-cd.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-agt/tests/e2e/package/test_affected_tests.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run devkit sync --check_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: just test-affected --base 015b8be0c375d382cc1e5ad8dcf0ec9995d69c93_
  - _Exit-Check: just test-affected --base 015b8be0c375d382cc1e5ad8dcf0ec9995d69c93 --tier e2e_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD 972f9287c29880e86ed31969867aab1021357ce5, observed base 015b8be0c375d382cc1e5ad8dcf0ec9995d69c93, tasks T-01, T-02, T-03, T-04, T-05, T-06, T-07, T-08, T-09, T-10.

1. Ten implementer leaves changed their listed files. The orchestrator refreshed `uv.lock` metadata, rebuilt
   `extensions/devkit-viewer/src/devkit_viewer/static/`, folded the predicate into the two scope extensions of T-03 and
   recorded `AGENTS.md` and `.devkit/installation.json` (sync output).
2. T-04 also shows the error beside a supporting file, because the failed read was invisible there. T-05 corrected one
   sentence on gate assets that contradicted `CAP-GATE-commit-gates`. T-08 records a missing test aim as an assumption,
   because the tests checklist already states that. The union inspection cannot attribute an edit of a sibling path.
3. Lint, type, viewer, rules and sync checks passed. `just test-affected` passed 9533 tests and its E2E tier 484, both
   with full fallback. Two earlier runs failed on a reworded guidance line. The line of T-07 is restored.
4. No outstanding problem and no expected failure. An interrupted `spec proposal handoff` has the defect of finding 16
   and goes to feedback.
5. No next wave.

### Wave 1 / attempt 2 — green

Starting HEAD c362552985bcd7838a28dc3181550d9f70718d25, observed base 015b8be0c375d382cc1e5ad8dcf0ec9995d69c93, tasks T-01, T-02, T-03, T-04, T-05, T-06, T-07, T-08, T-09, T-10.

1. The orchestrator repaired the six findings of `review-01.yaml` in the boundaries of T-02, T-03, T-05 and T-07.
   `AGENTS.md` and `.devkit/installation.json` changed again (sync output).
2. `RULE-id-convention` now ignores hidden files as the index does. The viewer decision cites a live document, because the
   declared exit `uv run devkit rules check` failed on it at the base (`FB-viewer-decision-cites-removed-milestone`).
3. The tests of the repaired packages passed (1582) with lint, types and sync. `uv run devkit rules check` over the
   repository reports no error. The complete tiers run again on the reflected head before the final report.
4. `FB-interrupted-handoff-keeps-partial-files` carries the same rollback gap of `devkit spec proposal handoff`.
5. No next wave.
