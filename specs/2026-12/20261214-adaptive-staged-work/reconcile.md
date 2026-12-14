---
reconcile_id: REC-adaptive-staged-work
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/decisions/2026-12/20261214-adaptive-batch-sequence.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-adaptive-extension-schema keeps checks.batch, current_context.headings and the batch-<base> key; the sequence adds no extension field, heading or key and each batch keeps its own base."
  domain: "none: docs/domain/ has no adaptive, batch or current-context subject; the new term is a glossary row owned by CAP-DLV-adaptive-development."
  operations: "none: no OPS document routes adaptive failures; recovery stays in CAP-DLV-adaptive-development#batch-recovery and the skill's current-context reference."
---

# Reconciliation for `SPEC-adaptive-staged-work`

`CAP-DLV-adaptive-development` gains six current rules appended after
`CAP-DLV-adaptive-development#planned-direction-upkeep`: `#batch-sequence`, `#sequence-handoff`,
`#whole-sequence-review`, `#sequence-pointer`, `#host-scratchpad` and `#scratchpad-non-authority`. They restate the
`target-docs.md` drafts with three refinements from review-01, recorded in `plan.md` §3: the trigger names both
signals as weighed by the Host (rule 40), an outliving open issue is written in its batch's own pre-landing
current-context update (rule 41), and any failure checkpoint or pause before the last landing succeeds restores the
pointer (rule 43). Each rule cites
`packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`, whose contract-marked tests pin the
matching blocks of `references/batch-sequence.md`. The non-rule edits follow the blueprint: summary and §1 name batch
sequences, §2 In-Scope adds the sequence with its scratchpad and Scope Excluded adds a sequence ledger, journal or
command, and §4 "Product notes and resume" states that the pointer is an In flight entry, not a heading. The
`entrypoints` stay: the `references/` directory entry covers the new reference.

`UC-advance-an-idea` gains extension 3c (resume an in-progress sequence), extension 5d (run a large goal as a
sequence), the Rules line entry and Scenario 14, which `test_sequence_pointer_is_one_in_place_in_flight_entry` and
`test_batch_sequence_runs_large_goals_as_dependency_ordered_green_batches` back at the guidance level.

The glossary adds **Batch sequence** (owner `CAP-DLV-adaptive-development`, avoid "stage" and "staged run"); "Stage"
keeps its workflow meaning.

`ADR-adaptive-batch-sequence` (promoted at handoff, `proposal: SPEC-adaptive-staged-work`) had its six draft
citations rewritten to the rule IDs; its decision text is unchanged (reference repair only).

`CAP-DLV-adaptive-kernel` is unchanged: no command reads the scratchpad or the pointer, and
`git diff 3fc38fedd -- packages/devkit-adaptive/src/devkit_adaptive/features/` is empty. Architecture is unaffected:
`ARCH-07-deployment` already lists "the entry skill with its references", `ARCH-04-2-delivery-policy` and
`ARCH-05-2-components` define no batch, current-context or transient ownership.

Entrypoints: `devkit spec entrypoints derive` proposed the template and the two test files for both
`CAP-DLV-adaptive-development` and `UC-advance-an-idea`; all are rejected (tests and a template are no doorway files,
and both documents already list `SKILL.md` and the `references/` directory).

The targets hold no `[planned]` rule or `status: planned` document this change delivers.

Deferred work: none. The ADR's follow-up (an accumulating working-branch variant if landing partial results proves
harmful) is a reopening condition, not deferred scope. The spec carries no source feedback.

| Responsibility | Source and verification |
| --- | --- |
| Design | `templates/current-context.md` keeps the seven kernel H2 headings (`test_template_carries_the_kernel_headings_and_source_line`); no extension schema file changed. |
| Domain | No domain document exists for adaptive delivery; the glossary row is the only term statement. |
| Operations | `references/tiers.md` "Failure and interruption" is unchanged; the pointer restore adds a current-context fact, not a routing. |
