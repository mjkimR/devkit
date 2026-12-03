# Rejection procedure follow-up: decided direction and current mechanics

Evidence for `PROP-unmerged-proposal-rejection`, the follow-up proposal that changes how a proposal is rejected; the
user chose to split this change out of `PROP-planned-rule-markers` (challenger round 2), which depends on it. Inventory
read at the Planning head of `PROP-planned-rule-markers` (turn 2) and rechecked in turn 3 after the base merge;
capability IDs are those of the turn 3 head.

## Decided direction

- User (answer-01 q1): a rejected proposal's `plan-<slug>` branch is never merged into the base. The rejection is
  recorded as an ADR stating the direction not taken and why, and the branch is deleted.
- Host refinements (the user may override):
  1. Write the ADR only when the rejection is a lasting decision likely to come up again (a direction deliberately
     not taken); otherwise delete the branch with no record beyond the commit and the report.
  2. Before deleting, carry still-useful research into the ADR's evidence or a `docs/materials/` copy.
  3. Incoming edges to the rejected proposal (`depends_on`, feedback, citations) follow the existing prerequisite
     disposition and feedback retirement, now pointing to the ADR or removed.
  4. A draft rejected before any Planning branch exists has no branch: the existing deletion path applies.

## Current mechanics

There is no reject command. Rejection is a manual status edit followed by the normal merge:

- `CAP-DLV-proposal-planning` rule 9 ("Rejection changes the status only"): set `status: rejected`, reason in the
  commit message, close open questions with `choice: null`, merge the Planning branch; a later hygiene pass writes
  the rejection ADR, preserves feedback and deletes the proposal. Also §3 scope line 46, Scope Excluded line 56, the
  feedback paragraph after rule 13 (line 210) and the frontmatter table `status` row (line 265).
- `CAP-DLV-proposal-authoring`: the `SPEC_PROPOSAL_REJECTED_PENDING` row of its error table;
  `CAP-DLV-proposal-acceptance`: `SPEC_PROPOSAL_ACCEPT_REFUSED` for a `rejected` proposal.
- `CAP-DLV-delivery-workflows`: `collect-feedback` paragraph (lines 304-308, "Rejection starts no new agent",
  "like a rejection's cleanup") and the `plan-accept` request line 342.
- `UC-plan-and-hand-off-a-proposal`: extension 5a (lines 102-106), the feedback line 168, Scenario 9 (lines 238-244).
- `UC-resolve-stale-activity-branches` Scenario 10 (abandoning an accepted proposal: rejection ADR plus deletion on
  the base) is the nearest existing shape of the new procedure.
- Code (`packages/devkit-spec/src/devkit_spec/`):
  - `features/governance/usecases/hygiene.py` `rejected_proposals`: `SPEC_PROPOSAL_REJECTED_PENDING` warning and its
    `[FIX]`; `base/errors.py` `ProposalRejectedPendingWarning`; the `devkit.hygiene` entry point in
    `packages/devkit-spec/pyproject.toml`.
  - `features/proposals/usecases/accept.py` (refuses a `rejected` proposal), `features/delivery/usecases/attach.py`
    (refuses to attach a `rejected` proposal), `features/proposals/usecases/backlog.py` line 79 and
    `features/proposals/usecases/scaffold.py` lines 188 and 367-368 (scaffolded rejection text),
    `features/scope/services/collection.py` line 291 and `features/scope/services/observation.py` line 85 (`rejected`
    as a terminal status).
- Spec bundle (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`): `workflows/sdd-proposal.md` (Plan accept
  comment lines 55-56, status table line 102, Gate rules "Rejection changes the status only" line 114),
  `templates/proposal.md` line 48, `skills/spec/references/proposals-catalog.md` line 12,
  `skills/spec/references/backlog.md.jinja` Prerequisite disposition, `skills/spec/references/feedback-retirement.md`,
  `skills/spec/references/worker-records.md` §2 (closing questions when a rejection ends Planning),
  `skills/spec/references/depth-and-close.md` (Abandon row), `skills/spec-next/SKILL.md` lines 19 and 37,
  `skills/spec-next/references/next-work.md` line 36, `playbooks/feedback-hygiene/SKILL.md` Step 4 and completion
  conditions, `skills/spec/references/milestone-completion.md` (rejected members).

## Consequences to settle in the follow-up's Planning

- Feedback and research live on the unmerged branch: the rejection commit on the base must carry open feedback
  (feedback retirement) and kept research before the branch is deleted.
- With no merge, `status: rejected` is never written on the base, so `SPEC_PROPOSAL_REJECTED_PENDING`, the
  `rejected` refusals in accept and attach, and the `rejected` status value become legacy paths: keep, narrow or
  retire them.
- Closing open questions with `choice: null` answers on a branch that is deleted leaves no record; the report or
  ADR carries the reason instead.
- The `rejected` status has dependents outside devkit-spec: `devkit_docs.features.documents.models.kinds`
  (`terminal_statuses` including `rejected`, line 207), the status help in
  `devkit_docs/features/documents/cli/commands.py` line 200 and `cli/search.py` line 49, and the
  `SPEC_PLANNED_WORK_ENDED` trigger for a rejected proposal (`PADR-rule-markers` rule 8). Retiring or narrowing the
  status updates them together.
- Branch deletion goes through the existing discard path (`devkit worktree finish plan-<slug> --discard`) after the
  base commit, as in `UC-resolve-stale-activity-branches` Scenario 10.
