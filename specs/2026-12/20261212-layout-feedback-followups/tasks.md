---
id: TASKS-layout-feedback-followups
spec: SPEC-layout-feedback-followups
plan: PLAN-layout-feedback-followups
---

# Task Breakdown: `SPEC-layout-feedback-followups` Layout feedback follow-ups

- [ ] **Task 1**: List `new --with-target-docs` among the writes the `ProposalInPlanningError` docstring names
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/base/errors.py`, `specs/2026-12/20261211-feedback-followups/feedback/in-planning-error-docstring-omits-target-docs.md`
  - _Requirements: AC-01, AC-04_
  - **Verification**: `just lint-check`
- [ ] **Task 2**: Document the new top-level directory convention in the rule remediation, guide and capabilities, with a rule test
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/governance/usecases/proposal_boundaries.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/proposal_boundaries/guide.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/proposal_boundaries/tests/test_rule.py`, `docs/capabilities/governance/CAP-GOV-spec-rules.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `specs/2026-12/20261211-workspace-layout-and-docs/feedback/boundaries-cannot-name-new-top-level-roots.md`, `.devkit/managed/spec/rules/proposal_boundaries/guide.md` (sync output), `.devkit/managed/spec/rules/proposal_boundaries/tests/test_rule.py` (sync output)
  - _Requirements: AC-02, AC-03, AC-04_
  - **Verification**: `uv run --frozen pytest packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/proposal_boundaries/tests -q`
