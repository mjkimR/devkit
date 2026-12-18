---
reconcile_id: REC-adaptive-task-entry
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
formal_docs:
  design: "none: The adaptive entry uses the existing task-approach interface and free-form In flight notes. The bundle adds no new schema or executable mechanism."
  domain: "none: The task keeps its existing request identity from ADR-task-approach. A boundary identifies an assignment as before."
  operations: "none: Refusal and retry remain local Host actions in the existing skill. No new error or service route."
---

# Reconciliation for `SPEC-adaptive-task-entry`

Compared the adaptive bundle and installed-consumer tests at a77bfd574 with
`PROP-adaptive-task-entry-target`. Both targets are active. Neither carries a planned rule for this change.

- **Domain**. `ADR-task-approach` and `CAP-DIST-sync-and-transactions#task-continuity` retain
  the meaning of a request. The skill and pointer use one explicit or inherited choice without changing
  configuration. Wheel tests execute the entry examples and inspect the next ordinary choice.
- **Design**. `CAP-DLV-adaptive-development` keeps the approach inspection and inactive entry IDs.
  Its additional rules reflect the skill, delegation and current-context references and template.
  The Host checks each checkout and preserves the original task separately from assignment IDs and
  the sequence pointer. The projection tests check the pointer and example brief. The dual fixture
  checked context and Git across changed source and repair. Task 1 records its limits.
- **Operations**. `UC-advance-an-idea` steps 1–3, recovery and scenarios 1–3 follow the entry and
  current-context guidance. Configuration errors, an SDD result, missing evidence and competing writes
  have distinct responses. Refusal covers file bytes, configuration, context, index and refs. The wheel tests check error codes and preservation. The README and
  installation guide separate explicit use from changing the default or adopting SDD.

The skill and reference entrypoints already identify both contracts. A package-wide root would include
unrelated kernel implementation and tests. The installation guide teaches setup and is not a code entrypoint. No dependency edge, architecture change, new glossary term,
support artifact, deferred delivery item or source feedback arose.
