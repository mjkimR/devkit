---
reconcile_id: REC-orchestration-reply-style
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/decisions/2026-10/20261022-response-style.md
    resolution: modified
  - file: docs/decisions/2026-10/20261022-configuration-language-and-rendering.md
    resolution: modified
  - file: docs/development/reference/host.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/decisions/2026-12/20261212-orchestration-replies.md
    resolution: modified
formal_docs:
  design: "none: Static essential text and removal of one catalog registration leave the manifest loader, template resolver and receipt encoding unchanged."
  domain: "none: The catalog loses an entry while installed and selected retain their meanings in the existing selection code."
  operations: "none: Existing removal and sync paths handle the same SELECTION_INVALID and ownership diagnostics without a new recovery owner."
---

# Reconciliation for `SPEC-orchestration-reply-style`

## Contract comparison

- `CAP-DIST-essential-bundle` owns four direct reply rules for the deployed document and carried skill.
  Exact text and byte parity tests cover the two sources. Existing assignment limits and P3 triage rules stay intact.
- `CAP-DIST-content-packages` drops the retired catalog promise. The entry point, resource package,
  managed pointer and projections are absent. The six other opt-in bundles remain discoverable in wheel smoke.
- `CAP-DIST-sync-and-transactions` and the host and distribution references separate approval text from opt-in
  template inheritance. The synthetic style example matches the existing local configuration tests.
- `ADR-orchestration-replies` now traces the four delivered rules and replaces `ADR-response-style` in full.
  The exact partial pointer in `ADR-configuration-language-and-rendering` was already committed at handoff.
  Its resolver and template decisions remain accepted.
- No target contains a planned rule or document delivered here. No user interface, use case, glossary,
  architecture contract or deferred implementation changes. Release execution is outside this unit.

## Evidence and ownership

At efc096f8f the static stance uses the same manifest, presets and projection paths. No mechanism or storage
contract changed. Discovery and maintained inventory tests cover registration, and the four deployment probes
cover explicit selection and receipt-only state with and without a provider. The project line and essential
entry survived all four runs. No style references remained in receipts or native projections. Repeat sync
had zero actions. Existing edit and override tests cover `CAP-DIST-workspace-ownership`.
The installation guide names the recovery commands, preserving the existing diagnostics and owner.

The Planning deployment had one root pointer and one managed style skill. This project has zero of each after
explicit removal and one direct reply section in the default stance. This measures deployed text only.

Entrypoint review retained the existing stance and skills paths and catalog package root. No new reading
path is needed for the removed provider or the resolver examples. Tests and project settings are evidence only.
