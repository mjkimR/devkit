---
reconcile_id: REC-orchestration-intent
status: resolved
targets:
  - file: docs/direction/intents/delivery/adaptive-delegation.md
    resolution: modified
  - file: docs/direction/intents/distribution/explicit-delegation.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/README.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-choice-identity already derives <root>/intent/<stem> from the path, and the lookup source is unchanged"
  domain: "none: no term, identity or lifecycle changes, and the glossary already defines the Intent record"
  operations: "none: the change adds no command, symptom or recovery step"
---

# [REC-orchestration-intent] Reconciliation of SPEC-orchestration-intent

## Reflection

| Target | Change |
| --- | --- |
| The two Intent records | Equal to their text in `target-docs.md`; keys `global/intent/adaptive-delegation` and `global/intent/explicit-delegation` |
| `CAP-DLV-adaptive-development` | "Choice scope" adopts the adaptive record in scope `adaptive` |
| `CAP-DIST-essential-bundle` | "Choice scope" adopts the explicit record in scope `explicit` |
| `docs/README.md` | The directory map lists `direction/intents/` |

No rule text changed, and `target-docs.md` drafts no rule. This change delivers no `[planned]` rule in either capability.

## Unaffected documents

- Architecture: `ARCH-04-2-delivery-policy` line 51 is the only normative line on these choices. It cites
  `ADR-adaptive-host-discretion` and stays true.
- Decisions: the records restate `ADR-adaptive-host-discretion`, `ADR-active-orchestrate-delegation` and
  `ADR-orchestrate-fewer-limits` without changing them.
- Use cases: no step, extension or postcondition changes.

## Entrypoints

None added. The change touches documents and one test, and a test is no entrypoint.

## Deferred work and feedback

- `FB-direction-records-references-unchecked` stays open. It tracks the unchecked references in record bodies, which are
  outside the agreed scope.
- `PROP-decision-context` owns bringing the records to the Host and its delegates. `PROP-decision-review` owns comparing
  cumulative changes with them.
