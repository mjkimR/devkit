---
id: TASKS-lighter-spec-pipeline
spec: SPEC-lighter-spec-pipeline
plan: PLAN-lighter-spec-pipeline
---

# Task Breakdown: `SPEC-lighter-spec-pipeline` Relax spec pipeline constraints

## Wave 1
- [ ] [T-01] Delivery workflows, project policy, roles and use case: commit cadence, Planning feedback and reconcile closure
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-project-policy.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/usecases/delivery/UC-drive-development-to-integration.md`, `docs/decisions/2026-10/20261030-explicit-envelope-commits.md`, `docs/decisions/2026-12/20261210-record-commits-per-actor-turn.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_envelope_commit_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_feedback_guidance.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-12, AC-13_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_envelope_commit_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_feedback_guidance.py_
- [ ] [T-02] Proposal planning: moonshot by judgment and the size split screen
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`, `docs/decisions/2026-12/20261210-moonshot-by-judgment.md`
  - _Requirements: AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
- [ ] [T-09] Agent guidance playbook offers and the reconcile-contract fix in the spec rules
  - **_Boundary**: `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/governance/CAP-GOV-spec-rules.md`, `docs/decisions/2026-12/20261210-read-only-playbook-offer-non-blocking.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`
  - _Requirements: AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py_

## Wave 2
- [ ] [T-03] Commit cadence guidance in workflows, development worker and record references
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-bugfix.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/envelope.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_envelope_commit_guidance.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py packages/devkit-spec/tests/integration/bundles/spec/test_envelope_commit_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [ ] [T-04] Reconcile closure, low-effort reconcile and deferred-work citation guidance
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/completion.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/effort.md.jinja`, `packages/devkit-spec/tests/integration/bundles/spec/test_reconcile_closure_guidance.py`
  - _Requirements: AC-03, AC-04, AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_reconcile_closure_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [ ] [T-05] Planning guidance: moonshot by judgment, Planning feedback and the planning worker cadence
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py`
  - _Requirements: AC-01, AC-02, AC-06_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [ ] [T-06] Intake guidance: no size estimate, read-only playbook offers and the just-in-time completion read
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja`, `packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`
  - _Requirements: AC-05, AC-07, AC-08_
  - _Depends-On: T-02, T-09_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [ ] [T-07] Feedback guidance: Planning sweep envelopes and the question kind
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/references/sweep.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/references/template.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_feedback_guidance.py`
  - _Requirements: AC-02, AC-10_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_feedback_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [ ] [T-08] RULE-reconcile-contract fixes a non-canonical target path, with the complete verification
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/governance/usecases/reconcile_contract.py`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/reconcile_contract/`, `packages/devkit-spec/tests/integration/features/governance/test_reconcile_contract_base.py`
  - _Requirements: AC-11, AC-12_
  - _Depends-On: T-09_
  - _Exit-Check: uv run devkit rules test RULE-reconcile-contract_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/features/governance/test_reconcile_contract_base.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base f1ccad2e9_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run devkit sync --check_
