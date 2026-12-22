---
id: TASKS-close-sweep-follow-ups
spec: SPEC-close-sweep-follow-ups
plan: PLAN-close-sweep-follow-ups
---

# Task Breakdown: `SPEC-close-sweep-follow-ups` Close the small code sweep findings and open feedback

## Phase 1: Implementation
- [x] [T-01] Roll back an interrupted handoff
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/specs.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/proposals_
- [x] [T-02] Check a plan acceptance with the workflow parser
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/features/workflow/__init__.py`, `packages/devkit-spec/src/devkit_spec/features/governance/services/ownership.py`, `.devkit/architecture.toml`, `packages/devkit-spec/tests/integration/features/governance/test_ownership.py`, `packages/devkit-agt/src/devkit_agt/features/workflow/repositories/unit/decisions.py` (scope extension: the parser raised uncaught errors), `packages/devkit-agt/tests/integration/features/workflow/test_decisions.py` (scope extension: covers them)
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/governance_
- [x] [T-03] Remove code leftovers and complete the history help
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/policy/usecases/inspect.py`, `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/src/devkit_docs/features/governance/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_links/tests/test_rule.py`, `packages/devkit-docs/tests/`
  - _Requirements: AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit packages/devkit-docs/tests/integration packages/devkit-spec/tests/integration/features/policy_
- [x] [T-04] Correct the viewer page and drop unused frontend code
  - **_Boundary**: `extensions/devkit-viewer/frontend/`, `extensions/devkit-viewer/src/devkit_viewer/static/`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: just viewer test_
  - _Exit-Check: just viewer check_
- [x] [T-05] Correct guidance and documents
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/implementer.md`, `guides/install/bundle-recommendations.md`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
- [x] [T-06] Make tests prove their claim
  - **_Boundary**: `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`, `packages/devkit-spec/tests/`, `packages/devkit-docs/tests/`, `extensions/devkit-viewer/frontend/src/features/knowledge/FormalReading.test.ts`
  - _Requirements: AC-07_
  - _Depends-On: none_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
