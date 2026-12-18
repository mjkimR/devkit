---
reconcile_id: REC-sdd-task-entry
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/development/reference/spec.md
    resolution: modified
related_designs: [DESIGN-proposal-handoff]
formal_docs:
  domain: "none: The shared task identity and proposal dependency model are unchanged."
  operations: "none: The Host uses the existing policy and workflow advisories and owns all recovery."
---

# Task entry and lifecycle reconciliation

The eleven targets in `PROP-sdd-task-entry-target` reflect the verified change from 0b1e07f78.
No delivered planned markers remain. Existing examples of planned capability rules still describe
workflow behavior. No scope or feedback item was deferred.

- AC-01. `CAP-HARN-agent-guidance` and `UC-route-development-intent` follow the rendered pointer,
  skill, resume and worker instructions tested by test_task_intake.py. The Context first and Read
  through the command rule names remain stable for incoming evidence and decisions.
- AC-02 and AC-03. `CAP-DLV-delivery-workflows` owns task applicability.
  `CAP-DLV-project-policy`, `CAP-DLV-spec-bundles`, `CAP-DLV-proposal-authoring`,
  `CAP-DLV-proposal-acceptance` and `CAP-DLV-proposal-handoff` describe their command interfaces
  alongside the spec reference. The policy inspection tests and test_task_lifecycle.py exercise
  continuation, approvals and fresh processes through fixture landing.
- AC-04 and AC-05. `CAP-GOV-spec-rules` explains the staged and committed evidence in governance
  ownership.py and retirement.py. test_ownership.py and test_retirement_gate.py cover transfer
  and retirement, including unrelated losses and the real hook.

## Formal responsibility assessment

`DESIGN-proposal-handoff` now traces preflight and forwarding in delivery native_plan_accept.py,
native_handoff.py and handoff.py through proposals handoff.py. The same proposal-to-spec transition
carries the existing gate record. The design owns the order and capabilities own guarantees.
`DOMAIN-delivery-relationships` needs no edit because task evidence changes neither proposal membership
nor dependency disposition. The glossary and `CAP-DIST-sync-and-transactions` already distinguish
task and project approaches. No operational escalation changes follow from the new CLI input.
The same Host verifies active work and repairs missing prerequisites in `UC-route-development-intent`.

Entrypoint derivation suggested broad directories and tests. Kept existing command and design
entrypoints because they already lead to the changed operations. The use case links the Host
intake capability, which delegates resolution to the distribution contract.
