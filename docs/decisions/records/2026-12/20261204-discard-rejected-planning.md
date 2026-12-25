---
id: ADR-discard-rejected-planning
title: Reject on the base and discard the Planning branch
summary: 'For a rejected proposal, we commit the rejection to the base and discard plan-<slug> unmerged, keeping status: rejected only as a legacy value, to keep rejected direction off the base, accepting that branch-only records survive only through that commit.'
proposal: SPEC-unmerged-proposal-rejection
status: accepted
created_at: 2026-12-03
---

# [ADR-discard-rejected-planning] Reject on the base and discard the Planning branch

Superseded in part by `ADR-purpose-grouped-docs`: the independent materials destination for retained research.

Superseded in part by `ADR-blueprint-held-direction`: clause 6, the planned rules of a rejected proposal.

## 1. Context & Problem Statement

A proposal is rejected today by setting `status: rejected` on its `plan-<slug>` branch and merging that branch (the
former rejection rule of `CAP-DLV-proposal-planning`). A later hygiene pass, prompted by
`SPEC_PROPOSAL_REJECTED_PENDING`, writes the rejection ADR, preserves open feedback and deletes the proposal. When
Planning writes planned rules into capability documents (PROP-planned-rule-markers), that merge would land rejected
direction in the Living Spec until the cleanup runs. The user decided that a rejected Planning branch is never merged,
that the rejection is recorded as an ADR and that the branch is deleted; the Host refinements that the user accepted
limit the ADR to lasting rejections, carry useful research out first, route incoming edges through the existing
prerequisite disposition and feedback retirement, and keep the plain deletion path for a draft without a Planning
branch.

This decision settles how branch-only content reaches the base, what happens to the `rejected` status and the tools
that read it, where the rejection reason lives, whether a command is needed, and which event ends a planned rule of
a rejected proposal.

## 2. Decision Drivers

- No rejected direction and no pending-cleanup state on the base, for every proposal.
- Nothing still useful is lost with the branch: open feedback, research worth keeping, the reason.
- Minimal code: reuse `devkit worktree finish --discard`, feedback retirement and the prerequisite disposition.
- Repositories that already hold a merged `status: rejected` proposal stay readable and get the same cleanup.
- Light, trust-based checks: add a tool only where it prevents a concrete mistake.

## 3. Considered Options

- **A. Base commit, then discard (chosen)**: the Host writes one Backlog commit on the base that carries everything
  kept and deletes the draft, then discards `plan-<slug>` unmerged. Written procedure; `rejected` stays a readable
  legacy status and the existing tools keep reading it.
- **B. Option A behind a `devkit spec proposal reject` command** that writes the base commit and runs the discard.
  Deterministic, but the judgment steps (whether the rejection is lasting, which research to keep, how the user
  disposes each incoming edge) cannot be mechanized, so the command would only wrap a deletion and an existing
  discard.
- **C. Retire `rejected` everywhere**: drop the status value, `SPEC_PROPOSAL_REJECTED_PENDING`, the accept and attach
  refusals and the devkit-docs terminal status. Less code, but a `rejected` proposal already merged in another
  repository would become a live document again: listed by default, acceptable and attachable, with nothing
  pointing to its cleanup.
- **D. Keep merging and restore the capability edits in the rejection commit** (declined by the user in
  PROP-planned-rule-markers' Planning): keeps the pending-cleanup state and adds a manual restore step to every
  rejection.

## 4. Decision Outcome

Chosen option: **A**.

1. **Procedure**: the party that received the user's rejection ends Planning without a worker. From the base checkout,
   while `plan-<slug>` still exists, it writes one Backlog commit on the base that:
   - writes the rejection ADR when the rejection is a lasting decision likely to come up again (a direction
     deliberately not taken); the Host judges and names its judgment in the rejection report, and the user may ask
     for or against an ADR. The ADR restates the user's decision and reason as a decision sentence and references the
     proposal as a deleted document (`~~PROP-<slug>~~`), never a branch commit;
   - copies research still useful into that ADR's evidence or a `docs/materials/` document, reading it from the
     branch (`git show <ref>:<path>`, `<ref>` being `plan-<slug>`, or `origin/plan-<slug>` when only the fetched
     remote branch exists);
   - moves the open proposal feedback per the feedback retirement procedure, reading branch files the same way; where
     a feedback file exists on both, the branch copy is authoritative;
   - applies the prerequisite disposition to every incoming `depends_on` edge and turns historical mentions into
     struck-through references; a mention of a branch-only document cites the rejection commit, never a branch
     revision;
   - deletes the base's draft of the proposal directory;
   - carries the user's decision and reason in its message as one decision sentence naming `user`.
   It then closes a Planning pull request, deletes a pushed remote branch within existing network authorization (or
   reports it left), and runs `devkit worktree finish plan-<slug> --discard` from the base checkout when a local
   branch or worktree exists (a dirty Planning worktree is refused, never forced). The rejection report names the
   discarded branch tip as a recovery point until Git collects it. The rejection is the one draft deletion that
   proceeds while `SPEC_PROPOSAL_IN_PLANNING` holds, because it discards that branch;
   `CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning` states that exception. A draft rejected
   before any Planning branch exists takes the same base commit without the branch steps.
   - **Blocked rejection**: when a step cannot complete (a feedback collision, an unresolved live dependency, an edge
     the user has not disposed of), the base commit is not written. The executor commits `status: rejected` with the
     decision sentence on the unmerged `plan-<slug>` only, so the accept and attach refusals hold the proposal,
     reports the blocker, and finishes the procedure once it is cleared. That branch is still never merged.
2. **No status write**: the procedure never writes `status: rejected`; the base sees the proposal go from `draft` to
   deleted in one commit, so nothing waits for cleanup.
3. **Legacy status kept readable**: `rejected` stays a valid, terminal proposal status for documents that already
   carry it or reach a base by a mistaken merge. devkit-docs is unchanged (`terminal_statuses`, the `--status` and
   `--history` help), and so are the scope registry's terminal statuses. `devkit spec proposal accept` and the
   `plan-`/`dev-` attach check keep refusing such a proposal, and `SPEC_PROPOSAL_REJECTED_PENDING` keeps reporting
   it; their messages and `[FIX]` name the rejection procedure (ADR when lasting, feedback retirement, prerequisite
   disposition, deletion in one base commit) instead of a cleanup the rejection deferred; for a proposal merged as
   rejected, that commit also reverts what the merged Planning branch changed outside the proposal directory,
   planned rules included. The proposal scaffold and
   template stop listing `rejected` as a value to write (`draft | reviewing | accepted`), and the scaffolded
   lifecycle line names the procedure.
4. **Reason record**: open questions of the last Planning run are not closed with `answer` envelopes; their records
   are discarded with the branch. The rejection commit message always carries the reason, the ADR repeats it when one
   is written, and the rejection report names the commit, the ADR or why none was written, and the preservation
   paths. `worker-records` §2 keeps the `choice: null` closing only for a return to Backlog for decomposition, which
   is still merged.
5. **No command**: the procedure is written in the `sdd-proposal` workflow's Gate rules and
   `CAP-DLV-proposal-planning#rejection-discards-the-planning-branch`; the existing discard and hygiene warning are
   the only tools. A mistaken merge of a rejected branch (including a blocked rejection that committed the status on its
   branch) is caught by `SPEC_PROPOSAL_REJECTED_PENDING` on the status.
6. **Planned rules of a rejected proposal**: they never reach the base. A dropped proposal's planned rules end with
   the proposal's deletion, after which its marker ID resolves to nothing, which PROP-planned-rule-markers'
   `SPEC_PLANNED_WORK_ENDED` already reports. Its `status: rejected` clause stays valid for the legacy and
   mistaken-merge case of point 3; that trigger needs no change.
7. **Other ends without delivery are unchanged**: a return for decomposition still merges; supersede and abandon of
   an accepted proposal keep their always-ADR closes, because they reverse a direction the base already holds.

## 5. Consequences

- Good: the base never holds rejected direction or a rejected proposal waiting for cleanup; the rejection is one
  reviewable commit.
- Good: no new code path; repositories with merged rejected proposals stay readable and are cleaned up with the same
  procedure.
- Bad: Planning records (envelopes, PADRs, review findings) that the Host does not copy out exist only in the
  discarded branch.
- Bad: after a non-lasting rejection only the commit message and the report remain; a later reader finds the reason
  with `git log` on the deleted proposal path.
- Neutral: `rejected` remains in code and the document model as a legacy value that the procedure never writes.

## 6. Confirmation

Review of the changed guidance against points 1-7; unit tests for the changed `SPEC_PROPOSAL_REJECTED_PENDING`,
accept and attach messages and the scaffolded proposal text; `just test-affected` for devkit-spec.
