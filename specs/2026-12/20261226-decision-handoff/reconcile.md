---
reconcile_id: REC-decision-handoff
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
formal_docs:
  design: "none: the handoff still carries the acceptance body and preserves existing H3 IDs"
  domain: "none: the same scenario ID and task requirements identify the same obligations, without any new entity or state"
  operations: "none: missing evidence still goes through the caller to the Host without a new command or recovery procedure"
---

# Reconciliation of `SPEC-decision-handoff`

## Contract comparison

Compared the implementation from `68db86384` through `cacb74702` with the nine rule drafts of
`PROP-decision-handoff-target`. All three targets are active. None has an outstanding planned rule for this change.

- `CAP-DLV-proposal-planning#decision-readings-in-criteria` owns the scenario. The Planning reference and
  template lifecycle notes direct authors to put the original reading and check in Acceptance Criteria.
  The first three scaffold prompts remain identical. The integration test carries the scenario through
  `carry_proposal_body` and `ensure_ac_ids` without placing the clause in optional notes.
- `CAP-DLV-delivery-workflows#decision-readings-in-the-spec`, `CAP-DLV-delivery-workflows#missing-inputs`
  and `CAP-DLV-delivery-workflows#reading-and-check-by-task` cover the rewrite and missing input through
  `spec-specify`, `spec-plan` and `spec-tasks`. All nine task links resolved to readings and checks.
  An affected reproduction test still precedes the fix.
- `CAP-HARN-agent-guidance#assigned-readings` and `CAP-HARN-agent-guidance#original-before-edit` cover
  assignment and execution. Before planning, the caller uses the original sources and available criteria. The developer completes
  the links before implementation or reproduction. The payload checks read access. The shared context requires an original on
  restart. A fresh developer applied the named clauses in the replay in `PLAN-decision-handoff` §6.
- `CAP-HARN-agent-guidance#reuse-of-discovery`, `CAP-HARN-agent-guidance#unresolved-reading` and
  `CAP-HARN-agent-guidance#coverage-of-new-effects` bound reuse. The missing source delayed only one edit.
  In the direct example Task 1 covered the designer input. A delegate field for Adaptive required Task 2
  and a separate reading. I withheld the field, linked the assignment to AC-01, reread the clause and
  verified the original input was unchanged and the field optional. The wording remained open under
  `CAP-DLV-proposal-planning#moonshot-brief` and `ADR-brief-only-moonshot-subagent` §4.

## Other responsibilities

`DESIGN-proposal-handoff` still describes the unchanged proposal services and file transfer.
`DOMAIN-delivery-relationships` and `INV-request-ownership` still apply to the same Unit and approval.
The feature and bugfix workflow definitions retain stage order. `UC-plan-and-hand-off-a-proposal` keeps
its existing actor goal and transfer guarantees. The new content guides authors within those steps.
`ARCH-04-delivery-strategy` and `ARCH-04-2-delivery-policy` retain the same gate and role boundaries.
No screens, CLI surface, deferred work or directly linked open feedback changed.

The new rules name their exact bundle entrypoints. The template, tests, receipt and Unit records are
not document-wide adapters.
