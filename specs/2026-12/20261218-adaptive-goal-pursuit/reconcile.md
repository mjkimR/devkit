---
reconcile_id: REC-adaptive-goal-pursuit
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/decisions/2026-12/20261218-adaptive-goal-completion.md
    resolution: modified
formal_docs:
  design: "none: the four skill files at 8b8a40887 use the existing context headings and change no serialized format or resolver."
  domain: "none: provisional checks in evidence-and-iteration.md leave the existing user authority and outcome identity intact."
  operations: "none: current-context.md keeps the same checkpoint triggers, validation commands and recovery owners."
---

# Reconciliation of `SPEC-adaptive-goal-pursuit`

Compared the entry, discovery, evidence and current-context references at 8b8a40887 with
`PROP-adaptive-goal-pursuit-target`. The entry distinguishes a bounded action from continued work.
Discovery holds only dependent actions. The comparison and checkpoint examples exercise the remaining
limits and preserve evidence separately from unfinished work. See the five probes in `TASKS-adaptive-goal-pursuit`.

- `CAP-DLV-adaptive-development#adaptive-clarification` keeps its ID and incorporates the clarification draft.
  Rules 46–51 cover the other six drafts. The contract-marked tests shipped with those rules.
- `UC-advance-an-idea` steps 4–7, extensions and scenarios 15–19 cover both endpoints, recovery and partial outcomes.
- `ADR-adaptive-goal-completion` now links the three delivered rules. Its decision is unchanged.
  None of these targets has a planned marker to retire. No deferred work or source feedback.

The existing entrypoints already cover the skill and references. A package-wide candidate would also
include unrelated runtime features. No new schema in `DESIGN-adaptive-extension-schema`, domain object,
failure code, feature edge or deployment change arises from conditional instructions. The planning
architecture search still applies to this diff.
