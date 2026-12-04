---
id: SPEC-unmerged-proposal-rejection
title: Reject a proposal without merging its Planning branch
summary: 'Rejects a proposal by deleting its unmerged Planning branch, recording a lasting rejection as an ADR, instead of merging status: rejected into the base.'
status: in-progress
created: 2026-12-04
related_capabilities:
  - CAP-DLV-proposal-planning
  - CAP-DLV-proposal-authoring
  - CAP-DLV-proposal-acceptance
  - CAP-DLV-delivery-workflows
  - CAP-DLV-workflow-envelopes
  - CAP-DOCS-document-model
  - CAP-HARN-agent-guidance
related_usecases:
  - UC-plan-and-hand-off-a-proposal
workflow: sdd-spec-feature
---

# [SPEC-unmerged-proposal-rejection] Reject a proposal without merging its Planning branch

## 1. Problem Statement & Motivation

Handed off from proposal PROP-unmerged-proposal-rejection on 2026-12-04.
- Target Docs Blueprint: `PROP-unmerged-proposal-rejection-target` (Living Spec targets for this plan and reconcile.md)
- Decision: `ADR-discard-rejected-planning` (points 1-7 are cited below as "P<n>").

Today a proposal is rejected by merging its Planning branch: `CAP-DLV-proposal-planning` rule 9 sets
`status: rejected` with the reason in the commit message, closes open questions with `choice: null` answers and merges
`plan-<slug>`; a later hygiene pass writes the rejection ADR, preserves feedback and deletes the proposal, and
`devkit rules check -p hygiene` warns with `SPEC_PROPOSAL_REJECTED_PENDING` until it does. Once Planning writes planned
rules into capability documents on `plan-<slug>` (PROP-planned-rule-markers), that merge would land rejected
direction in the Living Spec.

The user decided that a rejected proposal's `plan-<slug>` branch is never merged into the base; the rejection is
recorded as an ADR when it is lasting and the branch is deleted. This spec delivers that decision as a written
procedure (P5: no new command): one Backlog commit on the base carries what is kept and deletes the draft, then
`devkit worktree finish plan-<slug> --discard` removes the branch. `rejected` stays a readable legacy status (P3);
the tools that read it keep their codes and behavior and change only their message text.

## 2. User Stories

- **US-1**: As the Host receiving a user's rejection, I want one documented procedure that commits what is kept to
  the base and discards the Planning branch unmerged, so that rejected direction never reaches the Living Spec and no
  rejected proposal waits for cleanup.
- **US-2**: As an agent meeting a legacy `rejected` proposal (merged before this change or by mistake), I want the
  refusals and the hygiene warning to name that same procedure, so that I clean it up without a second, older path.
- **US-3**: As a proposal author, I want a scaffolded proposal to state the current rejection path and never offer
  `rejected` as a status to write.

## 3. Non-Goals

1. **Scope Excluded**: a `devkit spec proposal reject` command or any new code path (P5); the existing discard and
   hygiene warning stay the only tools.
2. **Scope Excluded**: retiring the `rejected` status value, `SPEC_PROPOSAL_REJECTED_PENDING`, the accept or attach
   refusals, the scope registry's terminal statuses or any devkit-docs code or help text (P3).
3. **Scope Excluded**: the planned-rule marker syntax and its notices (PROP-planned-rule-markers), and any change to
   acceptance, handoff, decomposition return, supersede or abandon (P7).
4. **Scope Excluded**: editing anything in an open proposal other than its Lifecycle "On rejection" line.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The rejection procedure is the Living Spec contract

- **Given** `CAP-DLV-proposal-planning`, `UC-plan-and-hand-off-a-proposal` and `docs/proposals/README.md` at the head
- **When** `uv run devkit rules check --ci --base <handoff commit>` runs and the documents are read
- **Then** it exits `0`; rule 9 is titled **Rejection discards the Planning branch** and states P1, P2 and P4 (one
  base commit from the base checkout with the ADR when lasting, kept research, open feedback, prerequisite
  disposition, the draft's deletion and the decision sentence, then the pull request, remote branch and
  `devkit worktree finish plan-<slug> --discard`; the remote-only branch, the blocked rejection and the branch-tip
  recovery point); rule 13 names the rejection as the one deletion allowed while `plan-<slug>` exists; the status
  row calls `rejected` a legacy value never written; extension 5a and Scenario 9 of the use case describe the
  discard; and no sentence of these documents says a rejection merges the Planning branch or sets
  `status: rejected`.

### [AC-02] Neighbouring contracts follow the procedure

- **Given** `CAP-DLV-proposal-authoring`, `CAP-DLV-proposal-acceptance`, `CAP-DLV-delivery-workflows`,
  `CAP-DLV-workflow-envelopes`, `CAP-DOCS-document-model` and `CAP-HARN-agent-guidance`
- **When** they are read at the head
- **Then** each carries the change its row of `PROP-unmerged-proposal-rejection-target` names: the
  `SPEC_PROPOSAL_REJECTED_PENDING` row covers a legacy or mistakenly merged proposal and its fix applies the rule 9
  procedure plus the revert of the merged Planning changes outside the proposal directory; `choice: null` closing
  belongs to a decomposition return only; feedback of a rejection moves in the rejection commit.

### [AC-03] The spec bundle guidance carries the procedure

- **Given** the spec bundle sources (`workflows/sdd-proposal.md`, `templates/proposal.md`, the `spec` skill
  references `proposals-catalog.md`, `backlog.md.jinja`, `feedback-retirement.md` and `worker-records.md`, the
  `spec-next` skill and the `feedback-hygiene` playbook)
- **When** the bundle guidance tests run
  (`uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py`)
- **Then** they pass, asserting that the `sdd-proposal` Gate rule **Rejection discards the Planning branch** names
  the base commit, `devkit worktree finish plan-<slug> --discard`, the decision sentence (never a conversation
  quote) and that `status: rejected` is never written; that `worker-records.md` keeps `choice: null` closing for a
  decomposition return only; and that the playbook's `SPEC_PROPOSAL_REJECTED_PENDING` step applies the rejection
  procedure with the revert of the merged Planning changes.

### [AC-04] The hygiene warning names the procedure, its code and behavior unchanged

- **Given** a workspace with the spec bundle, a proposal directory and a single-file proposal with
  `status: rejected`
- **When** `rejected_proposals(root)` runs, or `devkit rules check -p hygiene` through the installed entry point
- **Then** it returns one `SPEC_PROPOSAL_REJECTED_PENDING` warning per proposal, as before; the message reads
  `<path> is rejected and still in the base`; the `[FIX]` names the rejection commit lookup, the rejection procedure
  (`sdd-proposal` Gate rules, the bundle's statement of `CAP-DLV-proposal-planning` rule 9), the ADR when lasting and the revert of the merged Planning changes outside the
  proposal directory; a workspace without the bundle still returns `None`.

### [AC-05] The accept and attach refusals name the procedure

- **Given** a bound proposal with `status: rejected`
- **When** `devkit spec proposal accept <slug> --by user` runs, or the attach check runs for its `plan-` branch
- **Then** accept still refuses with `SPEC_PROPOSAL_ACCEPT_REFUSED` and a fix naming the rejection procedure; the
  attach check still refuses with the reason `<unit> is rejected: a rejected proposal is never resumed; remove it
  with the rejection procedure`.

### [AC-06] Backlog and supersede refusals name the procedure

- **Given** a draft whose `plan-<slug>` branch exists, and a `--supersedes` target that is not `accepted`
- **When** `devkit spec proposal check <slug>` runs, or `devkit spec proposal new ... --supersedes <PROP ID>` runs
- **Then** the check still refuses with `SPEC_PROPOSAL_IN_PLANNING`, its fix saying a rejection discards the Planning
  branch (`sdd-proposal` Gate rules); the supersede refusal's fix says a rejected proposal is removed with the
  rejection procedure.

### [AC-07] A scaffolded proposal states the new path

- **Given** `devkit spec proposal new <slug>`
- **When** the proposal is scaffolded
- **Then** its `status` comment lists `draft | reviewing | accepted`; its Lifecycle "On rejection" line says that
  no worker runs and `status: rejected` is never written on the base, one base commit deletes the proposal and keeps what is
  still useful with the decision sentence, and `plan-<slug>` is discarded unmerged with
  `devkit worktree finish plan-<slug> --discard`; `templates/proposal.md` states the same path.

### [AC-08] Open proposals carry the new line and nothing else changes in them

- **Given** every `docs/proposals/PROP-*/proposal.md` present at the Development head
- **When** `git diff <handoff commit> -- docs/proposals/` is read
- **Then** each changed proposal differs only in its Lifecycle "On rejection" line, which equals the scaffolded
  wording with its own slug; the README's rejection line states that the Planning branch is discarded unmerged.

## 5. Source decisions

- `ADR-discard-rejected-planning`, points 1-7 (procedure, no status write, legacy status, reason record, no
  command, planned-rule end, other ends unchanged).
- User, Planning turn 1, q1: Development rewrites the "On rejection" line in every proposal open on its base.

## 6. Assumptions

1. The open proposals at the Development base are `PROP-planned-rule-markers`, `PROP-reconcile-rule-evidence` and
   `PROP-rule-status-lookup`; the five others the blueprint listed were handed off before this base and are not in
   `docs/proposals/`. A proposal that reaches the base later is the integrator's to align.
2. Contract markers that named rule 9 of `CAP-DLV-proposal-planning` by its old slug move to the slug of its new
   title, because the rule is renamed.
3. The proposal materials that describe the old procedure (`PROP-planned-rule-markers` materials) stay as written:
   they are that proposal's research, not its lifecycle line (Non-Goal 4).
