---
id: TASKS-lighter-spec-pipeline
spec: SPEC-lighter-spec-pipeline
plan: PLAN-lighter-spec-pipeline
---

# Task Breakdown: `SPEC-lighter-spec-pipeline` Relax spec pipeline constraints

## Wave 1
- [x] [T-01] Delivery workflows, project policy, roles and use case: commit cadence, Planning feedback and reconcile closure
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-project-policy.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/usecases/delivery/UC-drive-development-to-integration.md`, `docs/decisions/2026-10/20261030-explicit-envelope-commits.md`, `docs/decisions/2026-12/20261210-record-commits-per-actor-turn.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_envelope_commit_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_feedback_guidance.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-12, AC-13_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_envelope_commit_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_feedback_guidance.py_
- [x] [T-02] Proposal planning: moonshot by judgment and the size split screen
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`, `docs/decisions/2026-12/20261210-moonshot-by-judgment.md`
  - _Requirements: AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
- [x] [T-09] Agent guidance playbook offers and the reconcile-contract fix in the spec rules
  - **_Boundary**: `docs/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/capabilities/governance/CAP-GOV-spec-rules.md`, `docs/decisions/2026-12/20261210-read-only-playbook-offer-non-blocking.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`
  - _Requirements: AC-08, AC-11_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py_

## Wave 2
- [x] [T-03] Commit cadence guidance in workflows, development worker and record references
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-bugfix.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/envelope.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_envelope_commit_guidance.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py packages/devkit-spec/tests/integration/bundles/spec/test_envelope_commit_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [x] [T-04] Reconcile closure, low-effort reconcile and deferred-work citation guidance
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/completion.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/effort.md.jinja`, `packages/devkit-spec/tests/integration/bundles/spec/test_reconcile_closure_guidance.py`
  - _Requirements: AC-03, AC-04, AC-09_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_reconcile_closure_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [x] [T-05] Planning guidance: moonshot by judgment, Planning feedback and the planning worker cadence
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py`
  - _Requirements: AC-01, AC-02, AC-06_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [x] [T-06] Intake guidance: no size estimate, read-only playbook offers and the just-in-time completion read
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja`, `packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py`, `docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md` (scope extension: its spec-next sentence restates the split screen of CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning)
  - _Requirements: AC-05, AC-07, AC-08_
  - _Depends-On: T-02, T-09_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_playbook_discovery_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [x] [T-07] Feedback guidance: Planning sweep envelopes and the question kind
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/references/sweep.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/references/template.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_feedback_guidance.py`
  - _Requirements: AC-02, AC-10_
  - _Depends-On: T-01_
  - _Exit-Check: uv run --frozen pytest packages/devkit-spec/tests/integration/bundles/spec/test_feedback_guidance.py_
  - _Exit-Check: uv run devkit rules check_
- [x] [T-08] RULE-reconcile-contract fixes a non-canonical target path, with the complete verification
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

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `78c75e1c6`; observed base `f1ccad2e9`; tasks T-01, T-02, T-09.

1. Changes by file and task: T-01 `CAP-DLV-delivery-workflows` (Rule 18 replaced in landed form as
   **Record commits per actor turn**, Rule 15 closing-check sentence, the `collect-feedback` paragraph and the
   `feedback` table row), `CAP-DLV-project-policy` (Planning sweep paragraph), `CAP-DLV-delivery-roles` (worker row and
   paragraph), `UC-drive-development-to-integration` (step 2, extension 1b), `ADR-explicit-envelope-commits` (Context
   wording only), `ADR-record-commits-per-actor-turn` (reference repair) and the contract markers of
   `test_envelope_commit_guidance.py` and `test_feedback_guidance.py`. T-02 `CAP-DLV-proposal-planning` (**Moonshot by
   judgment**, **Moonshot material**, the split-screen sentence, **Minimal and target options**, **Divergence
   routing**) and reference repairs in `ADR-brief-only-moonshot-subagent` and `ADR-moonshot-by-judgment`. T-09
   `CAP-HARN-agent-guidance` (**Playbooks offered at intake; writing ones wait**), `CAP-GOV-spec-rules` section 3.10
   and its catalog Fix cell, the reference repair in `ADR-read-only-playbook-offer-non-blocking` and the contract
   markers of `test_playbook_discovery_guidance.py`.
2. Plan deviations and reasons: `CAP-DLV-delivery-roles` cites the landed rule ID instead of the draft wording; the
   `CAP-GOV-spec-rules` catalog table's Fix cell follows section 3.10 so the two do not contradict. ADR citations of
   the replaced rules are plain-text history ("the former ... rule") because the old IDs no longer resolve.
3. Checks run and results: `uv run devkit rules check` 0 errors; `just lint-check` passed; `just test-affected --base
   78c75e1c6` 43 passed; leaves ran the exit pytest files (7, 15 and 22 passed) and `devkit docs show` for the four
   new rule IDs. Type checks not run: the only Python edits are contract-marker strings. Union inspection: every
   changed path is in the admitted union and HEAD was unchanged; attribution is union-only.
4. Remaining issues: none; no expected failure carried. The Planning evidence material keeps the old rule ID as
   history.
5. Next-wave inputs, disposition and any user question: wave 2 guidance follows the landed rule texts; the bundle
   still says "every stage boundary" in `sdd-spec-feature.md`, `development-worker.md` and `test_role_contracts.py`
   (T-03). No user question.

### Wave 2 / attempt 1 — green

Starting HEAD `08e77cab6`; observed base `f1ccad2e9`; tasks T-03, T-04, T-05, T-06, T-07, T-08.

1. Changes by file and task: T-03 `workflows/sdd-spec-feature.md` (Commits bullet), `workflows/sdd-spec-bugfix.md`
   (reproduction test committed before its fix), `subagents/development-worker.md` step 10,
   `skills/spec/references/envelope.md` (sections 2, 4 and 5), `test_role_contracts.py`,
   `test_envelope_commit_guidance.py`; `worker-records.md` needed no change. T-04 `review-loop.md`, `completion.md`
   (closure bullet, Deferred Work steps folded), `effort.md.jinja` and new `test_reconcile_closure_guidance.py`. T-05
   `planning.md` (moonshot trigger and material, step 6 sweep record), `subagents/planning-worker.md`,
   `spec-delegate/SKILL.md`, `test_planning_citation_guidance.py`. T-06 `skills/spec/SKILL.md.jinja`,
   `backlog.md.jinja`, `spec-next/references/next-work.md`, `AGENTS.md.jinja`, `test_backlog_roles_guidance.py`,
   `test_playbook_discovery_guidance.py`, and the orchestrator's scope extension in `CAP-DLV-backlog-and-milestones`.
   T-07 `spec-feedback/SKILL.md`, `references/sweep.md`, `references/template.md`, `workflows/sdd-proposal.md`,
   `test_feedback_guidance.py`. T-08 `features/governance/usecases/reconcile_contract.py` (`fix()` with a
   `targets[]` value writer), the rule's `guide.md` and `tests/test_rule.py`. Orchestrator sync output:
   `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: bundle assets cite no Living Spec IDs (bundle self-containment of
   `agent-asset-writing`); the rule IDs stay in test contract markers. `planning-worker.md` already stated a
   per-turn cadence, so item B adds nothing there. T-07 updated two assertions of the older closure-example test in
   its own file after T-04 dropped the resolved finding from the example. `CAP-DLV-backlog-and-milestones` still
   named the `XL` split trigger, repaired as a recorded scope extension on T-06. The orchestrator ran `ruff format` on
   `test_feedback_guidance.py`.
3. Checks run and results: `just lint-check` exit 0; `just check devkit-spec` 0 errors; `just test-affected --base
   f1ccad2e9` 7970 passed, 4 skipped; `uv run devkit rules check` 0 errors; `uv run devkit sync --check` OK;
   `uv run devkit rules test RULE-reconcile-contract` passed (after sync); `uv run devkit workflow validate` all
   valid; e2e `test_integration.py` 23 passed (a leaf saw a transient failure while siblings edited). Union
   inspection: every changed path is in the admitted union and HEAD was unchanged; attribution is union-only.
4. Remaining issues: none; no expected failure carried.
5. Next-wave inputs, disposition and any user question: final wave; review-refine next. No user question.


### Wave 2 / attempt 2 — green

Starting HEAD `af6415b85`; observed base `f1ccad2e9`; tasks T-05, T-06, T-07, T-08 (review and reconcile repairs
inside their boundaries).

1. Changes by file and task: T-05 `planning.md` step 6 and `test_planning_citation_guidance.py`; T-07 `sweep.md`,
   `workflows/sdd-proposal.md` and `test_feedback_guidance.py` (a Planning run also writes a `feedback` envelope when
   the latest one is not PASS; the sweep test is unmarked); T-08 `reconcile_contract.py` docstring and the rule
   `guide.md` (dropped tag or anchor, duplicate wording); T-06 extension `CAP-DLV-backlog-and-milestones` (Backlog
   paragraph). Living Spec repairs by the orchestrator: `CAP-DLV-delivery-workflows`, `CAP-DLV-project-policy`,
   `CAP-GOV-spec-rules`, `ADR-record-commits-per-actor-turn`. Orchestrator sync output: `.devkit/installation.json`
   (sync output).
2. Plan deviations and reasons: the not-PASS write condition keeps the `collect-feedback` exit passable after a FAIL
   envelope (review-01 P2); three user-held Non-Goal items are tracked as open feedback (reconcile-check-01).
3. Checks run and results: `just lint-check` exit 0; `just check` 0 errors; `just test-affected --base f1ccad2e9`
   (mode=full fallback) 7970 passed, 4 skipped; `uv run devkit rules check` 0 errors; `uv run devkit sync --check`
   OK; `uv run devkit rules test RULE-reconcile-contract` passed.
4. Remaining issues: none; no expected failure carried.
5. Next-wave inputs, disposition and any user question: final wave complete; no user question.
