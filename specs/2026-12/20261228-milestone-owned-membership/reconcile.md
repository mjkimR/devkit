---
reconcile_id: REC-milestone-owned-membership
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261102-adaptive-development-and-research.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261102-document-system.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261102-playbook-retrieval.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261102-roadmap-and-milestones-ledger.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261104-history-branch-publication.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261104-namespace-milestone-roots.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261110-adaptive-dev-distribution.md
    resolution: modified
  - file: docs/direction/decisions/2026-11/20261116-internal-repository-viewer.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261207-adaptive-doc-first-direction.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261207-bare-planned-markers.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261207-living-spec-lifecycle-status.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261222-shared-request-ownership.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261227-external-evidence.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261228-milestone-owned-membership.md
    resolution: modified
  - file: docs/direction/intents/delivery/milestone-independence.md
    resolution: modified
  - file: docs/direction/invariants/delivery/INV-request-ownership.md
    resolution: modified
  - file: docs/reference/development/reference/adaptive.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/reference/development/reference/spec.md
    resolution: modified
  - file: docs/reference/development/reference/viewer.md
    resolution: modified
  - file: docs/reference/materials/2026-10/20261021-weekly-report/planning-evidence.md
    resolution: modified
  - file: docs/reference/materials/2026-10/20261026-review-refactor/design-options.md
    resolution: modified
  - file: docs/reference/materials/2026-10/20261026-review-refactor/q2-internal-integration.md
    resolution: modified
  - file: docs/reference/materials/2026-10/20261026-ux-documentation/ux-documentation-practice.md
    resolution: modified
  - file: docs/reference/materials/2026-10/20261026-ux-documentation/ux-object-modeling.md
    resolution: modified
  - file: docs/reference/materials/2026-10/20261028-incubation-sdd-baseline/reuse-and-boundary-evidence.md
    resolution: modified
  - file: docs/reference/materials/2026-10/20261030-git-operator-batch-preparation/20261030-batch-dispatch-observation.md
    resolution: modified
  - file: docs/reference/materials/2026-10/20261030-rename-incubation-to-adaptive-dev/20261030-rename-inventory.md
    resolution: modified
  - file: docs/reference/materials/2026-10/20261030-scope-activity-write-evidence/20261030-scope-collect-probe.md
    resolution: modified
  - file: docs/reference/materials/2026-11/20261104-maintenance-history/internal-constraints.md
    resolution: modified
  - file: docs/reference/materials/2026-11/20261104-namespace-steering/namespace-steering-design.md
    resolution: modified
  - file: docs/reference/materials/2026-11/20261104-viewer-namespace-roadmap/implementation-evidence.md
    resolution: modified
  - file: docs/reference/materials/2026-11/20261110-adaptive-runtime-references/20261110-adaptive-runtime-references.md
    resolution: modified
  - file: docs/reference/materials/2026-12/20261207-unified-docs-root-archive/20261207-archive-planning-evidence.md
    resolution: modified
  - file: docs/reference/materials/2026-12/20261209-volatile-remarks-store/20261209-volatile-remarks-store-evidence.md
    resolution: modified
  - file: docs/reference/materials/2026-12/20261209-volatile-remarks-store/20261209-volatile-remarks-store-moonshot.md
    resolution: modified
  - file: docs/reference/materials/2026-12/20261211-dist-global-scope/20261211-dist-global-scope-scout-projection.md
    resolution: modified
  - file: docs/reference/materials/2026-12/20261212-oss-dispatch-feasibility/20261212-oss-dispatch-trial-design.md
    resolution: modified
  - file: docs/reference/materials/2026-12/20261225-purpose-grouped-docs/20261225-decision-layout-trials.md
    resolution: modified
  - file: docs/reference/materials/2026-12/20261226-decision-review/20261226-decision-review-missed-case.md
    resolution: modified
  - file: docs/reference/materials/2026-12/20261226-proposal-purpose/20261226-purpose-statement-sample.md
    resolution: modified
  - file: docs/system/architecture/ARCH-01-introduction-and-goals.md
    resolution: modified
  - file: docs/system/designs/delivery/DESIGN-proposal-handoff/design.md
    resolution: modified
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
    resolution: modified
  - file: docs/work/proposals/README.md
    resolution: modified
  - file: docs/work/roadmap/README.md
    resolution: modified
related_designs: [DESIGN-proposal-handoff]
related_domains: [DOMAIN-delivery-relationships]
formal_docs:
  operations: "none: The document rule reports errors at authoring time and the existing closed milestone hygiene warning keeps its action owner. No new service, incident or recovery procedure appears in either path."
---

# Milestone membership reconciliation

Compared 55 changed Living Spec files against `5c047e502`, including the 54 through `e1c1fce18` and the proposal guide repair for `reconcile-check-01`. The guide now directs authors to list the exact proposal ID in one milestone after creation. After merging the new document layout, verified all 55 target paths against `25f77383eeae628793efba6379576e1fcc956aeb`, including 15 decisions and 21 research materials. No target was deleted or waived.

## Membership and isolation

- The decision in `ADR-milestone-owned-membership` revises membership, creation, historical placement and viewer scope. The four predecessor records identify the clauses replaced. The Intent `global/intent/milestone-independence` applies to both backlog and governance. `ARCH-01-introduction-and-goals` and the roadmap guide place grouping in the roadmap.
- `DOMAIN-delivery-relationships` distinguishes a proposal's placement from unit dependencies and delivery evidence. `INV-request-ownership` owns placement and return. The document model in `models/parse.py` and `models/model.py` exposes the milestone's optional list. Graph projection tests check discovery from both ends. The roadmap in `api/roadmap.ts` and closed milestone checks in `governance/usecases/hygiene.py` join the same IDs to direct proposals.
- `CAP-GOV-spec-rules` covers exact anchors, unique ownership and isolation in current and historical Markdown. `document_reference.py` checks plain text as well as formatted references. The rule tests in `test_milestones.py` distinguish the Adaptive scratchpad, syntax placeholders and structured file evidence. Historical decisions and research materials describe the subjects of the former citations without depending on roadmap IDs.

## Creation and transfer

- `UC-route-development-intent`, proposal authoring and planning, and the command references reflect the removal of the creation option from `delivery/cli/proposals.py` and `usecases/scaffold.py`. Grouping a proposal after creation leaves its anchor unchanged.
- `DESIGN-proposal-handoff` records removal before ID rewrites and rollback on failure in `proposals/usecases/handoff.py`. Handoff tests cover preserved neighbors and comments. The shared backlog instructions use the pickup source commit for former placement. The workspace model and service retain compatibility with older pickup evidence. In-place adoption keeps membership and a transfer removes it.
- The Host reported 308 passing viewer tests. No live browser check was available. Roadmap membership tests and the second review cover namespace and single-file proposals. Closure still requires its own evidence and confirmations.

No planned rule or planned document in the targets is delivered by this change. No source feedback or deferred work requires a handoff.
