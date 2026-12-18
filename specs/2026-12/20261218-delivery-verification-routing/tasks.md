---
id: TASKS-delivery-verification-routing
spec: SPEC-delivery-verification-routing
plan: PLAN-delivery-verification-routing
---

# Task Breakdown: `SPEC-delivery-verification-routing` Verify delegated work and route delivery requests consistently

## Wave 1

- [ ] [T-01] Compare support snapshots including the real index
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_support_index.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_support_index.py_
  - _Exit-Check: just lint-check_

- [ ] [T-02] Clarify committed worker validation
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/worker.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_scope_extension_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_worker_validation_guidance.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_worker_validation_guidance.py_
  - _Exit-Check: just check_

- [ ] [T-03] Report and review residual handoff targets
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/services/residual.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/handoff.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/post-handoff.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py`, `packages/devkit-spec/tests/integration/features/proposals/test_proposal_handoff.py`, `packages/devkit-spec/tests/integration/features/proposals/test_handoff_residual.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_post_handoff_guidance.py_
  - _Exit-Check: just test-affected --base a1d1de043_

- [ ] [T-04] Pin idle ranking inputs
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_unit_dependency_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_next_snapshot.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_unit_dependency_guidance.py_
  - _Exit-Check: uv run devkit rules check_

- [ ] [T-05] Route explicit playbook requests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/playbooks.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`, `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/playbook_skill.py`, `packages/devkit-dist/tests/integration/features/distribution/test_playbook_get.py`, `packages/devkit-dist/tests/integration/features/distribution/test_playbooks.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py_
  - _Exit-Check: uv run devkit sync --check_
