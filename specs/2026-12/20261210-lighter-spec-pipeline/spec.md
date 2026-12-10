---
id: SPEC-lighter-spec-pipeline
title: Relax spec pipeline constraints
summary: Relax spec-pipeline guidance and checks that constrain work without protecting an invariant, and commit workflow records once per actor turn, keeping every stage, gate and Hard Invariant.
status: planned
created: 2026-12-10
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-lighter-spec-pipeline] Relax spec pipeline constraints

## 1. Problem Statement & Motivation

Handed off from proposal PROP-lighter-spec-pipeline on 2026-12-10.
- **Preserved Materials**: `docs/materials/2026-12/20261210-lighter-spec-pipeline`
- Target Docs Blueprint: `PROP-lighter-spec-pipeline-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

The user's interest is the guidance and checks that constrain work without protecting an invariant: reads, waits,
records and severities that cost every run. Planning verified each candidate against the repository
(historical Git `f1ccad2e935cf0e18bfb82792f3a77cf93478a39:docs/proposals/PROP-lighter-spec-pipeline/envelopes/scout-04.yaml` to `scout-06.yaml`) and kept those whose relaxation leaves every stage, gate and Hard
Invariant in place. The commit cadence (B) stays as one item; its evidence (`docs/materials/2026-12/20261210-lighter-spec-pipeline/20261210-lighter-spec-pipeline-evidence.md`):
over 286 Units the median is 7 record-only commits against 2 code commits, and 4,117 of 5,843 non-merge commits
(70.5%) touch only records, mostly manual commits at each stage boundary.

Hypothesis: removing these constraints shortens Planning and Development runs and their record churn without
weakening `ARCH-04-2-delivery-policy` §1.3 and §5 or `CAP-DLV-delivery-workflows` Rules 9, 12 and 15.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Relax spec pipeline constraints so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

All answered by Planning and the user (`answer-01` to `answer-03`); see the items in section 3 and the scout envelopes.

### 3. Proposed Design & Impact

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

### 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept-plan` after Planning; handed off to a spec bundle on
  `dev-lighter-spec-pipeline`; the proposal is deleted there and its decisions become ADRs.
- On Rejection: one base commit deletes the proposal with the user's decision and reason, keeping any research; then
  `devkit worktree finish plan-lighter-spec-pipeline --discard` deletes the Planning branch unmerged.

