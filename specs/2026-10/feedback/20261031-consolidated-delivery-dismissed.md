---
id: FB-consolidated-delivery-dismissed
title: Delivery feedback, dismissed
summary: Delivery stages, handoff, worker boundaries, planning, scheduling, guidance tests and verification.
target: docs/behavior/capabilities/delivery/
status: dismissed
created_at: 2026-10-31
aliases:
  - FB-compacted-delivery-dismissed
  - FB-attention-base-check-differs-from-verify
  - FB-automatic-review-managed-sync
  - FB-cross-package-bundle-fixture-needs-host-round-trip
  - FB-handbook-journey-misses-handoff-commit
  - FB-handoff-carries-proposal-stage-decision
  - FB-handoff-premise-drift-unreported
  - FB-intent-stage-lists-a-proposal-artifact
  - FB-nested-project-paths-in-integration-and-worker
  - FB-parallel-planning-feedback-id-collision
  - FB-permission-review-deadline-retry
  - FB-planning-decisions-without-worker-questions
  - FB-received-feedback-status-during-planning
  - FB-review-refactor-cited-sections-embed-the-route
  - FB-specify-boundary-commit-refused-by-task-coverage
  - FB-spike-complete-without-evidence
  - FB-split-feedback-disposition-outside-scope
  - FB-target-docs-not-scaffoldable-after-new
  - FB-guidance-tests-pin-sentences-across-files
  - FB-shared-rule-with-planning-dependency
  - FB-bugfix-reference-carries-evidence-procedure
  - FB-discovery-scratch-in-deep-research-namespace
  - FB-envelope-scope-extension-prose-duplicates-cli
  - FB-narrow-planned-marker-inspection
  - FB-relax-draft-pickup
  - FB-scope-collect-omits-scheduling-decision
  - FB-wave-replay-script-shipped-inline
  - FB-worker-continue-on-sync-drift
---

# [FB-consolidated-delivery-dismissed] Delivery feedback, dismissed

## FB-attention-base-check-differs-from-verify

- **Symptom**: Adaptive assignments capability does not say list base-not-ancestor uses HEAD while verify base uses the return's final commit
- **Response**: Already covered by `CAP-DLV-adaptive-assignments` §4; no contract edit needed
- **Reason**: §4 states that `list` base-not-ancestor compares HEAD with the base, that the `verify` `base` check compares the return's final commit, that closed assignments render observed fields as `-` (`"observed": null` in JSON), that each list line carries its own `status`, and that `head-moved` signals HEAD moving past the return.

## FB-automatic-review-managed-sync

- **Symptom**: Automatic review treats sanctioned sync as forbidden direct edits
- **Response**: Dismissed outcome
- **Reason**: dismissed. The observation concerns host-level automatic permission review prompt/policy in OpenAI Codex, which mistakenly interpreted the direct-edit prohibition as forbidding the sanctioned recovery generator (`devkit sync`). devkit repository code does not own or configure the host's automatic review model behavior.

## FB-cross-package-bundle-fixture-needs-host-round-trip

- **Symptom**: A test in another package that copies a changed bundle manifest forces a Host round trip
- **Response**: Normal behavior: development-worker Tier B stops before a non-adjacent write by design, and the brittle fixture is already hardened (harness test_bundle regex with a count)
- **Reason**: Name foreseeable cross-package fixture tests in the initial scope instead; widening Tier B would need a proposal.

## FB-handbook-journey-misses-handoff-commit

- **Symptom**: Handbook proposal journey misses the composed handoff commit
- **Response**: Dismissed by the user
- **Reason**: the release handbook is refreshed only when a release requests it, and that refresh finds stale pages itself (`just handbook status`, `HANDBOOK_STALE`). Development does not track handbook drift.

## FB-handoff-carries-proposal-stage-decision

- **Symptom**: Spec handoff carries a plan-accept decision record whose stage is not in the spec workflow
- **Response**: Intended behavior, already documented in `CAP-DLV-proposal-planning` rule 12
- **Reason**: The carried record retains the proposal stage under the spec's workflow binding, satisfies no spec stage and serves only the acceptance audit trail; `handoff.py` `_record_gates` and `test_proposal_handoff_records.py` pin this shape.

## FB-handoff-premise-drift-unreported

- **Symptom**: Proposal premises changed between plan-accept and Development are found only by reading history
- **Response**: Dismissed outcome
- **Reason**: Dismissed after reassessment. Checking accepted premises against the current base remains the responsibility of the Host and Development worker. In the reported case the worker found the change and incorporated it into the work. Handoff change notifications would be a convenience feature; this observation establishes no missed premise change. No additional notification or checking procedure is introduced.

## FB-intent-stage-lists-a-proposal-artifact

- **Symptom**: The direct-delivery intent stage lists a proposal artifact
- **Response**: not a defect
- **Reason**: the proposal path applies to units handed off from a proposal, which Routes 3 and 4 bind to direct-delivery or bugfix

## FB-nested-project-paths-in-integration-and-worker

- **Symptom**: Integration readiness and worker runners assume the project is the Git top level
- **Response**: dismissed by the user's decision
- **Reason**: devkit's root contract (`find_project_root` / `require_devkit_root`) makes the Git top level the devkit root and refuses a `.devkit/` below it with `DEVKIT_ROOT_NESTED`, so nested projects are unsupported and the partial project-prefix handling in `native_handoff`, composed plan-accept, scope, policy, `generated` and `worker inspect` was removed instead.

## FB-parallel-planning-feedback-id-collision

- **Symptom**: Parallel Planning branches record the same feedback ID unnoticed
- **Response**: Dismissed
- **Reason**: separate branches can independently record the same observation, but the existing integration procedure incorporates the current base and runs cumulative rules before landing. `RULE-document-reference` detects duplicate IDs in the combined tree, as the recorded incident demonstrates. Keep the existing recovery: retain one observation, remove the duplicate and rerun verification. No additional cross-branch reservation or prevention mechanism is needed.

## FB-permission-review-deadline-retry

- **Symptom**: Automatic permission review deadlines interrupted local verification
- **Response**: Dismissed outcome
- **Reason**: dismissed. The observation concerns intermittent deadline timeouts in the external OpenAI Codex automatic permission approval review service during exec calls. devkit repository packages do not operate the external approval review backend.

## FB-planning-decisions-without-worker-questions

- **Symptom**: Record Planning decisions without a preceding worker question
- **Response**: Dismissed
- **Reason**: proposal/PADR documents retain Planning direction and rationale, the spec records the agreed contract, and gates record approvals; a separate decision record without a worker question would duplicate these existing artifacts.

## FB-received-feedback-status-during-planning

- **Symptom**: Status of feedback a proposal fixes directly is ambiguous
- **Response**: Dismissed by the user
- **Reason**: `source-feedback.md` already answers it. A direct-fix source stays `open` through Planning and handoff, because they do not verify a fix, and completion sets it to `resolved`. This item's own source was handled that way.

## FB-review-refactor-cited-sections-embed-the-route

- **Symptom**: review-refactor application sections embed the overall-refactor route
- **Response**: Dismissed by the user's decision
- **Reason**: `CAP-DLV-performance-pass` already selects its feature route through an explicit override of the cited text. Current routing is defined; removing that documentation duplication alone does not justify separate work. Keep the existing override and behavior.

## FB-specify-boundary-commit-refused-by-task-coverage

- **Symptom**: Commit gate refuses the specify stage boundary until tasks cover every AC
- **Response**: Dismissed outcome
- **Reason**: Dismissed as a skill-versus-stage boundary misunderstanding. The existing sdd-spec-feature specify stage lists spec-specify, spec-plan and spec-tasks together, requires all three nonskeleton documents and lint-clean, and declares all three as its artifacts. A spec.md-only commit is not that stage boundary. Verified with `devkit workflow show sdd-spec-feature`; task coverage continues to guard the real boundary. No rule relaxation or implementation change is needed.

## FB-spike-complete-without-evidence

- **Symptom**: Proposal spike reports done before substantive Planning evidence exists
- **Response**: Dismissed outcome
- **Reason**: Dismissed after reassessment. Spike is an optional investigation stage; necessary investigation and review remain responsibilities of the existing Planning and Challenger procedures. The observed evidence concerns the CLI's `done` display, not a proposal incorrectly accepted because required investigation was omitted. A separate completion mechanism is not justified by this case. No workflow or runtime change is made.

## FB-split-feedback-disposition-outside-scope

- **Symptom**: A Planning split leaves promoted source feedback pointing at the narrowed proposal
- **Response**: Dismissed under `ADR-feedback-lifecycle-ledger`
- **Reason**: promotion closes the originating feedback. Subsequent splitting or completion is tracked in the receiving work, without reopening the source or requiring a new source disposition. No additional Planning-worker permission to maintain terminal feedback is needed. The original observation is retained as history.

## FB-target-docs-not-scaffoldable-after-new

- **Symptom**: No command adds target-docs.md to a proposal bundle created without it
- **Response**: Dismissed: no additional CLI or asset is planned
- **Reason**: Adding a scaffold command or template for an existing proposal is not required by the current contract; manual authoring using the blueprint structure in `CAP-DLV-proposal-planning` section 4.4 is sufficient.

## FB-guidance-tests-pin-sentences-across-files

- **Symptom**: Spec bundle guidance tests pin exact sentences, and some pin one rule in two files
- **Response**: Dismissed. Keep the existing guidance assertions.
- **Reason**: Revisit if a cross-file assertion actually blocks an edit constrained by the size budget.

## FB-shared-rule-with-planning-dependency

- **Symptom**: Planning has no procedure for a rule that a depends_on proposal still in Planning also changes
- **Response**: Dismissed. Keep separate rule drafts and the Planning procedure for citing dependencies.
- **Reason**: Planning no longer edits the shared capability. Revisit if a sibling replacement prevents Development from applying a draft.

## FB-bugfix-reference-carries-evidence-procedure

- **Symptom**: spec-specify's bugfix reference also owns the reproduce and fix-verify evidence procedure
- **Response**: Dismissed. Keep the evidence procedure in `references/bugfix.md`.
- **Reason**: The placement is deliberate and the verification stage already routes to `spec-specify`.

## FB-discovery-scratch-in-deep-research-namespace

- **Symptom**: The discovery skill keeps scratch in the deep-research skill's transient directory
- **Response**: Dismissed. Keep the shared scratch location.
- **Reason**: Run names already distinguish the skills. Revisit if one skill cleans up another's files.

## FB-envelope-scope-extension-prose-duplicates-cli

- **Symptom**: worker-records.md restates the scope-extension field constraints the envelope CLI already enforces
- **Response**: Dismissed. Keep the field constraints in the worker guidance.
- **Reason**: Removing the explanation saves little and requires changing a pinned test.

## FB-narrow-planned-marker-inspection

- **Symptom**: Planned-marker inspection at reconcile could cover fewer documents
- **Response**: Dismissed. Keep full planned-marker inspection at reconciliation.
- **Reason**: No failure or cost was demonstrated. A narrower scan risks leaving a delivered rule marked planned. Revisit with measured inspection cost.

## FB-relax-draft-pickup

- **Symptom**: Draft pickup could need fewer conditions
- **Response**: Dismissed. Keep the draft pickup conditions.
- **Reason**: No particular step was shown to block queued work. The earlier non-goal alone supplies no such case.

## FB-scope-collect-omits-scheduling-decision

- **Symptom**: devkit spec scope collect leaves the sequential/parallel decision to SKILL.md prose
- **Response**: Dismissed. Retain the evidence-only behavior of `devkit spec scope collect` under `ADR-collect-only-scope-observation`.
- **Reason**: The caller owns scheduling. Reconsider if a scheduling error occurs.

## FB-wave-replay-script-shipped-inline

- **Symptom**: spec-orchestrate's recovery reference ships an inline Python wave-replay script importing internal modules
- **Response**: Dismissed. Keep the inline replay script and its test.
- **Reason**: The test executes the shipped script. Revisit if it misses a breakage or another consumer needs replay.

## FB-worker-continue-on-sync-drift

- **Symptom**: A development worker could continue on sync check drift instead of stopping
- **Response**: Dismissed. Keep the worker stop on synchronization drift.
- **Reason**: Continuing could return drift with a change. Revisit if a worker encounters an actual stop outside its write scope.
