---
id: TASKS-execution-size-xl-screening
spec: SPEC-execution-size-xl-screening
plan: PLAN-execution-size-xl-screening
---

# Task Breakdown: `SPEC-execution-size-xl-screening` Advisory execution-size estimates without size gates

## Phase 1: Implementation

- [x] **Task 1.1**: Remove the size gates from code and the `sdd-proposal` exit, with tests
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/base/axes.py, packages/devkit-spec/src/devkit_spec/features/proposals/, packages/devkit-spec/src/devkit_spec/features/delivery/, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md, packages/devkit-spec/tests/integration/features/proposals/, packages/devkit-spec/tests/integration/features/delivery/
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_advisory_size.py packages/devkit-spec/tests/integration/features/delivery/test_attach.py packages/devkit-spec/tests/integration/features/proposals/test_proposal_accept.py packages/devkit-spec/tests/integration/features/proposals/test_proposal_scaffold.py`
- [x] **Task 1.2**: Advisory size, Backlog screen, evidence citation and decomposer ownership in the spec bundle guidance, with tests and sync outputs
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposals-catalog.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/templates/proposal.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/decomposer.md, packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py, packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py, .devkit/installation.json (sync output)
  - _Requirements: AC-07, AC-08, AC-09_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py && uv run devkit sync --check`
- [x] **Task 1.3**: Land the blueprint's rule drafts and use-case changes in the six Living Spec targets
  - **_Boundary**: docs/capabilities/delivery/CAP-DLV-proposal-planning.md, docs/capabilities/delivery/CAP-DLV-delivery-workflows.md, docs/capabilities/delivery/CAP-DLV-delivery-roles.md, docs/capabilities/harness/CAP-HARN-agent-guidance.md, docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md, docs/usecases/delivery/UC-route-development-intent.md
  - _Requirements: AC-10_
  - **Verification**: `uv run devkit rules check --ci --base f0d466f16`
