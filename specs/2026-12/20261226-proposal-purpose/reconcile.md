---
reconcile_id: REC-proposal-purpose
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-acceptance.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/work/proposals/README.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-proposal-handoff describes how services/body.py carries the body, and that file is unchanged"
  domain: "none: the purpose is text in an existing document; no concept, relation or status is added"
  operations: "none: the diff changes no command, code or recovery path, only the body prompts of the scaffold: one added, two reworded"
---

# Reconciliation: `SPEC-proposal-purpose`

The code review is closed; the blind replay of AC-06 is in `MAT-challenger-purpose-replay`. `reconcile-check-01` is
the independent check of the reflection below, and `reconcile-check-02` verifies its fixes.

- Every rule draft of `PROP-proposal-purpose-target` is written as a current rule in its owner document. One differs:
  **Purpose prompt** names the purpose and sections 1 to 3 as the equal prompts, because section 4 holds lifecycle notes
  that already differ between the scaffold and the template.
- `CAP-DLV-proposal-acceptance` section 4.5 lists what the Host presents, so it now names the purpose and cites the rule.
  The blueprint did not list this document; `reconcile-check-01` found it.
- `UC-plan-and-hand-off-a-proposal` keeps its steps, questions and gates. Its steps 5 and 2a leave the content of the
  acceptance request to `CAP-DLV-proposal-planning`, which states that the purpose is shown.
- Nothing under `docs/system/architecture/` or in an ADR states the body of a proposal.
- Entrypoints are unchanged: each target already lists the files where its reading starts.
- No target document gains or loses a `[planned]` rule through this change.
- Deferred work: `FB-nested-non-goals-miss-the-spec-section` and `FB-native-role-context-is-not-fresh` stay open.
