---
reconcile_id: REC-essential-kit-docs-enrich
status: resolved
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-2-components.md
    resolution: modified
formal_docs:
  design: "none: The manifest selects Markdown through the existing projector with no new format or identity derivation."
  domain: "none: The skill reuses Intent and Knowledge meanings without changing their relationships or states."
  operations: "none: The skill proposes links to existing recovery owners and introduces no runtime alert or recovery procedure."
---

# Reconcile `SPEC-essential-kit-docs-enrich`

The essential manifest and the `kit-docs-enrich` router and conditional reference supply the comparison.
`CAP-DIST-essential-bundle` owns preset membership, explicit invocation, selection, evidence and reader verification.
`ARCH-05-1-containers` and `ARCH-05-2-components` list the skill in their existing opt-in inventories.
All three documents are active and had no planned rules to promote. The maintenance sweep use case is unchanged.

The router directs agents to existing behavior, design, domain and operations owners. The selection tests
exercise the existing receipt and host policies. No new application mechanism, shared concept, persisted data
or operational state needs a separate document or support artifact.
The package example and install guide show selection and use. No project policy, ADR or adoption changes.
