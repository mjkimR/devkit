---
reconcile_id: REC-agent-working-context
status: resolved
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-working-context.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/reference/background/glossary.md
    resolution: modified
  - file: docs/reference/development/reference/distribution.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-3-command-plugins.md
    resolution: modified
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
    resolution: modified
  - file: docs/system/designs/distribution/DESIGN-working-context/design.md
    resolution: modified
related_designs: [DESIGN-working-context]
related_domains: [DOMAIN-delivery-relationships]
formal_docs:
  operations: "none: Each devkit context refusal has a direct action in its advisory. The project feature introduces no service, monitor or alternative operational owner."
---

# Assignment recovery

Compared `SPEC-agent-working-context` and the nine targets of `PROP-agent-working-context-target`
against the implementation from `c91122e8` through `d8cf044c5`. The glossary adds the two terms
shared by distribution and delivery. It adds no rejected synonyms. All targets are modified.

## Behavior and guidance

- `CAP-DIST-working-context` owns the four entry points, refusal behavior, optional use, confirmation,
  atomic correction and version checks in `devkit_dist.features.project`. Its 17 rules cover the draft.
  The command reference distinguishes locally observed inputs from independent proof and maps refusal codes to actions. The exercised example reached
  the corrected next check after discarding the receipt for refresh.
- `CAP-HARN-agent-guidance` owns discovery, manual progress, interrupted recovery and durable handoff.
  Compared the development constitution, shared recovery guide, SDD payload and Adaptive delegation
  reference with the guidance tests and eight installed reload cases under both defaults. The shortened reminders preserve the same obligations.
  The guide adds no modeled action to `INV-development-context-verification`. Existing cues and
  case sets stayed intact, and source and installed inventory checks passed.
- `UC-route-development-intent` extension 2r covers explicit confirmation, missing checkpoints
  and a checkout without local notes. `CAP-DIST-sync-and-transactions` still resolves tasks.
  `INV-request-ownership` still governs published ownership. Neither owner changed.
- No target retains a planned marker for delivered behavior. No promoted decision, screen, source
  feedback or superseded contract needed a change. `ADR-adaptive-kernel-recast` and
  `ADR-adaptive-host-discretion` still exclude an assignment ledger and preserve Host discretion.
  The sequence pointer and ignored Host scratchpad retain their existing owners.

## Structure and formal documents

- `ARCH-05-1-containers` and `ARCH-05-2-components` identify the distribution project feature.
  `ARCH-05-3-command-plugins` reserves `context` as in `devkit_dist.cli.COMMANDS`.
  The package READMEs explain recovery and the migration guide covers third-party name conflicts.
  No plugin with that name was installed. Standalone tests passed without the harness.
- `DESIGN-working-context` describes the version 1 record, digest input, Git path checks, file modes,
  validation, slot lock and atomic replacement. Compared `WorkingContext.execute` and `ContextStore`
  with the datasheet, storage fault tests, separate Git directory refusal and linked-checkout E2E race. No generated support artifact.
- `DOMAIN-delivery-relationships` separates the active task from a checklist item and its Unit.
  Compared the Host, two delegate keys and replacement example with the resolver, bind receipt and
  lost-receipt E2E cases. A revision advances within a generation. Only a new binding creates a generation.
- The CLI and distribution reference cover each refusal directly. No symptom needs routing between
  operational owners. The recovery guide owns the handoff checks independent of storage.

## Verification limits

The Host owns the comparative live runs under `SPEC-agent-working-context` §6. The tests use real Git
checkouts and simulated callers. No live manual or automatic compaction was measured. No native
assignment proof is enabled. The project and role handoffs remain necessary after context loss.

## Verification

The independent check compared all ten targets to the complete implementation and found no
contract mismatch. Entrypoint derivation added the project CLI to the use case. The existing
guidance bundle, project use case, storage and CLI paths already cover the remaining reading starts.
Excluded tests, manuals, models and the shared context directory from additional capability and
use case entry points because they are not the recovery entry.
