---
id: PROP-development-context-routing-target
title: Verify development context routing
status: draft
proposal: SPEC-development-context-routing
created_at: 2026-12-28
targets:
  - file: docs/direction/invariants/delivery/INV-development-context-verification.md
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/model.toml
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/record.json
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Expected.tla
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Delivery.tla
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Routing.tla
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Decisions.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Direct.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Transfer.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Progress.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Stall.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Missing.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Late.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Borrowed.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Stale.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Default.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Forced.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/Forbidden.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/WitnessRead.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/WitnessSkip.cfg
  - file: docs/direction/invariants/delivery/INV-development-context-verification/model/WitnessRepair.cfg
---

# Verification blueprint for `SPEC-development-context-routing`

## 1. Invariant draft

Create INV-development-context-verification in delivery for the result of checking a simulated
development route. No existing capability consumes this verification result at runtime.
`CAP-HARN-agent-guidance` and `CAP-DLV-adaptive-development` continue to own the read obligations.
Their rules serve as inputs. No obligation moves and no follower acquires a prerequisite.

### Subject

A case fixes the task, actor, context, entry, governed action and relevant facts.
The model compares simulated actions with independently reviewed obligations.
An action can be pending, held for missing input or taken. The verification can find a violation
at a read, dependency or action, even if the route later succeeds. A witness demonstrates reachability.
Passing a model never establishes that its inputs match the shipped guidance.

### Rules

1. **Unique classification**: The verification MUST detect each applicable case with zero or conflicting effective read classifications.
2. **Task continuity**: IF a simulated action proceeds on missing or inconsistent task evidence or a changed approach, THEN verification MUST report a violation.
3. **Timely evidence**: WHEN a simulated action occurs, verification MUST flag any required read absent from the acting context immediately before that action.
4. **Fresh evidence**: IF an action relies on stale, incomplete or borrowed evidence, THEN verification MUST report a violation.
5. **Permitted reads**: WHEN the route reads an explicitly forbidden input, verification MUST report a violation at that step.
6. **Unnecessary dependencies**: IF a route makes a nonrequired read a prerequisite, THEN verification MUST identify the excess dependency.
7. **Eligible progress**: WHILE eligibility and availability persist under the declared fairness assumptions, each pending action MUST eventually proceed.
8. **Coverage evidence**: IF a modeled condition lacks a reachable example for either applicable outcome, THEN the verification MUST report the missing witness.

### Model

Map the first seven drafts to TLC in the manifest. List **Coverage evidence** as uncovered by the
state invariants and check it through the witness configurations and the inventory test.
Keep independent expected classifications in `Expected.tla`, workflow steps in `Delivery.tla` and
comparison in `Routing.tla`. Include rule slugs in the corresponding modules.
Publish bounds and exclusions here. Record timing and paths in Development materials.
Use the listed configurations as the initial split. A negated reachability invariant must fail
with its own name to prove a witness. Group cases only when each witness is checked independently.
Add configurations as necessary and reconcile all final file paths. Keep only the generated complete
`record.json`. No additional record format or command.

## 2. Use cases and architecture

No user action, screen, execution protocol or package edge changes. Tests exercise existing installed
entries. Searches for model checking, guidance, context loss and Steering in the architecture found
the direction setter in `ARCH-04-delivery-strategy`, the bundle and projection boundaries in
`ARCH-04-1-ecosystem-boundaries` and `ARCH-08-2-resource-taxonomy`, and the existing test tiers
and model runner in `ARCH-05-2-components`. Keep the once-per-context consumption rules,
skill exceptions and selected playbook loading. Neither the installation nor the context layer
runs TLC. No ADR changes or new lasting policy.

## 3. Verification and maintenance

Keep inventory tests under `packages/devkit-development/tests/integration/bundles/`, their shared
fixtures under `packages/devkit-development/tests/support/` and the wheel check in
`packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`.
The separate comparison of source spans with model cases covers inputs outside the run digest.
The existing `scripts/models_check.sh` discovers the model. Run the complete model, affected tests,
installed consumer and document rules after changing the covered inputs.

| Responsibility | Destination and source | Maintenance and check |
| --- | --- | --- |
| Domain | The prospective invariant's Subject distinguishes pending, held and taken within a test trace. No application state or identity changes. | Compare the state table with the controlled traces for transfer and loss. |
| Design | The prospective invariant owns model bounds. Test-local mappings and examples stay with their fixtures. `DESIGN-invariant-model-record` already owns the unmodified persisted format. | Check manifest and recorded inputs with the existing runner. Compare source coverage separately. |
| Operations | `CAP-DOCS-invariant-models` owns existing result codes. The test author inspects case IDs, source and failed traces in ordinary test output. No service symptom or recovery owner changes. | Verify the normal run and each intended failure, including missing rendered input. |
