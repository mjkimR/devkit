---
id: PROP-unmerged-proposal-rejection
title: Reject a proposal without merging its Planning branch
summary: 'Rejects a proposal by deleting its unmerged Planning branch, recording a lasting rejection as an ADR, instead of merging status: rejected into the base.'
status: reviewing                     # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: L                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
boundaries:
  owns:
    - docs/capabilities/delivery/
    - docs/usecases/delivery/
    - packages/devkit-spec/src/devkit_spec/
    - packages/devkit-spec/tests/
    - docs/capabilities/documents/CAP-DOCS-document-model.md
    - docs/capabilities/harness/CAP-HARN-agent-guidance.md
    - docs/proposals/
  excludes:
    - docs/decisions/
    - docs/materials/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-unmerged-proposal-rejection] Reject a proposal without merging its Planning branch

## 1. Background & Hypothesis

Today a proposal is rejected by merging its Planning branch: `CAP-DLV-proposal-planning` rule 9 ("Rejection changes
the status only") sets `status: rejected` with the reason in the commit message, closes open questions with
`choice: null` answers and merges `plan-<slug>`; a later hygiene pass writes the rejection ADR, preserves feedback and
deletes the proposal, and `devkit rules check -p hygiene` warns with `SPEC_PROPOSAL_REJECTED_PENDING`
(`CAP-DLV-proposal-authoring`) until it does. There is no reject command.

PROP-planned-rule-markers makes Planning write planned rules into real capability documents on `plan-<slug>`. Merging
a rejected Planning branch would then land rejected direction in the Living Spec. The change applies to every
proposal, whether or not its Planning edits capability documents.

Decided direction (user): a rejected proposal's `plan-<slug>` branch is never merged into the base; the rejection is
recorded as an ADR and the branch is deleted.

Refinements (Host, accepted by the user):

1. Write the ADR only when the rejection is a lasting decision likely to come up again (a direction deliberately not
   taken); otherwise delete the branch with no record beyond the base commit and the report.
2. Before deletion, carry still-useful research into the ADR's evidence or a `docs/materials/` copy.
3. Incoming edges (`depends_on`, feedback, citations) follow the existing prerequisite disposition and feedback
   retirement, now pointing to the ADR or removed.
4. A draft rejected before any Planning branch exists has no branch and keeps the existing deletion path.

Hypothesis: rejecting on the base, with the branch discarded, keeps rejected direction out of the Living Spec and
removes the pending-cleanup state that the merge-then-hygiene path needs.

## 2. Technical Spike Questions

- **Q1**: How does open feedback and kept research reach the base before the branch is deleted: one base commit that
  retires feedback and copies research, then `devkit worktree finish plan-<slug> --discard`, as in
  `UC-resolve-stale-activity-branches` Scenario 10?
- **Q2**: With `status: rejected` never written on the base, should `SPEC_PROPOSAL_REJECTED_PENDING`
  (`ProposalRejectedPendingWarning`, the `devkit.hygiene` entry point), the `rejected` refusals in `accept` and
  `attach`, and the `rejected` status value be kept, narrowed or retired?
- **Q3**: Retiring or narrowing `rejected` touches its devkit-docs dependents (`terminal_statuses` in
  `devkit_docs.features.documents.models.kinds` and the status help in `cli/commands.py` and `cli/search.py`). Which
  change keeps already rejected proposals in other repositories readable?
- **Q4**: Open questions closed with `choice: null` answers on a deleted branch leave no record. Does the ADR or the
  report carry the reason, and what does `worker-records` §2 say instead?
- **Q5**: Is a command (for example a reject operation) needed to make the base commit and discard deterministic, or
  is a documented procedure enough?
- **Q6**: The `SPEC_PLANNED_WORK_ENDED` trigger that PROP-planned-rule-markers plans for a rejected proposal: what
  event replaces a merged `status: rejected`?

## 3. Proposed Design & Impact

Direction only; Planning settles the mechanics.

- Living Spec: `CAP-DLV-proposal-planning` rule 9, its scope lines, the feedback paragraph after rule 13 and the
  `status` row of the frontmatter table; `CAP-DLV-proposal-authoring` (the rejected-proposal hygiene warning);
  `CAP-DLV-delivery-workflows` (`collect-feedback` paragraph, `plan-accept` request line);
  `UC-plan-and-hand-off-a-proposal` (extension 5a, feedback line, Scenario 9); `UC-resolve-stale-activity-branches`
  Scenario 10 as the nearest existing shape.
- Open proposals (`docs/proposals/`): the scaffolded "On rejection" line of each `proposal.md` open on the base.
- Code (`packages/devkit-spec/src/devkit_spec/`), message text and tests only (Planning decisions, Q2):
  `features/governance/usecases/hygiene.py`, `base/errors.py`, `features/proposals/usecases/accept.py`,
  `features/delivery/usecases/attach.py`, `features/proposals/usecases/backlog.py`,
  `features/proposals/usecases/scaffold.py`. The scope services, the `devkit.hygiene` entry point and devkit-docs
  stay unchanged (Q3).
- Spec bundle (`bundles/spec/bundle/`): `workflows/sdd-proposal.md`, `templates/proposal.md`, the `spec` skill
  references `proposals-catalog.md`, `backlog.md.jinja` (Prerequisite disposition), `feedback-retirement.md`,
  `worker-records.md` §2, `depth-and-close.md` (Abandon row) and `milestone-completion.md`, the `spec-next` skill and
  its `next-work.md`, and the `feedback-hygiene` playbook Step 4.

Non-Goals: the planned-rule marker syntax and its notices (PROP-planned-rule-markers); any change to acceptance or
handoff.

Sequencing: this proposal precedes PROP-planned-rule-markers, which adds a `depends_on` edge to it. It has no
prerequisite of its own.

Size L: one feature spec, but it spans eight Living Spec documents, six devkit-spec modules (text and tests) and
about ten spec bundle files.

### Planning decisions

The decision is `PADR-discard-rejected-planning`; the exact changes per document are in
`PROP-unmerged-proposal-rejection-target`.

- **Q1, carry-over** (PADR 1): yes, one Backlog commit on the base, from the base checkout while `plan-<slug>`
  exists, then `devkit worktree finish plan-<slug> --discard`, the shape of `UC-resolve-stale-activity-branches`
  Scenario 10. The commit writes the ADR when the rejection is lasting, copies kept research into the ADR or a
  `docs/materials/` document, moves open feedback by the feedback retirement procedure (branch files read with
  `git show plan-<slug>:<path>`), applies the prerequisite disposition and deletes the draft. The Planning pull
  request and a pushed remote branch are closed before the discard. A draft without a Planning branch takes the same
  commit without the branch steps, which is today's deletion path. Challenger round 1 added: rule 13's exception for
  this deletion, reading a fetched `origin/plan-<slug>` when no local branch exists (discard only a local branch),
  the branch copy of feedback winning, citations of the rejection commit for branch-only documents, the branch tip
  named in the report, and a blocked rejection that commits `status: rejected` on the unmerged branch only.
- **Q2, legacy status** (PADR 2-3): keep `rejected` as a readable legacy value that the procedure never writes. The
  accept and attach refusals and `SPEC_PROPOSAL_REJECTED_PENDING` stay, with messages and `[FIX]` naming the new
  procedure; they cover proposals merged as rejected before this change and a mistaken merge, whose cleanup also
  reverts the merged Planning changes outside the proposal directory (planned rules included). Retiring them
  (option C) would turn such a proposal back into live, acceptable work. The scaffold and template stop listing
  `rejected` as a value to write.
- **Q3, devkit-docs** (PADR 3): no devkit-docs change. `terminal_statuses` and the status help keep `rejected`, so
  already rejected proposals in other repositories stay historical, resolvable and hidden by default. The devkit-docs
  paths leave `owns`.
- **Q4, reason** (PADR 4): the rejection commit message always carries the user's decision and reason as one
  decision sentence; the ADR repeats it when written; the rejection report names the commit, the ADR or why none was
  written, and the preservation paths. Open questions are not answered; their records go with the branch.
  `worker-records` §2 keeps `choice: null` closing for a decomposition return only.
- **Q5, command** (PADR 5): a written procedure, no reject command. Its judgment steps (lasting or not, which
  research, each edge with the user) cannot be mechanized, and the existing discard already makes branch deletion
  deterministic; the kept `SPEC_PROPOSAL_REJECTED_PENDING` catches a mistaken merge.
- **Q6, planned-work end** (PADR 6): a rejected proposal's planned rules never reach the base, so no replacement event
  is needed there. Deleting a proposal makes its marker ID resolve to nothing, which PROP-planned-rule-markers'
  `SPEC_PLANNED_WORK_ENDED` already reports; its `status: rejected` clause stays valid for the legacy case. That
  proposal's trigger text needs no change.
- **Boundaries outside delivery**: `CAP-DOCS-document-model` (feedback of a rejected proposal awaiting cleanup) and
  `CAP-HARN-agent-guidance` (rejected feedback stays until deletion) change and join `owns`; `CAP-DOCS-document-lookup`,
  `CAP-GOV-spec-rules`, `ARCH-04-1-ecosystem-boundaries` and `DOMAIN-feedback-lifecycle` stay valid as written.
  `CAP-DLV-workflow-envelopes` (a rejection closes questions) changes too (challenger round 1).
- **Stale "On rejection" lines** (user, q1 of Planning turn 1): Development rewrites the scaffolded "On rejection"
  line to the new procedure in every proposal open on the base at Development time (eight at the Planning head,
  `PROP-planned-rule-markers` included), the same wording the template and `scaffold.py` then emit. No merge-time guard
  in devkit-agt. `owns` takes `docs/proposals/` for those `proposal.md` files (and the README); a proposal whose
  Planning branch is open may need a trivial merge of that line.
- **Other ends without delivery** (PADR 7): decomposition return, supersede and abandon are unchanged.
- **Design, domain and operations**: unaffected. No `DESIGN-`, `DOMAIN-` or `OPS-` document describes the rejection
  procedure (`DOMAIN-feedback-lifecycle` names "rejected" only as a generic destination state).
- **Size**: `L` holds by breadth (about 25 files across Living Spec, bundle and code), though the code part shrank to
  message text; `dev_effort` stays `medium`.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr unmerged-proposal-rejection "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept unmerged-proposal-rejection --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff unmerged-proposal-rejection.
- On rejection: change only status: rejected, with the user's decision and reason as a decision sentence in the
  commit message (no quote); a later hygiene pass writes the rejection ADR and deletes the proposal directory.
-->
