---
id: TASKS-proposal-purpose
spec: SPEC-proposal-purpose
plan: PLAN-proposal-purpose
---

# Task Breakdown: `SPEC-proposal-purpose` Keep each proposal's original purpose clear through delivery

Each task writes the rule drafts its contract-marked tests name into their owner documents.

- [x] **Task 1**: The scaffold and the template ask for the purpose first, and handoff carries it first
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md`, `packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py`, `packages/devkit-development/tests/unit/features/proposals/test_proposal_body.py`, `docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md`, `docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md`, `docs/work/proposals/README.md`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py packages/devkit-development/tests/unit/features/proposals/test_proposal_body.py`
- [x] **Task 2**: Authoring, Planning and acceptance guidance state, keep and show the purpose
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/proposals-catalog.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/backlog.md.jinja`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review-proposal/SKILL.md`, `packages/devkit-development/tests/integration/bundles/spec/test_proposal_purpose_guidance.py`, `docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md`, `docs/behavior/capabilities/delivery/CAP-DLV-proposal-acceptance.md` (scope extension: its list of what the Host presents restates CAP-DLV-proposal-planning#purpose-shown-at-acceptance), `.devkit/installation.json` (sync output)
  - _Requirements: AC-03, AC-05, AC-07, AC-08_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/spec`
- [x] **Task 3**: The challenger, the final review and `spec-specify` use the purpose
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/lens-fan-out.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/review-loop.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md`, `packages/devkit-development/tests/integration/bundles/spec/`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`
  - _Requirements: AC-02, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/spec`
- [x] **Task 4**: Replay the `PROP-feature-intent` draft with one fresh `challenger` and record the result
  - **_Boundary**: `specs/2026-12/20261226-proposal-purpose/materials/challenger-replay.md`
  - _Requirements: AC-06_
  - **Verification**: the record holds the prompt, the answer, the verdict against AC-06 and the limits
