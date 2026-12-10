---
id: PROP-lighter-spec-pipeline-target
title: Target Living Spec Structure for PROP-lighter-spec-pipeline
status: draft
proposal: SPEC-lighter-spec-pipeline
created_at: 2026-12-10
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
  - file: docs/decisions/2026-11/20261102-delivery-classification.md
  - file: docs/decisions/2026-10/20261030-explicit-envelope-commits.md
  - file: docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md
  - file: docs/decisions/2026-11/20261102-decision-ledger.md
---

# [Blueprint] PROP-lighter-spec-pipeline: Target Living Spec Structure

The Planning decisions carried in section 5 of `spec.md` settle the design, with the user's answers in
historical Git `f1ccad2e935cf0e18bfb82792f3a77cf93478a39:docs/proposals/PROP-lighter-spec-pipeline/envelopes/answer-01.yaml` to `answer-03.yaml` and the re-scope folded. Items carry the numbers of that section's Design list.
Line numbers are at HEAD `ee26e42ae`. A replaced rule's citations are repaired in the same change.

## 1. System Capabilities Plan (docs/capabilities/)

### CAP-DLV-delivery-workflows

#### Rule drafts

1. **Record commits per actor turn** (B): Replaces **Stage commits and record-only opt-in**. WHEN another actor
   will read an executor's records (a worker return, a gate request, a review dispatch, integration preparation),
   the executor MUST have committed them with ordinary Git hooks; consecutive stage records of one actor turn MAY
   share one commit. The executor MUST commit code before a review reads it, a reproduction test before its fix, an
   `answer` record before its fold, a `resolution` with its fix, a wave handoff with its source, and its records
   after each independent `code-reviewer` or `reconcile-reviewer` return. Accompanying source and document changes,
   Planning returns, acceptance and decision transactions, the Living Spec reflection with its reconcile resolution
   and problem or emergency work keep their combined manual commits. For one fully authored envelope as the sole
   pending file, the executor MAY use `devkit workflow envelope commit --unit DIR --file envelopes/NAME.yaml`
   (`CAP-DLV-workflow-envelopes`); review, reverify, final-report and no-findings feedback envelopes are eligible
   after their associated work is committed. Evidence SHAs remain unchanged. Integration preparation follows record
   commit; a changed HEAD invalidates older preparation. A known Git, hook or signing failure uses same-file retry
   after fixing the cause, while uncertain effects require inspection. This adds no approval, push or merge
   authority. At feature `specify`, uncommitted Screens are reviewed against the last committed HEAD with an
   uncommitted-draft assumption. Findings are folded before `spec-plan` and `spec-tasks`; after
   `RULE-task-coverage` passes, spec, plan, tasks and associated UX review records share one ordinary manual commit.
   A review record is not detached while its reviewed spec remains uncommitted. Source guidance checks:
   `packages/devkit-spec/tests/integration/bundles/spec/test_envelope_commit_guidance.py` and
   `packages/devkit-spec/tests/integration/bundles/spec/test_feedback_guidance.py`.

#### Edited in place (ID kept)

- **`activity-effort` sets the review, never the floor** (item 2, user `q1` of `worker-02`): the sentence "A closing
  check re-verifies the whole reflection, names the earlier reconcile-check in its summary and repeats each finding
  with `resolution: resolved` or `resolution: waived` and a waiver reason." becomes "A closing check re-verifies the
  whole reflection, names the earlier reconcile-check in its summary and repeats each earlier finding still open or
  waived, the waived ones with a waiver reason; a finding it resolved is cited by the earlier record." The effort
  floor, the reviewers per effort and the rest of the rule are unchanged.
- Envelope table, `feedback` row (item 1, line 488): "the executor; each Planning run supplies fresh coverage" becomes
  "the executor; a Planning run's first return and every run with observations write one; a later run whose enabled sweep completes with none records `swept=PASS recorded=0` on its `worker`
  envelope".
- Proposal `collect-feedback` paragraph (item 1, line 407): "Before every Planning return (including questions), the
  executor writes fresh sweep evidence, then its single worker record." becomes "Before every Planning return
  (including questions), the executor sweeps the run; it writes a `feedback` envelope on the first return and
  whenever the sweep records an observation or incomplete coverage, and when a later enabled sweep completes with no
  observation records `swept=PASS recorded=0` as a check of its single `worker` record." The kept stage-off,
  requested-only and FAIL sentences (lines 409-410) are unchanged. The Development `collect-feedback` and `final-change-report` rows are unchanged.

### CAP-DLV-project-policy

#### Edited in place (ID kept)

- Planning sweep paragraph (item 1, lines 256-262): "writes fresh feedback evidence before its single worker
  record. A prior PASS does not cover later work." becomes "writes a `feedback` envelope on the run's first return
  and whenever it records an observation or incomplete coverage; a later enabled sweep that completes with no
  observation records `swept=PASS recorded=0` on its single worker record instead. A prior PASS does not cover later
  work without that check." The stage-off, requested-only and FAIL sentences are unchanged. "Rejection uses recorded coverage" adds "(the latest
  `feedback` envelope or the latest `worker` record's `swept` check)". The rest is unchanged.

### CAP-DLV-delivery-roles

#### Edited in place (ID kept)

- B: the `development-worker` row (line 118) "committed at every stage boundary" and the worker paragraph (line 213)
  "commits at every stage boundary" become "commits its records per actor turn
  (`CAP-DLV-delivery-workflows` the **Record commits per actor turn** draft)".

### CAP-DLV-proposal-planning

#### Rule drafts

1. **Moonshot by judgment** (item 6): Replaces **Moonshot in Planning**. WHEN a Planning turn at `medium` or `high`
   effort finds the proposal's direction open, the Planning runner (the Host in `direct` mode or the
   `planning-worker`) MAY spawn `moonshot` (`CAP-DIST-agent-projections#moonshot-subagent`) on its own judgment,
   and MUST spawn it when the user asks; a missing or `unsupported` moonshot is named in that turn's `worker`
   summary, never an alternative the runner writes itself. A `low` turn runs questions only
   (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`). Review only.
   Entrypoints: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/SKILL.md`
2. **Moonshot material** (item 6): Replaces **Moonshot record**. WHEN a Planning turn runs `moonshot`, the Planning
   runner MUST save its return and the classification of its divergences as one material in the proposal's
   `materials/`, noting `isolation: brief only` when the host status is not `native`. Review only.
   Entrypoints: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`

#### Edited in place (ID kept)

- **Backlog changes only a draft not in Planning** (item 4): the sentence beginning "When estimating, and before
  Planning, a direct acceptance or a session reclassification of a draft carrying a pre-existing `XL` label" becomes
  "When a draft shows mixed task kinds or goals that can be verified, shipped and rolled back separately, the Host
  SHOULD propose a split to the user before Planning, a direct acceptance or a session reclassification." The
  following sentence keeps "`size` decides no split and no eligibility" and drops "an `XL` draft starts Planning,
  attaches and is accepted like any other". The rest is unchanged.
- **Minimal and target options** (item 6): "or skips `moonshot` at `medium` or `high` effort" becomes "or runs at
  `medium` or `high` effort without `moonshot`"; the ID, cited by `ADR-bidirectional-planning-criticism`, is kept.
- **Divergence routing** (item 6): "a lacked-context or no-better one to the count only" becomes "a lacked-context or
  no-better one to the moonshot material only".

### CAP-HARN-agent-guidance

#### Rule drafts

1. **Playbooks offered at intake; writing ones wait** (item 9): Replaces **Playbooks offered at intake, run on
   confirmation**. Playbooks are occasional procedures, not part of routine delivery. The `spec` skill runs one
   `devkit playbook search "<English query>" --limit 3 --max-bytes 4096` as the first step of a new task intake,
   before classification (`ADR-decision-ledger`). Intake is a `/spec <intent>` or a user's own message outside the
   agreed scope of the current task; continuations, same-task follow-ups, explicit entries, steps inside a selected
   playbook and information-only questions skip it, and so does every later intake once the user declines
   playbooks for the conversation; a declined candidate is not offered again. A candidate is offered, in at most one
   line with the classification statement, only when its description names the operation the request asks for
   (never a topic match), covers the main operation and fits the requested scope; scores never decide. Nothing of it
   runs before the user invokes it. WHEN the candidate's description does not state that it is read-only, the
   intake reply MUST end with the offer and wait for the answer before a Unit,
   branch or edit is created; a read-only candidate is named with the classification statement and the task
   continues. No match and search errors stay silent. The post-selection procedure is the `spec` reference
   `references/playbooks.md`, read only on a match; no `spec-playbook` skill exists. Explicit invocation through
   `devkit-playbook` and failing-rule remediation stay available.

### CAP-GOV-spec-rules

#### Edited in place (ID kept)

- §3.10 `RULE-reconcile-contract` (item 12c): a `targets[].file` that is a safe relative path but not in canonical form
  becomes fixable: `devkit rules fix` rewrites it to `normalize_relpath(file)`
  (`packages/devkit-core/src/devkit_core/core/paths.py`); the section's "Not fixable" applies to every other
  finding. The rule's severity and its other checks are unchanged.

## 2. Use cases (docs/usecases/)

- `UC-drive-development-to-integration` (B): step 59 "commits at every stage boundary" and the extension at line 91-92
  "commits at every stage boundary" become "commits its records per actor turn".

## 3. Decisions (docs/decisions/)

- `ADR-record-commits-per-actor-turn` (B): supersedes in part `ADR-delivery-classification` (workers commit at
  stage boundaries); handoff adds the reciprocal pointer. `ADR-explicit-envelope-commits` stays in force, and its
  Context wording that assumes stage-boundary commits gets a wording repair only.
- `ADR-moonshot-by-judgment` (item 6): supersedes in part `ADR-brief-only-moonshot-subagent`; handoff adds the
  reciprocal pointer.
- `ADR-read-only-playbook-offer-non-blocking` (item 9): supersedes in part `ADR-decision-ledger`; handoff adds the
  reciprocal pointer.

## 4. Guidance-only changes (no Living Spec rule)

Paths under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`:

- item 1: `skills/spec-feedback/references/sweep.md` "Planning run coverage", `workflows/sdd-proposal.md` line 121
  and `skills/spec/references/planning.md` step 6 follow the edits above.
- item 2: `skills/spec/references/review-loop.md` "Reconcile finding closure", `skills/spec/references/envelope.md`
  and `skills/spec/references/completion.md` follow the Rule 15 edit.
- item 3: `skills/spec/references/effort.md.jinja` Unit-path `low` cell reads "self-checked reconcile, recorded as a
  `reconcile-check` envelope"; no rule change.
- item 4: `skills/spec/SKILL.md.jinja` proposal row drops "estimate `size` ... state it with `planning_effort` at
  intake" (keeps `planning_effort`); `skills/spec/references/backlog.md.jinja` "Size estimates and the split
  screen" and `skills/spec-next/references/next-work.md` follow the rule 13 edit; tests:
  `test_backlog_roles_guidance.py`.
- item 6: `skills/spec/references/planning.md` moonshot bullets, `subagents/planning-worker.md` and
  `skills/spec-delegate/SKILL.md` follow the drafts and edits; tests: `test_planning_citation_guidance.py`.
- item 7: `AGENTS.md.jinja` "Classification and Authority" keeps `devkit spec policy` before classification and moves
  the `references/completion.md` read to approaching review or completion.
- item 9: `skills/spec/SKILL.md.jinja` intake steps follow the CAP-HARN draft; tests:
  `test_playbook_discovery_guidance.py`. No managed playbook states that it is read-only today, so the effect is
  prospective.
- item 10: `skills/spec/references/completion.md` "Deferred Work" folds step 4 into step 3 ("cite ... by full ID,
  confirmed with `devkit docs resolve <ID>`"); no rule validates IDs cited in `reconcile.md`.
- item 12c code: `packages/devkit-spec/src/devkit_spec/features/governance/usecases/reconcile_contract.py` gains
  `fix()` for the canonical-path finding (not the bundle shim); an entry whose normalized path already exists is
  reported, not rewritten.
- item 11: `skills/spec-feedback/SKILL.md` narrows the `question` kind to a guess that changes a deliverable
  (`references/template.md` in step) and drops the "Feedback recorded" echo line, keeping "Feedback exists".
- B: `workflows/sdd-spec-feature.md`, `workflows/sdd-spec-bugfix.md` "Commits", `subagents/development-worker.md`,
  `subagents/planning-worker.md` and `skills/spec/references/worker-records.md` follow the B draft; tests:
  `test_role_contracts.py`, `test_envelope_commit_guidance.py`.
