---
id: TASKS-decision-scope-in-planning
spec: SPEC-decision-scope-in-planning
plan: PLAN-decision-scope-in-planning
---

# Task Breakdown: `SPEC-decision-scope-in-planning` Distinguish protected decisions from current design choices

## Phase 1: Implementation
- [x] **Task 1.1**: Route assessment, handoff and exclusion review through shared guidance with contract tests
  - **_Boundary**: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md, packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md, packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md, packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md, packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md, packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md, packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md, packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py, packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py, .devkit/installation.json (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles` and `uv run devkit sync --check`
- [ ] **Task 1.2**: Replay frozen cases at Planning and after transfer, including a fresh developer simulation
  - **_Boundary**: specs/2026-12/20261226-decision-scope-in-planning/cases.md, specs/2026-12/20261226-decision-scope-in-planning/expectations.md, specs/2026-12/20261226-decision-scope-in-planning/replay.md
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: Compare independent verdicts and developer checks against every row of expectations.md.
