---
reconcile_id: REC-review-plan-completeness
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-spec-wave-execution/design.md
    resolution: modified
  - file: docs/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md
    resolution: modified
related_designs:
  - DESIGN-spec-wave-execution
formal_docs:
  domain: "none: docs/domain/ holds no review, severity or wave-handoff statement (rg search, blueprint section 6); commitment and purpose test are bundle procedure wording, not domain terms"
  operations: "none: OPS-spec-wave-recovery reads handoff item 4 only for admitted expected failures, which item 4 still carries unchanged; no other docs/operations/ document holds a review or wave-handoff route, and the change adds no symptom, command or recovery path"
---

# Reconcile: `SPEC-review-plan-completeness`

## Capabilities

| Document | Edit | Source |
| --- | --- | --- |
| `CAP-DLV-delivery-workflows` section 3 | Rules 29-34 written as current rules from the `PROP-review-plan-completeness-target` drafts, `[planned]` dropped, each with its `Evidence:` test path: `CAP-DLV-delivery-workflows#plan-commitments-verified-at-final-review`, `CAP-DLV-delivery-workflows#handoff-entries-are-claims`, `CAP-DLV-delivery-workflows#an-omission-quotes-its-purpose`, `CAP-DLV-delivery-workflows#disclosure-never-lowers-a-defect`, `CAP-DLV-delivery-workflows#wave-deviations-recorded`, `CAP-DLV-delivery-workflows#owed-deliverables-carry-forward` | `skills/spec-review/SKILL.md` Step 2, `skills/spec/references/review-loop.md` section 3, `skills/spec/references/worker-records.md` "Recording a wave attempt" |
| `CAP-DLV-delivery-roles` section 4 role table | `code-reviewer` row: "verifies implementation against requirements, `plan.md` commitments, checked tasks, wave handoffs and checks" | `roles/code-reviewer.md` procedure step 2 |
| `CAP-DLV-spec-bundles` section 4.6 | Item 2 adds omitted, deferred or substituted deliverables; item 4 adds the owed-deliverable carry citing the **Owed deliverables carry forward** rule; the handoff stays exception-only | `worker-records.md` items 2 and 4 |

Deviation from the drafts: rule 29 adds one sentence naming the `low`-effort self-review (D12), and rule 31 adds that
a deferral still carried at final review without a disposing record is not graded by it. The second follows D7 and
D13 (review-01 finding 2; reason in `PLAN-review-plan-completeness` section 5); the grading itself stays in the
`review-loop.md` severity table as the blueprint says.

Unchanged and cited: `CAP-DLV-delivery-workflows#no-development-direction-gate` (says "recorded" only),
`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` (one `P1` per review kind; the
code-review `P1` cell is unchanged), `CAP-DLV-delivery-workflows#lens-fan-out-within-one-review-pass` (the new
multi-wave clause in `lens-fan-out.md` is an example, no threshold) and
`CAP-DLV-delivery-workflows#declared-red-handoff` (expected-failure carry kept beside the new carry).

## Use cases

`UC-handle-delivery-problems-and-exceptions` Scenario 3: the **Then** step lists "`plan.md`, a wave handoff's item 2,
an envelope's assumptions or the final report", matching `workflows/sdd-spec-feature.md` (D5).
`UC-drive-development-to-integration` is unchanged: it describes no review-step content or code-review severity.

## Design

`DESIGN-spec-wave-execution` (`design.md`, the paragraph after the handoff example): the item 2 summary adds omitted,
deferred or substituted deliverables, and item 4 carries every deferred deliverable and unmet-purpose omission until
cleared or disposed of. Source identity: `worker-records.md` "Recording a wave attempt"; statement owner:
`CAP-DLV-spec-bundles` section 4.6; the design restates the mechanism.

## Architecture and decisions

- `docs/architecture/`: unaffected; the blueprint's section 3 search (`spec-review`, `code-reviewer`, `severity`,
  `wave handoff`, `plan deviation`, `remaining issues`) finds only lines on review effort, read-only role scope and
  rule severity, all still true.
- `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`: its waiver parenthesis adds that a
  `P2` omission whose purpose is unmet is waived only by a record the owed-deliverables rule names, matching
  `review-loop.md` section 3 (reconcile-check-01 finding 1).
- `ADR-review-loop`: unchanged (D8). Its "P2/P3 may be waived with a reason" stays; `review-loop.md` narrows only the
  waiver of a `P2` omission whose purpose is unmet to the D7 records, as D7 and D13 decide.

## Planned direction

The five targets hold no `[planned]` rule or `status: planned` document this change delivers; rules 29-34 were
drafts in `target-docs.md`, not markers in the targets.

## Deferred work and source feedback

No deferred work and no source feedback. `FB-target-docs-scaffold-for-existing-proposal` is feedback observed in
Planning, not a source this Unit addresses; it stays open.

## Measurement (D10)

`wc -c` of `skills/spec/references/worker-records.md`: 11,211 bytes at `ddab328c9`, 11,678 after (+467, under the
1,024-byte bound and the 12,288-byte budget).

## Entrypoints

`devkit spec entrypoints derive` proposed every changed bundle and test path for each target. Only
`CAP-DLV-delivery-workflows` gains `skills/spec-review/SKILL.md`, the doorway for rules 29-32; the other targets were
touched for wording only, `CAP-DLV-delivery-workflows` already lists `workflows/`, and tests are no doorway.
