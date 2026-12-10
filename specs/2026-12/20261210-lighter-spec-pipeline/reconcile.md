---
reconcile_id: REC-lighter-spec-pipeline
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
  - file: docs/decisions/2026-10/20261030-explicit-envelope-commits.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-delivery-classification.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-decision-ledger.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-record-commits-per-actor-turn.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-moonshot-by-judgment.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-read-only-playbook-offer-non-blocking.md
    resolution: modified
formal_docs:
  design: "none: the change edits delivery guidance and one rule fix inside RULE-reconcile-contract; no DESIGN document describes the rule engine fix protocol or the bundle guidance"
  domain: "none: no domain term is introduced or renamed; feedback, envelope, moonshot and playbook keep their meanings"
  operations: "none: no runtime, deployment, CI or release procedure changes; the commit cadence is delivery policy owned by CAP-DLV-delivery-workflows"
---

# Reconcile: `SPEC-lighter-spec-pipeline`

## Living Spec reflection

- `CAP-DLV-delivery-workflows`: Rule 18 replaced in landed form as `CAP-DLV-delivery-workflows#record-commits-per-actor-turn`
  (AC-01); `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` changes only its closing-check
  sentence (AC-03); the proposal `collect-feedback` paragraph and the `feedback` envelope-table row state the Planning
  sweep record (AC-02), including the review-01 fix: a run also writes a `feedback` envelope when the latest one is
  not PASS, so the `collect-feedback` exit stays passable. Rules 9 and 12 are unchanged (AC-12).
- `CAP-DLV-project-policy`: the Planning sweep paragraph and the rejection coverage source (AC-02).
- `CAP-DLV-delivery-roles` and `UC-drive-development-to-integration`: the worker commits its records per actor turn
  (AC-01).
- `CAP-DLV-proposal-planning`: `CAP-DLV-proposal-planning#moonshot-by-judgment` and
  `CAP-DLV-proposal-planning#moonshot-material` replace the two former moonshot rules; the split-screen sentence of
  `CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning`,
  `CAP-DLV-proposal-planning#minimal-and-target-options` and `CAP-DLV-proposal-planning#divergence-routing` are edited
  in place (AC-05, AC-06).
- `CAP-DLV-backlog-and-milestones`: its Backlog paragraph asks for no size estimate at intake and screens for a split by
  content, and its spec-next sentence no longer names the `XL` split trigger (recorded scope extension on T-06,
  AC-05; the Backlog paragraph after reconcile-check-01).
- `CAP-HARN-agent-guidance`: `CAP-HARN-agent-guidance#playbooks-offered-at-intake-writing-ones-wait` replaces the
  former intake-offer rule (AC-08).
- `CAP-GOV-spec-rules` section 3.10 and its catalog Fix cell: the canonical-path fix of `RULE-reconcile-contract`
  (AC-11), matching `packages/devkit-spec/src/devkit_spec/features/governance/usecases/reconcile_contract.py`.
- Decisions: `ADR-record-commits-per-actor-turn`, `ADR-moonshot-by-judgment` and
  `ADR-read-only-playbook-offer-non-blocking` were promoted at handoff; their citations of replaced rules are now
  plain-text history. `ADR-delivery-classification`, `ADR-decision-ledger` and `ADR-brief-only-moonshot-subagent`
  carry the "Superseded in part by" pointers (AC-13); `ADR-explicit-envelope-commits` keeps its decision with its
  Context no longer assuming a commit at every stage boundary.

## Planned direction

No `[planned]` rule or `status: planned` document exists in the targets; the four replaced rules were written in
landed form directly, with no `Replaces` sentence left.

## Renamed rule citations

The old IDs of the four replaced rules are cited by no Living Spec document, test or bundle asset; completed specs
and the Planning evidence material keep them as history.

## Formal documents

Design, domain and operations: unaffected, with the bounded reasons in the frontmatter.

## Deferred work and source feedback

- Session-depth changes (part A) are not delivered and get no follow-up draft by the user's Planning decision
  (historical Git `f1ccad2e935cf0e18bfb82792f3a77cf93478a39:docs/proposals/PROP-lighter-spec-pipeline/envelopes/answer-02.yaml`
  q1).
- The user-held items are tracked as open feedback: `FB-worker-continue-on-sync-drift`,
  `FB-narrow-planned-marker-inspection` and `FB-relax-draft-pickup`.
- The separate bugfixes named in the Non-Goals are tracked: `FB-envelope-commit-literal-pathspecs-break-sync-check`
  and `FB-wave-commit-refused-by-repo-wide-gate`, both already resolved.
- `FB-padr-summary-placeholder-asks-y-statement`, recorded during Planning, is outside the agreed scope and stays
  open.

## Entrypoints

`devkit spec entrypoints derive` was reviewed: each candidate list is the cross product of every task boundary with
every target, and the doorways of the touched rules are already declared (the spec bundle guidance and
`reconcile_contract.py` for `CAP-GOV-spec-rules`), so no entrypoint pair was written.
