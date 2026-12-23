---
reconcile_id: REC-shared-workspace-backlog
status: resolved
targets:
- file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
  resolution: modified
- file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  resolution: modified
- file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  resolution: modified
- file: docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md
  resolution: modified
- file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
  resolution: modified
- file: docs/capabilities/delivery/CAP-DLV-cli-and-output.md
  resolution: modified
- file: docs/development/reference/workflow.md
  resolution: modified
- file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
  resolution: modified
- file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
  resolution: modified
- file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  resolution: modified
- file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  resolution: modified
- file: docs/capabilities/documents/CAP-DOCS-document-model.md
  resolution: modified
- file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  resolution: modified
- file: docs/capabilities/documents/CAP-DOCS-document-search.md
  resolution: modified
- file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  resolution: modified
- file: docs/usecases/delivery/UC-advance-an-idea.md
  resolution: modified
- file: docs/usecases/delivery/UC-route-development-intent.md
  resolution: modified
- file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  resolution: modified
- file: docs/domain/delivery/DOMAIN-delivery-relationships.md
  resolution: modified
- file: docs/domain/delivery/DOMAIN-feedback-lifecycle.md
  resolution: modified
- file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
  resolution: modified
- file: docs/steering/glossary.md
  resolution: modified
- file: docs/architecture/ARCH-01-introduction-and-goals.md
  resolution: modified
- file: docs/architecture/ARCH-04-delivery-strategy.md
  resolution: modified
- file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  resolution: modified
- file: docs/architecture/ARCH-05-1-containers.md
  resolution: modified
- file: docs/architecture/ARCH-05-2-components.md
  resolution: modified
- file: docs/development/reference/adaptive.md
  resolution: modified
- file: docs/development/reference/spec.md
  resolution: modified
- file: docs/decisions/2026-12/20261222-shared-request-ownership.md
  resolution: modified
- file: docs/designs/documents/DESIGN-document-graph-refresh/design.md
  resolution: modified
related_designs:
- DESIGN-proposal-handoff
- DESIGN-document-graph-refresh
related_domains:
- DOMAIN-delivery-relationships
- DOMAIN-feedback-lifecycle
formal_docs:
  operations: 'none: The existing checkpoint command checks structure. Recovery from publication races belongs to the Host
    and the handoff use cases. No service, deployment or operator procedure changed.'
---
# Shared backlog reconciliation

## Evidence and ownership

Compared the delivered implementation with `PROP-shared-workspace-backlog-target` and the handoff decision.
All 29 blueprint targets changed. The additional targets repair seven decision traces in `ADR-shared-request-ownership`
and describe reserved records in `DESIGN-document-graph-refresh`. The earlier roadmap decision already carries
the reciprocal partial supersession from handoff. No decision changed here. All replacement rules retain the
old names so contract tests and citations continue to resolve. No targeted planned rule or document required
activation. Descriptions of planned syntax and existing policy remain in place.

- AC-01 and AC-03. The documents feature's `services/workspace.py`, its model and index separate
  neutral, Adaptive, formal and invalid anchors. The document model, lookup, search and governance capabilities
  cover the changed classification, history filters, supplied fields and fixes. The graph refresh design owns
  manifest inclusion, decoding and snapshot identity in `repositories/graph_inputs.py`. An envelope can change
  classification without adding a node. Document tests and deployed rule suites check these boundaries.
- AC-02 and AC-04. The workflow definitions, orchestration and CLI contracts cover field exclusions and
  link identity checks in `devkit_agt.features.workflow`. The adoption service and scaffold use case in
  `devkit_spec.features.proposals` preserve the committed source for publication. The authoring capability,
  workflow reference and formal Planning use case describe the command and refusals. The workflow suite
  includes both intermediate link regressions. The adoption suite covers in-place adoption and refusal.
- AC-05 through AC-08. `DESIGN-proposal-handoff` owns the pickup format used by the adoption service and
  the shared backlog instruction. `DOMAIN-delivery-relationships` distinguishes requests, attempts,
  membership, readiness and provenance. `DOMAIN-feedback-lifecycle` explains preserving live feedback IDs.
  Compare `test_shared_backlog.py` in the Adaptive integration suite, the scope provider tests and
  `test_returned_history.py` in the SDD proposal suite. The fixtures exercise Git publication and reader
  behavior. They model Host judgments and Adaptive file moves. Recovery belongs to the shared backlog
  instruction and `UC-route-development-intent`. `UC-advance-an-idea` covers interruption and linked choices.
  The checkpoint reader still validates structure. No operational runtime or deployment artifact changed.

The delivery strategy and package boundaries keep the structural reader in devkit-docs and transitions with
their existing owners. No new dependency joins Adaptive to SDD. The glossary and command references distinguish
the durable workspace from replaceable checkpoint facts. No support files moved or require regeneration.

## Outcome and follow-up

The Planning control needed formal companions and a summary. The recorded same-head comparison in the first
worker record measured two diagnostics without the marker, zero for the four-field Adaptive anchor and three
for conflicting workflow metadata. The current checks additionally distinguish returned history and missing
transfer evidence from a verified completion. No source feedback IDs or explicitly deferred deliverables were
assigned. The non-goals remain outside this work.

Entrypoint review selected the proposal adoption service for `DESIGN-proposal-handoff`. Existing command
and use case routes remain sufficient. Broad feature directories, tests and unrelated bundle paths were excluded.
