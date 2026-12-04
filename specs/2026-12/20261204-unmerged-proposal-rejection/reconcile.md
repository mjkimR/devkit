---
reconcile_id: REC-unmerged-proposal-rejection
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/proposals/README.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document describes the proposal rejection procedure; the change adds no mechanism, format or component, only procedure text and message wording"
  domain: "none: DOMAIN-feedback-lifecycle names rejected only as a generic destination state, which stays valid; no entity or lifecycle state is added or removed (rejected stays a legacy proposal status)"
  operations: "none: no OPS document routes proposal rejection or the hygiene warning; the warning code, level and exit behavior are unchanged"
---

# Reconciliation: `SPEC-unmerged-proposal-rejection`

## Contract comparison

The targets follow `PROP-unmerged-proposal-rejection-target` section 1 and the diff `bd4a544f6..HEAD`; the decision
is `ADR-discard-rejected-planning`.

- `CAP-DLV-proposal-planning`: rule 9 renamed **Rejection discards the Planning branch** and rewritten to ADR points
  1, 2 and 4 (one base commit from the base checkout, its six parts, then the pull request, remote branch and
  `devkit worktree finish plan-<slug> --discard`; the remote-only branch, the blocked rejection and the branch-tip
  recovery point); its last part keeps the legacy hold of point 3 and names the revert of the merged Planning
  changes. Rule 13 gains the rejection exception; the feedback paragraph after rule 16 moves rejection feedback in
  the rejection commit; the `status` row marks `rejected` legacy. Matches `workflows/sdd-proposal.md` Gate rules and
  status table; verified by `test_a_rejection_discards_the_planning_branch_and_never_writes_the_status` and the
  hygiene, attach and accept tests whose contract markers now name the renamed rule.
- `CAP-DLV-proposal-authoring`: the `SPEC_PROPOSAL_REJECTED_PENDING` row matches `hygiene.py` (message
  `<path> is rejected and still in the base`, `[FIX]` with the procedure and the revert); the
  `SPEC_PROPOSAL_IN_PLANNING` row names the rule 9 exception, matching `backlog.py`. Verified by `test_hygiene.py`
  and `test_backlog_guard.py`.
- `CAP-DLV-proposal-acceptance`: "a legacy rejected one"; `accept.py` refusal unchanged in behavior, fix reworded;
  verified by `test_forms_the_command_does_not_accept[rejected]`.
- `CAP-DLV-delivery-workflows`: the `collect-feedback` paragraph drops the unmet-check sentence and the cleanup
  comparison; the `plan-accept` line says "a rejected (legacy) proposal". The attach row is unchanged.
- `CAP-DLV-workflow-envelopes`: `choice: null` closing belongs to a decomposition return; a rejection writes no
  answer. Matches `worker-records.md` section 2.
- `CAP-DOCS-document-model`: feedback stays current while a decomposition return awaits deletion; rule 8 unchanged.
- `CAP-HARN-agent-guidance`: decomposition-return feedback only stays until deletion; a rejection moves it in its
  commit from the branch copy (`feedback-retirement.md`). Lines on rejected prerequisites and retained anchors stay
  (legacy).
- `UC-plan-and-hand-off-a-proposal`: extension 2d names the rejection exception; extension 5a and Scenario 9
  ("A rejected proposal never reaches the base") describe the base commit and the discard; Scenario 7 and the
  minimal guarantee keep their meaning.
- `docs/proposals/README.md`: the rejection line.

Support, not Living Spec targets: the Lifecycle "On rejection" line of `PROP-planned-rule-markers`,
`PROP-reconcile-rule-evidence` and `PROP-rule-status-lookup` (the proposals open at this base) now equals the
`scaffold.py` wording with each slug (user, Planning q1); nothing else in them changed.

## Not changed

- devkit-docs (`terminal_statuses`, status help) and the scope registry's terminal statuses: `rejected` stays a
  readable legacy value (ADR point 3).
- `CAP-DOCS-document-lookup`, `CAP-GOV-spec-rules`, `ARCH-04-1-ecosystem-boundaries`, `DOMAIN-feedback-lifecycle`
  and `UC-resolve-stale-activity-branches`: re-read at this base; their statements on rejected proposals hold for
  the legacy case or for abandon (blueprint "Checked and unchanged").
- `depth-and-close.md`, `milestone-completion.md`, the `planning-worker` contract, `proposal_boundaries` guide and
  `next-work.md`: unchanged on purpose (blueprint section 2).
- Proposal research materials (`PROP-planned-rule-markers` materials and PADRs) keep their historical description of
  the old path (spec Assumption 3).
- `CAP-WT-task-worktrees` section 3a: its list of closes that use `devkit worktree finish --discard` is a
  non-exhaustive example list and stays correct; the rejection procedure names the discard itself (review-01
  finding 3, waived in reverify-01).

## Entrypoints

`devkit spec entrypoints derive --spec specs/2026-12/20261204-unmerged-proposal-rejection` proposes 47 new pairs, a
mechanical join of every touched module with every target. None is applied: the change only rewords messages,
docstrings and guidance in modules that already belong to their features, so no document gains a new doorway.

## Deferred work and source feedback

None. The spec has no source feedback, and nothing in scope is deferred. A proposal that reaches the base after this
Development base with the old "On rejection" line is the integrator's to align (spec Assumption 1).
