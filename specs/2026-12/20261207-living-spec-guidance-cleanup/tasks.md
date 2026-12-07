---
id: TASKS-living-spec-guidance-cleanup
spec: SPEC-living-spec-guidance-cleanup
plan: PLAN-living-spec-guidance-cleanup
---

# Task Breakdown: `SPEC-living-spec-guidance-cleanup` Reconcile Living Spec status guidance, seed files, and glossary

## Phase 1: Bundle guidance

- [x] **Task 1.1**: Spec constitution planned reading and runtime check, role pointers in `spec-plan`, `challenger` and `code-reviewer`, and the milestone anti-rot step, with guidance tests and sync outputs
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/`, `packages/devkit-spec/tests/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py` and `uv run devkit sync --check`
- [x] **Task 1.2**: Adaptive constitution planned reading and the Doc-first lane in `references/documents.md` and `roles/documenter.md`, with guidance tests and sync outputs
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/`, `packages/devkit-adaptive/tests/`
  - _Requirements: AC-01, AC-04_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/bundles` and `rg -n "marked agreed" packages/devkit-adaptive/src`

## Phase 2: Living Spec

- [x] **Task 2.1**: Land rules 10-13 and 44-46 with the blueprint's non-rule edits, the glossary entry and the ADR reference repair; confirm the stale-wording rescan
  - **_Boundary**: `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/usecases/delivery/UC-advance-an-idea.md`, `docs/usecases/governance/UC-keep-the-living-spec-consistent.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/steering/glossary.md`, `docs/decisions/`
  - _Requirements: AC-05, AC-06, AC-07_
  - **Verification**: `uv run devkit rules check --ci`, `uv run devkit rules check docs/decisions/` and `rg -n '\[planned: (PROP|SPEC)-living-spec-guidance-cleanup\]' docs/`
