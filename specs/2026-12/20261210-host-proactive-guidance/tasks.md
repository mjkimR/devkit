---
id: TASKS-host-proactive-guidance
spec: SPEC-host-proactive-guidance
plan: PLAN-host-proactive-guidance
---

# Task Breakdown: `SPEC-host-proactive-guidance` Host-proactive delivery guidance

## Phase 1: Implementation

- [x] **Task 1**: One owner for acceptance, landing and handoff; Planning by an orchestrating Host
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review-proposal/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worktree.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/workflow-signals.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_git_operator.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_host_proactive_guidance.py`
  - _Requirements: AC-01, AC-02, AC-05_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_git_operator.py packages/devkit-spec/tests/integration/bundles/spec/test_host_proactive_guidance.py`
- [x] **Task 2**: Host-answered questions, their listing, direct-mode records and question `context`
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/envelope.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_host_proactive_guidance.py`
  - _Requirements: AC-03, AC-04, AC-06_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_host_proactive_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_answer_decider_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_bundle_budgets.py`
- [x] **Task 3**: Living Spec non-rule text and projection
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md`, `docs/capabilities/delivery/CAP-DLV-human-interaction.md`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-07_
  - **Verification**: `uv run devkit sync --check` and `uv run devkit rules check`
