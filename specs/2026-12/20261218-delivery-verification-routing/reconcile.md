---
reconcile_id: REC-delivery-verification-routing
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
    resolution: modified
  - file: docs/usecases/delivery/UC-route-development-intent.md
    resolution: modified
related_designs: [DESIGN-proposal-handoff]
formal_docs:
  domain: "none: Stage records, playbook aliases, proposals and milestone identities retain their existing meaning and lifecycle."
  operations: "none: Existing handoff warnings, Host holds and workflow recovery remain the action owners. No new operational state or response procedure."
---

# Reconciliation for `SPEC-delivery-verification-routing`

Compared the implementation at `0a3c10fc34f64b49f07098f62779b1f5f27d3d88` with the contracts below.

- `CAP-DLV-delivery-roles` owns the comparison and inspection criteria in the delegation skill and worker
  reference. The support index and worker validation regressions exercise actual Git and inspection outcomes.
- `CAP-DLV-proposal-handoff` owns the added review reason on existing unresolved entries.
  `DESIGN-proposal-handoff` records where the read-only pass runs in the handoff use case.
  The residual service and CLI regressions cover moved origins, historical exclusions and review-only examples.
- `CAP-DLV-backlog-and-milestones` describes the snapshot used by the navigator's next-work reference.
  The moving-base test exercises the documented Git commands with uncommitted edits and archived dependencies.
- `CAP-HARN-agent-guidance` owns intake. `CAP-DIST-context-and-playbooks` owns selection and authorization.
  `UC-route-development-intent` follows these contracts on exact invocation and remediation.
  Compared the spec router and playbook reference with the consumption instructions and generated playbook
  skill, their guidance tests and distribution retrieval tests.

No planned direction in the targets is delivered separately. No source feedback, waivers or deferred work.
The existing procedures keep approval and recovery authority. There is no new stored identity or ordering.

The second comparison closes both findings of `reconcile-check-01.yaml`. The multiline definition regression
now verifies a destination after an escaped closing bracket. The continued title and fenced link test also confirms
that five destination lines are reported without modifying examples. The Host verifies the initial authority and
plan for missing registration paths and reruns inspection for every verified wave addition.
