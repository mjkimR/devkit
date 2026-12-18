---
reconcile_id: REC-task-approach-policy
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-adaptive-development-and-research.md
    resolution: modified
  - file: docs/decisions/2026-12/20261218-task-approach.md
    resolution: modified
formal_docs:
  design: "none: The project use case has a transient request and no persisted schema or new mechanism document."
  domain: "none: The existing development approach glossary row covers project and task values."
  operations: "none: The CLI is read-only, with advisory recovery in the distribution reference and no service or operational routing."
---

# Task approach reconciliation

Compared `SPEC-task-approach-policy` with the implementation at 53c0f85eb.

- **Design**. The project use case and distribution configuration adapter implement the ten task rules in
  `CAP-DIST-sync-and-transactions`. The distribution reference documents the request shape, the two result
  objects, CLI flags and recovery example. The API and fresh-process tests compare AC-01 through AC-06.
  The existing distribution → project edge in `ARCH-05-4-distribution-components` suffices.
- **Domain**. The glossary distinguishes the project default from one request's effective approach.
  The simultaneous task test in `test_task_approach.py` checks this distinction across checkouts.
- **Operations**. The configuration reader retains its error precedence. The reference code table
  explains refusal and recovery tested by the malformed, legacy and unresolved cases. There is no stored
  task or service to repair.
- **Decisions**. Handoff already added the matching partial supersession to
  `ADR-adaptive-development-and-research` and kept its other supersessions. Only draft traces in
  `ADR-task-approach` changed during reconciliation. No planned marker in the targets requires promotion.
- **Consumers**. The policy digest still reads the committed snapshot in `integration/services/providers.py`.
  SDD mutations, attachment and applicability still read shared policy. Current workflow entry, retention,
  prerequisite checks and user scenarios stay with `PROP-sdd-task-entry` and `PROP-adaptive-task-entry`.
  Neither existing guard receives task authority. No agreed deliverable or source feedback remains open.
