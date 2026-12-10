---
id: PROP-lighter-spec-pipeline
title: Lighter spec pipeline without fewer stages
summary: "Route a small Living Spec change to session depth with review confirming the doc edit, and batch workflow record commits per stage group, so the spec pipeline produces far fewer record files and commits without removing stages or weakening its invariants."
status: reviewing                       # draft | reviewing | accepted
created_at: 2026-12-10
target_area: delivery/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - delivery/
    - docs/architecture/
    - docs/decisions/
    - docs/development/reference/
    - packages/devkit-spec/
  excludes:
    - packages/devkit-adaptive/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-lighter-spec-pipeline] Lighter spec pipeline without fewer stages

## 1. Background & Hypothesis

The spec pipeline produces more process records than product code, and almost all work takes the full Unit path.
Measured over the full Git history since 2026-10-11 (6,608 commits; measured by the Host; the count method and record-path
classification are unverified in this draft, and Planning rechecks them):

- Process-record lines total about 444k against 172k Python source and 158k test lines, about 1.35:1.
- Of 5,836 non-merge commits, 4,223 (72%) touch only records; 15% touch source or tests.
- 71 of 285 spec merges changed fewer than 30 source and bundle lines yet produced 25.7k record lines (about 39x
  source, 3.6x source plus tests; some docs-only specs inflate the ratio). A typical tiny change writes 9 to 12 record
  files, 250 to 350 record lines and 8 to 11 extra commits: `handoff-skips-remark-files` changed 10 source lines with
  287 record lines and 11 record commits; `merge-not-ff-auto` changed 5 with 202.
- 301 of 335 specs used `sdd-spec-feature` and 13 used direct delivery; the `session` path is rarely used.
- Per spec Unit, 7 to 15 record-only commits accompany 1 to 5 code commits.

Two current rules drive most of this:

1. **Any `docs/` contract change forces `spec` depth.** `ARCH-04-2-delivery-policy` §1.4 and
   `CAP-DLV-delivery-workflows` Rule 13 say a `session` creates no durable artifacts, and the spec constitution §4
   raises a `session` to `spec` for any Living Spec change outside the Doc-first lane. In this repository nearly every
   behavior change touches a capability rule, so nearly every change runs the full Unit.
2. **One commit per envelope.** `ADR-explicit-envelope-commits` commits each record-only envelope separately
   (`CAP-DLV-delivery-workflows` Rule 18), which yields most of the record-only commits.

Motivating feedback (all closed; cited for evidence, not received):
`specs/2026-11/feedback/20261113-envelope-commit-companion-files.md`,
`specs/2026-12/20261207-opt-in-contract-evidence/feedback/envelope-commit-literal-pathspecs-break-sync-check.md`,
`specs/2026-12/20261210-remark-link-autofix-boundary/feedback/partial-marker-removal-draft-form.md` and
`specs/2026-11/feedback/20261113-integration-prune-without-proposal.md`.

Hypothesis: allowing `session` depth for a qualitatively small Living Spec change and batching record commits cuts
record volume and commit count for small work substantially, while every stage, gate and Hard Invariant stays.
`ADR-bidirectional-planning-criticism` supports preferring the smaller option on equal evidence.

## 2. Technical Spike Questions

- **Q1**: For B, what is the batching unit: one commit per stage group (Planning records, review loop, completion
  records), per activity, or another grouping? What resume granularity does each lose, and how does
  `devkit workflow next` find the resume point from a batched commit?
- **Q2**: For A, who judges the qualitative criterion (exactly one contract delta, no new acceptance criterion) and
  where is the judgment recorded? A session writes no records; if it is recorded nowhere, how does the review result
  in the final report or PR body show it?
- **Q3**: Does merging `plan.md` and `tasks.md` for a small Unit need changes to `RULE-task-coverage` (the
  `task_coverage` rule) or `spec_format`, and what marks a Unit as small enough to merge them?
- **Q4**: How does review confirm, inside a `session`, that the Living Spec edit matches the code, without creating a
  reconcile record that §1.4 forbids? Which existing review output carries it?

## 3. Proposed Design & Impact

**A. Routing calibration.** Allow `session` depth for a small Living Spec change, judged qualitatively: exactly one
contract delta and no new acceptance criterion. No line-count or size threshold applies;
`ADR-execution-size-screening` removed size gates and this proposal adds none. The review stage confirms that the
Living Spec edit matches the code, which places the reconcile confirmation inside review for this case. Clarify that
the "no durable artifacts" clause of `ARCH-04-2-delivery-policy` §1.4 and `CAP-DLV-delivery-workflows` Rule 13
concerns process records; Living Spec edits are product documents and may land in a session. The Doc-first lane stays
as it is.

**B. Record-commit batching.** Replace one commit per envelope with commits per stage group, or another batching that
Planning chooses, and allow a small Unit to merge `plan.md` and `tasks.md`. Tradeoff: coarser resume granularity after
an interruption. A new ADR superseding `ADR-explicit-envelope-commits` is required.

**Invariants kept.**

- `ARCH-04-2-delivery-policy` §1.3: effort never lowers policy.
- `ARCH-04-2-delivery-policy` §5 Hard Invariants: review, verification and reconcile pass before `dev-integration`;
  the `exception` stage is never delegated.
- `CAP-DLV-delivery-workflows` Rules 9, 12 and 15.
- The `task_coverage`, `spec_lifecycle` and `reconcile_contract` rules (`RULE-task-coverage`,
  `RULE-spec-lifecycle`, `RULE-reconcile-contract`) remain satisfiable for every Unit.

**Expected impact.** Living Spec: `ARCH-04-2-delivery-policy`, `CAP-DLV-delivery-workflows`,
`CAP-DLV-workflow-envelopes` and a superseding ADR. Code and guidance in `packages/devkit-spec/`: the classification
reference, session workflows, envelope commit command, the affected rules and their tests.

**Non-goals.**

- C: making the medium-effort `code-reviewer` subagent depend on size. Deferred until A yields data; it conflicts
  with `ADR-review-loop`.
- D: removing stages or porting the adaptive orchestration kernel to SDD. `PROP-adaptive-orchestration-kernel`
  excludes `packages/devkit-spec/` and its Q1(d) deferred this.
- Reducing guidance size, covered by `specs/2026-12/20261210-bundle-guidance-dedup` and
  `MS-catalog-and-context-scaling`.

**Size.** `L`, unverified: about three dependent waves (Living Spec and superseding ADR; routing, envelope and rule
code; bundle guidance and tests). A and B are separable and may run as parallel leaves inside the waves.

## 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept-plan` after Planning; handed off to a spec bundle on
  `dev-lighter-spec-pipeline`; the proposal is deleted there and its decisions become ADRs, including the ADR that
  supersedes `ADR-explicit-envelope-commits`.
- On Rejection: one base commit deletes the proposal with the user's decision and reason, keeping any research; then
  `devkit worktree finish plan-lighter-spec-pipeline --discard` deletes the Planning branch unmerged.
