---
reconcile_id: REC-adr-material-locations
status: pending
targets:
  - file: docs/README.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-deep-research.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-uiux-improvement.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-search.md
    resolution: modified
  - file: docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-extend-adaptive-development.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/behavior/usecases/harness/UC-adopt-in-an-existing-repository.md
    resolution: modified
  - file: docs/direction/decisions/2026-10/20261022-proposal-acceptance.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261106-skill-local-swarm-roles.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261110-role-worker-subagent.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261116-formal-role-document-identities.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261116-linked-domain-relationship-views.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261225-purpose-grouped-docs.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261228-adr-material-locations.md
    resolution: modified
  - file: docs/direction/decisions/README.md
    resolution: modified
  - file: docs/reference/background/glossary.md
    resolution: modified
  - file: docs/reference/materials/README.md
    resolution: modified
  - file: docs/system/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/system/architecture/README.md
    resolution: modified
  - file: docs/system/designs/delivery/DESIGN-adaptive-extension-schema/design.md
    resolution: modified
  - file: docs/system/designs/delivery/DESIGN-proposal-handoff/design.md
    resolution: modified
  - file: docs/work/proposals/README.md
    resolution: modified
related_designs: [DESIGN-proposal-handoff, DESIGN-adaptive-extension-schema]
formal_docs:
  domain: "none: document IDs, proposal states and material ownership stay the same across the move"
  operations: "none: the sync preflight and recovery actions for conflicting roots stay unchanged"
---

# Decision and material placement

Compared the implementation with 464042b0c. The targets name content edits and the new decision.
The remaining renames preserve all bytes and suffixes. No planned rule changes status.

## AC-01

The distribution layout maps ADRs from `docs/decisions/records/` to `docs/direction/decisions/`
and materials from `docs/decisions/materials/` to `docs/reference/materials/`.
Both the docs seed and the repository use those destinations. The document model and seed guide,
ID checks, scope and search examples, glossary and deployment references now use the same locations.
The new decision changes only the two kind assignments. The existing 194 decision files and 399
material files remain present. Five earlier ADRs link across the new groups.
The project and namespace prefix grammar, IDs, dates and archive eligibility remain intact.

## AC-02

The development handoff and retirement code, worker inputs and guidance agree with the delivery
contracts. `DESIGN-proposal-handoff` describes the output paths of
`packages/devkit-development/src/devkit_spec/features/proposals/usecases/handoff.py`.
`DESIGN-adaptive-extension-schema` gives the material selector from
`packages/devkit-development/tests/support/fixture_domain/src/fixture_domain/bundle/adaptive/extension.toml`.
Both retain their mechanisms and adjacent files. Research, adoption and context setup use the same
reference root. Draft directories stay inside their proposals.

The docs reference rule and viewer resolve a missing historical material link by its exact suffix.
The viewer opened the original spike link from `SPEC-intent-applicability-and-purpose` in Files.
Completed work and pinned handbook sources remain unchanged. No external installation changed.
