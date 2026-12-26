---
reconcile_id: REC-decision-scope-in-planning
status: resolved
targets:
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-planning-alternatives.md
    resolution: modified
formal_docs:
  design: "none: The scenario text passes through the unchanged body classifier and spec renderer. No new field or storage format."
  domain: "none: The same scenario IDs link the proposal, spec and tasks. No change to proposal ownership or lifecycle."
  operations: "none: Missing sources still follow the caller and Host recovery route. No new command, failure code or remedy."
---

# Reconciliation of `SPEC-decision-scope-in-planning`

## Guidance and evidence

The three additions in `PROP-decision-scope-in-planning-target` match the guidance and
contract tests delivered together. The three references in `ADR-planning-alternatives` §4
now point to their active rules. Neither target has a planned rule or document to activate.
No change to decision ownership, review severity, approval or authority follows from the comparison.

- `CAP-HARN-agent-guidance#assessment-of-alternatives` covers the Planning pointer and shared comparison.
  A1–A5 test exclusion, execution and both recommendations against the same design constraint.
- `CAP-HARN-agent-guidance#scope-carried-into-work` covers proposal criteria and developer readings.
  B, C, D, E and F check scope, missing evidence, changed premises, duration and linked sources.
- `CAP-HARN-agent-guidance#review-of-exclusions` covers both challenger and result review before the ordinary
  unchanged-effect exit. The independent reviews in replay.md include the subsequent compulsory field.
  `CAP-DLV-delivery-workflows#change-compared-with-the-human-decision` still governs changed effects.
  `CAP-DLV-delivery-workflows#declared-supersession-severity` retains the planned transition test.

## Other owners

- `DESIGN-proposal-handoff` retains the mechanism in devkit-development's `features/proposals/services/body.py`
  and `features/proposals/usecases/specs.py`. Both remain unchanged. The transfer test verifies §4 outside notes.
- `DOMAIN-delivery-relationships` retains the same ownership and identity. Six scenario IDs survived
  handoff, exercise rewrite and task lookup. `UC-plan-and-hand-off-a-proposal` still follows its existing
  evidence, review and handoff steps. No operator interaction changed.
- `CAP-HARN-agent-guidance#unresolved-reading` retains responsibility for verification of unavailable evidence.
  The caller and Host still isolate the affected change, as C1 through C4 demonstrate.
- `ARCH-04-delivery-strategy` §§4–5 and `ARCH-04-1-ecosystem-boundaries` preserve gate, activity and role
  ownership. Live checks retain direct discovery and permit other authorized delegation without a fixed depth.
  The hypothetical former depth limit provides no basis for changing live behavior.

No source feedback or deferred deliverable is attached. The approved exercise excludes live coordination trials.
