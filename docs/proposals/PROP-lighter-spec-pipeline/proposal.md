---
id: PROP-lighter-spec-pipeline
title: Lighter spec pipeline without fewer stages
summary: "Let a session carry one Living Spec contract delta confirmed by its review, and commit workflow records once per actor turn instead of at every stage boundary, so small work produces fewer records and record-only commits without removing stages or weakening invariants."
status: reviewing                       # draft | reviewing | accepted
created_at: 2026-12-10
target_area: delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - delivery/
    - docs/architecture/
    - docs/decisions/
    - docs/development/reference/
    - docs/capabilities/harness/CAP-HARN-agent-guidance.md
    - packages/devkit-spec/
  excludes:
    - packages/devkit-adaptive/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-lighter-spec-pipeline] Lighter spec pipeline without fewer stages

## 1. Background & Hypothesis

The spec pipeline produces about as many process-record lines as source and test lines, and most commits touch only
records. Planning rechecked every number with the method and scripts in
`materials/20261210-lighter-spec-pipeline-evidence.md` (full history, 6,610 commits, 5,843 non-merge):

- Process-record lines (`specs/**`, `docs/proposals/**`, roadmap records) in the current tree: 166k against 82k
  Python source and 104k test lines (0.89:1); lines added over history: 363k against 215k and 227k (0.82:1).
- 4,117 of 5,843 non-merge commits (70.5%) touch only records; 15% touch source or tests.
- 70 of 286 spec merges changed fewer than 30 source and bundle lines yet added 27.7k record lines (42.5x their
  source and bundle lines; 3.0x source plus tests). `handoff-skips-remark-files` changed 10 source lines with 287
  record lines and 11 record-only commits; `merge-not-ff-auto` changed 5 with 202.
- Per Unit, record-only commits have a median of 7 (IQR 6-9) against a median of 2 code commits (IQR 1-3).
- Of 335 specs, 301 used `sdd-spec-feature`, 21 `sdd-spec-bugfix` and 13 direct delivery. Session use leaves no
  record and is not measurable here.
- Only 784 record-only commits (13% of non-merge commits) come from `devkit workflow envelope commit`; 408 are the
  combined spec/plan/tasks commit. Most record-only commits are manual commits at each stage boundary.

Two current rules drive this:

1. **Any Living Spec contract change forces `spec` depth.** `ARCH-04-2-delivery-policy` §1.4,
   `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts` (Rule 13), the constitution's Verification and Completion
   section and `ADR-delivery-classification` raise a session to `spec` for any Living Spec change outside the
   Doc-first lane (`ADR-blueprint-held-direction`). The retro proxy in the evidence material shows how many Units
   this concerns: of 286 Units, 45 touched exactly one capability rule and 5 of them nothing else in the Living Spec.
2. **A commit at every stage boundary.** `CAP-DLV-delivery-workflows` Rule 18 (**Stage commits and record-only
   opt-in**) and the `sdd-spec-feature` "Commits" paragraph make the executor commit at each stage boundary; the
   development and planning workers inherit this from `ADR-delivery-classification`. Every Unit pays this.

Motivating feedback (all closed; cited for evidence, not received):
`specs/2026-11/feedback/20261113-envelope-commit-companion-files.md`,
`specs/2026-12/20261207-opt-in-contract-evidence/feedback/envelope-commit-literal-pathspecs-break-sync-check.md`,
`specs/2026-12/20261210-remark-link-autofix-boundary/feedback/partial-marker-removal-draft-form.md` and
`specs/2026-11/feedback/20261113-integration-prune-without-proposal.md`.

Hypothesis: committing records once per actor turn cuts the record-only commits of every Unit, and allowing a
session to carry one qualitatively small Living Spec contract delta removes the whole Unit for the few changes that
need nothing else, while every stage, gate and Hard Invariant stays.

## 2. Technical Spike Questions

- **Q1** (answered by Planning): `devkit workflow next` reads envelope files from disk
  (`packages/devkit/src/devkit_agt/features/workflow/usecases/evaluate.py`), not commits, so batching record commits
  changes no resume point inside a worktree. What a coarser cadence loses is durability of uncommitted records if a
  turn dies, and the next worker's view, which reads only committed records. The batching unit that keeps both is
  the actor turn: commit before any other actor reads the records (worker return, gate request, review dispatch,
  integration).
- **Q2** (open, question q2): who judges A's criterion and where the judgment shows.
- Reach of A, intersected (evidence material): of the 70 small spec merges, 13 changed no Living Spec and were
  already session-eligible; 9 touched exactly one capability rule and 2 of them nothing else.
- **Q3** (answered by Planning): merging `plan.md` and `tasks.md` would change the `sdd-spec-feature` `specify` exit
  checks (`file-exists(plan.md)`, `tasks-exists`, `not-skeleton`), `RULE-task-coverage` (which reads only
  `tasks.md`), `spec_lifecycle` progress, the proposal handoff skeletons and the constitution's three-file sentence.
  Rule 18 already makes spec, plan and tasks one commit, so a merge saves one file and no commit.
- **Q4** (open, question q3): how review confirms the Living Spec edit inside a session.

## 3. Proposed Design & Impact

### Design

**A. One Living Spec contract delta in a session** (scope pending q1; judgment pending q2; review pending q3;
`[planned]` markers pending q4). An `sdd-session-feature` task MAY change exactly one Living Spec contract (one
capability rule, added, changed or removed, with the entrypoint and link edits that rule needs) when the change adds
no acceptance criterion beyond that rule. No size or line threshold applies (`ADR-execution-size-screening`). A
finding that the diff exceeds the criterion raises the task to `spec` through the existing depth escalation policy
(`depth_escalation`), upward only. The session's review covers the reconcile-reviewer items scoped to that rule
(agreement with the code, restatements in architecture, designs, operations, glossary and guides, `[planned]`
markers, entrypoints) and the session report gives a reason for each item it finds unaffected. "No durable
artifacts" in `ARCH-04-2-delivery-policy` §1.4 and Rule 13 keeps its meaning for process records (Unit, envelopes,
reconcile, gate records); the one rule edit is product documentation. The Doc-first lane stays as it is.

**B. Record commits per actor turn** (durability pending q5). Replace "commit at every stage boundary" with: an
executor commits its code before review reads it (unchanged) and commits its records no later than the point where
another actor reads them (worker return, gate request, review dispatch, integration preparation); consecutive stage
records of one actor turn MAY share one ordinary commit. In addition to the combined commits Rule 18 and section 5 of the `spec` skill's `references/envelope.md` already keep
(including acceptance and decision transactions, Planning returns and the Living Spec reflection with its reconcile
resolution), these commit points stay as they are: the reproduction test committed
before the fix (the `red` head), an `answer` record in a commit of its own before the fold, a `resolution` with its fix, a wave handoff with its source before dependents
are released, the combined spec/plan/tasks commit after `RULE-task-coverage`, and the emergency commit.
`devkit workflow envelope commit` stays available, but the `sdd-spec-feature`/`sdd-spec-bugfix` guidance no longer
directs its use at every eligible site; `ADR-explicit-envelope-commits` stays valid, and its Context wording that
assumes stage-boundary commits gets a wording repair, not a new decision. B needs no CLI change.

### Planning decisions

- **B narrowed to commit cadence.** The draft's "replace one commit per envelope" premise does not hold: the
  single-envelope command is opt-in and explains 13% of commits, and combined manual commits are already the
  default for several records. The commit count comes from the stage-boundary cadence. B therefore changes Rule 18's
  cadence sentence, the `sdd-spec-feature`/`sdd-spec-bugfix` "Commits" guidance and the workers' stage-boundary
  commit wording; no superseding ADR of `ADR-explicit-envelope-commits`. Because the cadence is a lasting policy
  established with `ADR-delivery-classification`, B records one new ADR (PADR) for it.
- **Plan/tasks merge dropped** from this proposal (Q3): no commit saved, five contracts touched (pending q6).
- **A needs a superseding ADR.** A contradicts `ADR-delivery-classification` ("`session` cannot change the Living
  Spec") and the raise clause of `ADR-blueprint-held-direction`; one PADR supersedes those clauses. Wording only would
  leave two accepted decisions contradicted.
- **`ARCH-04-2-delivery-policy` §1.3 untouched.** It concerns modes and effort; A changes depth, so no reading of §1.3 is needed.
- **No A lane for session bugfix.** `sdd-session-bugfix` fixes a defect against an agreed contract; letting it edit
  that contract would let review endorse the defect. A defect whose fix needs a rule edit runs `sdd-spec-bugfix`
  and is never reclassified as a session feature.
- **`CAP-DLV-delivery-workflows` Rule 15 unchanged, conditional on q3.** The session's Living Spec review
  requirement goes into the Rule 13 draft, which names the role that checks the rule at each effort and how that
  reads against Rule 15's separate `reconcile-reviewer` check.
- **Session report line (moonshot B9).** A session that uses A names the changed rule ID, why it stayed a session,
  and the review's confirmation in its final response or PR body.
- **No diff classifier.** Depth is chosen at intake, before a diff exists, and a session leaves no marker a check
  could key on; the retro proxy shows the criterion needs a judgment about acceptance criteria no diff shows.
- **Expected yield of B.** In the `handoff-skips-remark-files` sample, the round-1 challenger estimated that about 5 of
  11 record-only commits fall on a kept commit point (one Unit, above the IQR; commit-by-commit classification not
  recorded). The expected per-Unit median falls from 7 to a range of 4 to 6; an estimate that gates nothing.
- **Outcome baseline.** The evidence material is the baseline: per-Unit record-only commits median 7 (IQR 6-9) at
  `628ddad78`. After landing, the Host reruns `compact.py` over Units merged after the change; Development does not
  measure.

### Alternatives compared

| Option | Change | Reach (evidence) | Cost | Direction axes |
| --- | --- | --- | --- | --- |
| Smaller: B cadence only | Rule 18 sentence, workflow and worker guidance, one PADR | Every Unit (median 7 record-only commits) | Low: guidance and rule text, guidance tests | No axis at stake |
| Smaller: B + routing guidance | B, plus classification guidance stating that a change with no Living Spec delta and no open choice is a session | Every Unit; 13 of 70 small merges were already session-eligible | Low | No axis at stake |
| Smaller: A only | Session lane, superseding PADR, about ten restatements | 5-45 of 286 Units; 2-9 of the 70 small merges | Medium: many restatements of one rule | No axis at stake |
| Recommended: A + B cadence | Both above | Every Unit plus the A lane | Medium | No axis at stake |
| Larger: add plan/tasks merge and off-`main` records (moonshot M1, B1-B4; Host's C and ephemeral records) | New record storage model | Every Unit, more | High: workflow exit checks, rules, constitution, history model | Blocked by the constitution's history rule; question q7 |

### Invariants kept

- `ARCH-04-2-delivery-policy` §1.3: effort never lowers policy.
- `ARCH-04-2-delivery-policy` §5 Hard Invariants: review, verification and reconcile pass before `dev-integration`;
  the `exception` stage is never delegated. A session does not reach `dev-integration`; its review still runs.
- `CAP-DLV-delivery-workflows` Rules 9, 12 and 15, unchanged in text; the session's Living Spec review goes into the
  Rule 13 draft.
- `RULE-task-coverage`, `RULE-spec-lifecycle` and `RULE-reconcile-contract` stay satisfiable for every Unit.

### Expected impact

Living Spec: `ARCH-04-2-delivery-policy` §1.4, `ARCH-04-delivery-strategy` (session row),
`CAP-DLV-delivery-workflows` Rules 13 and 18, `CAP-HARN-agent-guidance` (rendered constitution), two PADRs.
Bundle guidance in `packages/devkit-spec/`: the constitution template, `sdd-session-feature`, `sdd-session-bugfix`,
`sdd-spec-feature`, `sdd-spec-bugfix`, `effort.md`, the `spec` skill, `planning-worker` and `development-worker`
contracts, and their guidance tests. No CLI or rule code changes.

### Non-goals

- C: making the medium-effort `code-reviewer` subagent depend on size (conflicts with `ADR-review-loop`).
- D: removing stages or porting the adaptive orchestration kernel to SDD (`PROP-adaptive-orchestration-kernel`
  excludes `packages/devkit-spec/`).
- Reducing guidance size (`specs/2026-12/20261210-bundle-guidance-dedup`, `MS-catalog-and-context-scaling`).
- Merging `plan.md` and `tasks.md` (pending q6) and moving records off `main` (pending q7).

### Size

`M`, pending q1: one wave writes the PADRs and Living Spec, a second the bundle guidance and its tests; A and B are
disjoint and may run as parallel leaves.

## 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept-plan` after Planning; handed off to a spec bundle on
  `dev-lighter-spec-pipeline`; the proposal is deleted there and its decisions become ADRs.
- On Rejection: one base commit deletes the proposal with the user's decision and reason, keeping any research; then
  `devkit worktree finish plan-lighter-spec-pipeline --discard` deletes the Planning branch unmerged.
