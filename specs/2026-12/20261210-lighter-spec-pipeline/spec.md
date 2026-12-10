---
id: SPEC-lighter-spec-pipeline
title: Relax spec pipeline constraints
summary: Relax spec-pipeline guidance and checks that constrain work without protecting an invariant, and commit workflow records once per actor turn, keeping every stage, gate and Hard Invariant.
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-DLV-delivery-workflows, CAP-DLV-proposal-planning, CAP-DLV-project-policy, CAP-DLV-delivery-roles, CAP-HARN-agent-guidance, CAP-GOV-spec-rules]
related_usecases: [UC-drive-development-to-integration]
workflow: sdd-spec-feature
---
# [SPEC-lighter-spec-pipeline] Relax spec pipeline constraints

## 1. Problem Statement & Motivation

Handed off from proposal PROP-lighter-spec-pipeline on 2026-12-10.
- **Preserved Materials**: `docs/materials/2026-12/20261210-lighter-spec-pipeline`
- Target Docs Blueprint: `PROP-lighter-spec-pipeline-target` (Living Spec targets for this plan and reconcile.md)

The spec pipeline carries guidance and checks that constrain work without protecting an invariant: reads, waits,
records and severities that cost every run. Planning verified each candidate against the repository (historical Git
`f1ccad2e935cf0e18bfb82792f3a77cf93478a39:docs/proposals/PROP-lighter-spec-pipeline/envelopes/scout-04.yaml` to
`scout-06.yaml`) and kept those whose relaxation leaves every stage, gate and Hard Invariant in place. The commit
cadence (B) is the largest item; its evidence
(`docs/materials/2026-12/20261210-lighter-spec-pipeline/20261210-lighter-spec-pipeline-evidence.md`): over 286 Units
the median is 7 record-only commits against 2 code commits, and 4,117 of 5,843 non-merge commits (70.5%) touch only
records, mostly manual commits at each stage boundary.

Hypothesis: removing these constraints shortens Planning and Development runs and their record churn without
weakening `ARCH-04-2-delivery-policy` sections 1.3 and 5 or `CAP-DLV-delivery-workflows` Rules 9, 12 and 15.

The decisions are `ADR-record-commits-per-actor-turn`, `ADR-moonshot-by-judgment` and
`ADR-read-only-playbook-offer-non-blocking`; the use case whose steps change is `UC-drive-development-to-integration`.

## 2. User Stories

- **US-1**: As an executor agent, I want to commit my records once per actor turn at the points another actor reads
  them, so that a Unit carries fewer record-only commits without any record going unread or lost to review.
- **US-2**: As a Planning runner, I want to skip a feedback envelope, a moonshot call and a size estimate when they
  add nothing to the run, so that Planning spends its effort on the direction.
- **US-3**: As a Development worker, I want reconcile closure, low-effort reconcile, deferred-work citation and the
  completion read stated once and where I need them, so that I repeat no closed finding and read no guide early.
- **US-4**: As a user, I want a read-only playbook candidate named without stopping the task, so that only a writing
  procedure waits for my answer.
- **US-5**: As a spec author, I want `devkit rules fix` to rewrite a non-canonical `reconcile.md` target path, so that
  a path-form mistake needs no hand edit.

## 3. Non-Goals

1. **Scope Excluded**: session-depth changes (part A and its routing guidance), size-dependent review, removing a
   stage, gate or check, porting the adaptive kernel and shrinking guidance size.
2. **Scope Excluded**: the Planning-dropped items 5, 8, 12a, 12b and 12d (section 6); `RULE-task-coverage`,
   `RULE-spec-lifecycle` and `RULE-reconcile-contract` keep severity `error`.
3. **Scope Excluded**: a CLI change for commits; `devkit workflow envelope commit` and `ADR-explicit-envelope-commits`
   stay as they are.
4. **Scope Excluded**: items the user holds or that are separate bugfixes: a worker continuing on `sync --check`
   drift, narrowing `[planned]`-marker inspection, draft pickup relaxation, `sync --check` under
   `GIT_LITERAL_PATHSPECS` and the wave commit refused by the repository-wide gate ordering.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Records are committed per actor turn (B)
- **Given** `CAP-DLV-delivery-workflows`, the `sdd-spec-feature` and `sdd-spec-bugfix` workflows, the
  `development-worker` and `planning-worker` contracts and the `spec` skill's `references/worker-records.md` and
  `references/envelope.md`
- **When** `uv run devkit docs show 'CAP-DLV-delivery-workflows#record-commits-per-actor-turn'` runs and the guidance
  is read
- **Then** the rule exists with the `target-docs.md` draft text and no `[planned]` marker, the rule
  `#stage-commits-and-record-only-opt-in` no longer exists and no document, test or bundle asset cites it, no guidance
  tells an executor to commit at every stage boundary, every kept commit point (code before review, reproduction test
  before fix, `answer` before fold, `resolution` with fix, wave handoff with source, after each independent reviewer
  return, the combined commits) is stated, and `CAP-DLV-delivery-roles` and `UC-drive-development-to-integration`
  say "commits its records per actor turn"

### [AC-02] A later Planning run with no observation needs no feedback envelope (item 1)
- **Given** `CAP-DLV-delivery-workflows`, `CAP-DLV-project-policy`, the `spec-feedback` `references/sweep.md`, the
  `sdd-proposal` workflow and the `spec` skill's `references/planning.md`
- **When** they are read
- **Then** each states that a Planning run writes a `feedback` envelope on its first return and whenever the sweep
  records an observation or incomplete coverage, and that a later enabled sweep with no observation records
  `swept=PASS recorded=0` on its `worker` envelope; the stage-off, requested-only and FAIL sentences are unchanged

### [AC-03] A closing reconcile check repeats only findings still open or waived (item 2)
- **Given** `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` and the `spec` skill's
  `references/review-loop.md`, `references/envelope.md` and `references/completion.md`
- **When** they are read
- **Then** a closing `reconcile-check` repeats each earlier finding still open or waived (waived ones with a reason)
  and cites the earlier record for a resolved one; the effort floor and the reviewers per effort are unchanged

### [AC-04] Low-effort reconcile is recorded as a reconcile-check envelope (item 3)
- **Given** the `spec` skill's `references/effort.md`
- **When** its Unit-path `low` reconcile cell is read
- **Then** it reads "self-checked reconcile, recorded as a `reconcile-check` envelope"

### [AC-05] Intake asks for no size estimate and XL triggers no split screen (item 4)
- **Given** `CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning`, the `spec` skill and its
  `references/backlog.md` and the `spec-next` `references/next-work.md`
- **When** they are read
- **Then** intake asks for no `size` estimate (it keeps `planning_effort`), the split proposal is triggered by mixed
  task kinds or separable goals and never by an `XL` label, and `size` decides no split and no eligibility

### [AC-06] Moonshot runs by judgment and keeps no counter line (item 6)
- **Given** `CAP-DLV-proposal-planning`, the `spec` skill's `references/planning.md`, the `planning-worker` contract
  and the `spec-delegate` skill
- **When** `uv run devkit docs show 'CAP-DLV-proposal-planning#moonshot-by-judgment'` and
  `'CAP-DLV-proposal-planning#moonshot-material'` run and the guidance is read
- **Then** both rules exist with the drafted text, the rules `#moonshot-in-planning` and `#moonshot-record` no
  longer exist and no Living Spec document, test or bundle asset cites them, `moonshot` is spawned when the direction
  is open by judgment or on request, and no guidance asks for the `divergences <n>, raised <m>, adopted <k>` line

### [AC-07] The completion guide is read when approaching review or completion (item 7)
- **Given** the spec bundle's `AGENTS.md` guidance fragment and its projected constitution
- **When** "Classification and Authority" is read
- **Then** `devkit spec policy` stays before classification, gate and Git decisions, and `references/completion.md` is
  read when approaching review or completion

### [AC-08] A read-only playbook candidate does not hold intake (item 9)
- **Given** `CAP-HARN-agent-guidance` and the `spec` skill's intake steps
- **When** `uv run devkit docs show 'CAP-HARN-agent-guidance#playbooks-offered-at-intake-writing-ones-wait'` runs
  and the intake steps are read
- **Then** a candidate whose description states it is read-only is named with the classification statement and the
  task continues, every other candidate ends the reply with the offer and waits, and the replaced rule
  `#playbooks-offered-at-intake-run-on-confirmation` no longer exists or is cited

### [AC-09] Deferred work is cited with a resolved ID (item 10)
- **Given** the `spec` skill's `references/completion.md` "Deferred Work"
- **When** it is read
- **Then** the citing step names the destination by full ID confirmed with `devkit docs resolve <ID>` and no separate
  destination-check step remains

### [AC-10] Feedback questions are limited to deliverable-changing guesses (item 11)
- **Given** the `spec-feedback` skill and its `references/template.md`
- **When** they are read
- **Then** the `question` kind covers only a guess that changes a deliverable, the per-observation "Feedback recorded"
  echo line is gone and the pinned "Feedback exists" line stays

### [AC-11] `devkit rules fix` rewrites a non-canonical reconcile target path (item 12c)
- **Given** a Unit whose `reconcile.md` lists `targets[].file` as `./docs/a.md` (a safe but non-canonical path)
- **When** `devkit rules check` runs, then `devkit rules fix` and `devkit rules check` again
- **Then** the first check reports the `RULE-reconcile-contract` canonical-form error marked fixable, the fix rewrites
  the entry to `docs/a.md`, and the second check reports no `RULE-reconcile-contract` violation; when `docs/a.md` is
  already listed, the fix leaves the entry and the error stays; `CAP-GOV-spec-rules` section 3.10 states the fix

### [AC-12] Hard Invariants and kept severities hold
- **Given** the change applied
- **When** the Living Spec and the rule registry are compared with the base
- **Then** `ARCH-04-2-delivery-policy` sections 1.3 and 5 and `CAP-DLV-delivery-workflows` Rules 9 and 12 are
  unchanged in text, Rule 15 changes only by the AC-03 closure sentence, `RULE-task-coverage`,
  `RULE-spec-lifecycle` and `RULE-reconcile-contract` stay `error`, and `uv run devkit rules check` and
  `uv run devkit sync --check` exit 0

### [AC-13] The superseded ADRs point at their successors
- **Given** `ADR-delivery-classification`, `ADR-brief-only-moonshot-subagent`, `ADR-decision-ledger` and
  `ADR-explicit-envelope-commits`
- **When** they are read
- **Then** the first three carry a "Superseded in part by" pointer to `ADR-record-commits-per-actor-turn`,
  `ADR-moonshot-by-judgment` and `ADR-read-only-playbook-offer-non-blocking`, and `ADR-explicit-envelope-commits`
  keeps its decision with its Context no longer assuming a commit at every stage boundary

## 5. Assumptions

- The replaced rules take the new names `target-docs.md` drafts, so their IDs change and every citation is repaired
  in the same change; completed specs are history and keep their old citations.
- The open feedback `FB-padr-summary-placeholder-asks-y-statement` is not in the agreed scope and stays open.

## 6. Carried Proposal Notes

The Planning design and decisions the acceptance criteria above restate; `target-docs.md` holds the exact Living Spec
wording. They are not contracts beyond section 4.

### Proposed Design & Impact

#### Design

Rule drafts and edits are in `target-docs.md`; item numbers follow the Host's re-scope list.

- **B. Record commits per actor turn** (`ADR-record-commits-per-actor-turn`): records are committed no later than
  another actor reads them; kept commit points include a commit after each independent reviewer return (`q5`).
  No CLI change; `ADR-explicit-envelope-commits` stays.
- **1. Planning-return feedback envelope**: a Planning run's first return and every run with observations or
  incomplete coverage write the envelope; a later run whose enabled sweep completes with no observation records
  `swept=PASS recorded=0` on its `worker` envelope. Stage-off and requested-only stay as they are. The
  `collect-feedback` exit still needs one envelope, which the first return supplies (177 of 351 feedback envelopes
  record `recorded=0`).
- **2. Reconcile closure** (user, `q1` of `worker-02`): a closing `reconcile-check` repeats only earlier findings still open or
  waived and cites the earlier record for resolved ones. The latest check still decides, so no open finding drops.
- **3. Low-effort reconcile**: no contradiction holds. `effort.md` "self-checked reconcile" is the method and the
  record is still a `reconcile-check` envelope, which the `living-spec-draft` exit reads and `ARCH-04-2-delivery-policy`
  §1.3 protects; recording it only in the `worker` envelope would fail that exit. A clarifying phrase is added.
- **4. Size at intake**: `size` is already optional and gates nothing; the `spec` skill stops asking for an
  estimate at intake. The legacy-`XL` trigger of the split screen goes (no draft carries `XL`); the content-based
  split proposal `ADR-execution-size-screening` keeps stays.
- **6. Moonshot by judgment** (`ADR-moonshot-by-judgment`): spawned when the direction is open, by judgment or on
  request; the counter line goes (no consumer).
- **7. Just-in-time reads**: the `completion.md` read moves from "before classification" to approaching review or
  completion, as the `spec` skill already says. The policy read before classification
  (`CAP-HARN-agent-guidance` rule 4), the once-per-context constitution read (rule 1) and the git-policy read before
  the first edit (already just-in-time) stay.
- **9. Read-only playbook offers** (`ADR-read-only-playbook-offer-non-blocking`): a candidate whose description
  states it is read-only is named in the classification line without waiting; every other candidate still waits.
  No managed playbook says so today, so the effect is prospective.
- **10. Deferred-work destination check**: folded into the citing step as `devkit docs resolve <ID>`, not removed:
  no rule validates an ID cited in `reconcile.md` (probe: an unknown `FB-` and `PROP-` ID pass `devkit rules check`).
- **11. spec-feedback**: the `question` kind covers only a guess that changes a deliverable; the per-observation
  "Feedback recorded" echo line goes, the pinned "Feedback exists" line stays.
- **12c. `RULE-reconcile-contract` canonical path**: becomes autofixable with `normalize_relpath`; still an error
  until fixed. Needs a `targets[]` list-item frontmatter writer in the rule.

#### Planning decisions

- **Dropped 5 (`RULE-task-coverage` warning while draft or planned).** A spec stays `planned` from `specify` through
  `tasks`, so a warning would never block the `specify` exit or the commit gate, against
  `CAP-DLV-delivery-workflows` Rule 18's "after `RULE-task-coverage` passes"; severity is per rule, so it would need
  a second rule ID. The motivating feedback is resolved by guidance ("expected to fail until `spec-tasks`").
- **Dropped 8 (one owner for the pre-delegate orchestration read).** `CAP-HARN-agent-guidance` rule 14 requires the
  pointer in each of the four assets and `test_orchestration_base.py` pins it; subagent contracts are read without
  the skill, so each needs its own pointer.
- **Dropped 12a (stale-status finding to warning)** (user, `q2` of `worker-02`): the finding is autofixable and the
  `dev-integration` exit still enforces `completed`; a split rule would add a rule ID for no gate change.
- **Dropped 12b (`RULE-spec-progress`).** It is already a warning and the only planned-to-in-progress signal
  (`CAP-GOV-spec-rules` §3.9, `ADR-orchestration-workers`).
- **Dropped 12d (waiver rationale length to warning).** The rationale is the content of a reconcile waiver; demoting
  it weakens reconcile verification that `ARCH-04-2-delivery-policy` §1.3 and §5 keep.
- **Adjusted 7 and 10** as above; **3** becomes a clarification.
- **Re-scope recorded** in historical Git `f1ccad2e935cf0e18bfb82792f3a77cf93478a39:docs/proposals/PROP-lighter-spec-pipeline/envelopes/answer-02.yaml` (corrects `q1` of `answer-01.yaml`).
- **Session depth unchanged** (user): part A, its routing guidance and the questions it carried (`q2` to `q4` of
  `worker-01`) are deferred with no follow-up draft; the Doc-first lane stays.
- **No larger alternative and no follow-up draft** (`q7`); the plan/tasks merge is dropped (`q6`).
- **Outcome baseline** for B: the evidence material at `628ddad78`; the Host reruns `compact.py` after landing.

#### Invariants kept

- `ARCH-04-2-delivery-policy` §1.3 and §5; `CAP-DLV-delivery-workflows` Rules 9 and 12 unchanged in text; Rule 15
  unchanged except the closure sentence of item 2 (user, `q1` of `worker-02`).
- `RULE-task-coverage`, `RULE-spec-lifecycle` and `RULE-reconcile-contract` stay errors.

#### Alternatives compared

| Option | Change | Cost | Direction axes |
| --- | --- | --- | --- |
| Smaller: guidance-only items (1, 3, 4, 7, 10, 11, B guidance) | No PADR, no code | Low | No axis at stake |
| Recommended: all kept items | Adds three PADRs, four capability edits, one rule fix | Medium | No axis at stake |
| Larger: also 5, 8, 12b, 12d as asked | Contradicts Rule 18, CAP-HARN rule 14, CAP-GOV §3.9 and §1.3/§5 | High | Breaks kept invariants |

#### Expected impact

Living Spec: the four capability documents in `target-docs.md`, three PADRs. Bundle guidance and tests in
`packages/devkit-spec/`; code: the `RULE-reconcile-contract` fix (12c).

#### Non-goals

- Session-depth changes (part A), size-dependent review, removing stages, porting the adaptive kernel, guidance size.
- Held by the user: a worker continuing on `sync --check` drift; narrowing `[planned]`-marker inspection; draft
  pickup relaxation. Separate bugfixes: `sync --check` under `GIT_LITERAL_PATHSPECS`; wave commit refused by the
  repository-wide gate ordering.

#### Size

`L`: wave 1 writes the PADRs and capability edits; wave 2 the bundle guidance, the rule fix and their tests as
parallel leaves by file.
