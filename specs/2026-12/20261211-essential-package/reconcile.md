---
reconcile_id: REC-essential-package
status: resolved
targets:
  - file: README.md
    resolution: modified
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-05-4-distribution-components.md
    resolution: modified
  - file: docs/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-design-exploration.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-uiux-improvement.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-design.md
    resolution: modified
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-adaptive-doc-first-direction.md
    resolution: modified
  - file: docs/decisions/2026-12/20261208-orchestration-stance-as-docs-skill.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-maintenance-sweep.md
    resolution: modified
  - file: docs/decisions/2026-12/20261211-essential-delegation-package.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
    resolution: modified
  - file: docs/usecases/governance/UC-run-a-maintenance-sweep.md
    resolution: modified
  - file: guides/INSTALL_GUIDE.md
    resolution: modified
  - file: guides/install/bundle-recommendations.md
    resolution: modified
  - file: packages/devkit-adaptive/README.md
    resolution: modified
  - file: packages/devkit-catalog/README.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
  - file: packages/devkit-essential/README.md
    resolution: modified
  - file: packages/devkit-spec/README.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: waived
    rationale: "Its moonshot rules cite CAP-DIST-agent-projections#moonshot-subagent by ID, which keeps its name and now states the essential source; no text names the docs bundle as the source."
  - file: docs/capabilities/delivery/CAP-DLV-deep-research.md
    resolution: waived
    rationale: "Its role-worker rule cites CAP-DIST-agent-projections and ADR-role-worker-subagent by ID and names no owning bundle, so the move needs no edit."
  - file: docs/capabilities/delivery/CAP-DLV-idea-discovery.md
    resolution: waived
    rationale: "It names a role-worker delegation without an owning bundle or managed path; the essential move changes nothing it states."
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: waived
    rationale: "It names scout and challenger roles only, with no owning bundle, managed path or maintenance reference."
  - file: docs/usecases/delivery/UC-extend-adaptive-development.md
    resolution: waived
    rationale: "Searched for role-worker, docs bundle, orchestration, maintenance and essential: no hit; the adaptive extension flow is unchanged."
  - file: docs/development/reference/adaptive.md
    resolution: waived
    rationale: "Searched for the docs bundle subagents, the stance path and maintenance: no hit; the adaptive reference names neither source."
related_designs: [DESIGN-adaptive-extension-schema]
formal_docs:
  domain: "none: docs/domain/ holds no document naming the docs-bundle subagents, the orchestration stance or the maintenance bundle; the change introduces no domain term, entity or rule"
  operations: "none: OPS-distribution-sync and the other docs/operations documents name no moved asset; sync, release and recovery procedures are unchanged and the new package follows the existing workspace release flow"
---

# Reconciliation: `SPEC-essential-package`

## Contract comparison

- **New capability**: `CAP-DIST-essential-bundle` (active) carries the `PROP-essential-package-target` rules: the
  essential bundle and its `subagents` and `skills` presets, the stance document wording and scope, one stance source,
  orchestrate routing, the code-reviewer role, the missing-subagent stop, caller contracts in descriptions, the
  self-contained skills, decision-brief, review-triage, polish-skill and the one-sync upgrade. Each rule's Test line
  names an existing test under `packages/devkit-essential/tests/integration/bundles/essential/`.
- **Deviations from the drafts, recorded in review**: rule 14 adds the polish-skill managed/projected-copy guard and
  rule 15 qualifies removal for hand-modified copies (`ORPHAN_LEFT`) and old-path overrides (`OVERRIDE_ORPHANED`), both
  from code review round 1 and 2 (`envelopes/review-01.yaml`, `envelopes/review-02.yaml`); each is tested. From
  `envelopes/reconcile-check-01.yaml`: rule 5 restates the stance's direct-user line (tested), rule 15 names the
  projected `orchestration` skill directories it removes, `CAP-DLV-maintenance-sweep#one-decision-round` and
  `#exit-without-application` state that a deferral names a matching open item or a proposed destination the run does
  not create and that the report is the only file written, and the sweep capability and use case carry the
  `PROP-dispatch-package` cutover caveat. `target-docs.md` stays the Planning draft except that its citations of the
  three removed `CAP-DOCS-docs-bundle` orchestration rules became plain text, so they resolve to no removed anchor.
- **Use case**: `UC-run-a-maintenance-sweep` follows the code-sweep skill: it lists `CAP-DIST-essential-bundle`, ends
  its main scenario at the report with agreed findings left to the developer, and keeps extension 5a (HEAD or a cited
  dirty path moved since intake: findings marked as needing revalidation).
- **Replaced rules**: `CAP-DIST-agent-projections#generic-subagents` and `#moonshot-subagent` keep their IDs with the
  `essential` source (spec assumption 2); the agent projections capability also carries the
  do-not-select-`essential:skills`-before-`PROP-dispatch-package` instruction (assumption 4).
  `CAP-DOCS-docs-bundle` drops the orchestration skill rules (successors `CAP-DIST-essential-bundle#subagents-preset`,
  `#orchestration-stance-wording`, `#orchestration-stance-scope`); `CAP-HARN-agent-guidance` renames
  `#orchestration-skill-as-base` to `#orchestration-stance-as-base` and `#milestone-anti-rot-review` to
  `#milestone-code-sweep-offer`; `CAP-DLV-maintenance-sweep` replaces `#one-sweep-playbook` and
  `#route-through-the-development-workflow` with `#one-code-sweep-skill` and `#exit-without-application` and adds
  `#managed-files-protected`.
- **Removed paths and replacements**: `packages/devkit-docs/.../docs/bundle/subagents/*` →
  `packages/devkit-essential/.../essential/bundle/subagents/*`; `.../docs/bundle/skills/orchestration/SKILL.md` →
  `.../essential/bundle/orchestration.md` (managed at `.devkit/managed/essential/orchestration.md`) and the
  `orchestrate` skill; `packages/devkit-catalog/src/devkit_catalog/maintenance/` (sweep playbook) →
  `.../essential/bundle/skills/code-sweep/`; the docs `test_moonshot_subagent.py`, `test_orchestration_skill.py` and the
  catalog `test_sweep_playbook.py`, `test_verification_ownership.py` → the essential bundle tests.
- **ADR reference repairs**: `ADR-essential-delegation-package` (its `proposal:` names this spec) cites the written
  rule IDs instead of the draft capability. Under user-granted reference-repair-only authority, the three earlier ADRs
  `20261207-adaptive-doc-first-direction`, `20261208-orchestration-stance-as-docs-skill` and `20261210-maintenance-sweep`
  cite the successor rule IDs above; no decision text changed. Where a successor reverses a superseded clause, the
  ADR's `Superseded in part` line governs and the citation names the rule that now owns the topic, as the granted
  mapping states. `ADR-essential-delegation-package` cites `CAP-DIST-agent-projections` and
  `CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate` for the no-fallback clause.
- **Consumers**: use cases, architecture pages (`ARCH-04-*`, `ARCH-05-*`, `ARCH-07-deployment`), the distribution
  reference, the adaptive extension design, guides, the root README and the package READMEs name the `essential`
  bundle or the `code-sweep` skill where they named the docs-bundle subagents, the stance skill or the maintenance
  bundle. `CAP-DLV-backlog-and-milestones` and `ARCH-05-4-distribution-components` were recorded scope extensions
  (citation and placement repair).
- **Planned direction**: no `[planned]` rule or `status: planned` document in the targets is delivered or affected.
- **Links**: ordinary Markdown links in the changed READMEs and guides were opened; each destination exists
  (`devkit rules check` 0 errors).

## Design, domain and operations

- Design: `DESIGN-adaptive-extension-schema` (source: the adaptive-dev bundle manifest and `delegation.md`) now names
  the essential stance path and subagent source; owner: delivery; action: modified; evidence: diff and
  `test_adaptive_dev.py`.
- Domain and operations: no affected document (frontmatter reasons).

## Deferred work and source feedback

- No source feedback (spec section 6). No deferred deliverable.
- Follow-ups found in review, outside the write scope: `FB-roadmap-names-retired-sweep-playbook`,
  `FB-dist-test-docstring-names-docs-bundle`.

## Entrypoints

`devkit spec entrypoints derive` pairs every `_Boundary` path with every target, so its candidates are a cross join.
No pair was applied: the wave 1 Living Spec tasks already point `CAP-DIST-essential-bundle`,
`CAP-DIST-agent-projections` and `CAP-DLV-maintenance-sweep` at the essential bundle sources and dropped the removed
docs-bundle paths from `CAP-DOCS-docs-bundle`; the other targets changed only wording or citations. Rejected: READMEs,
guides, tests and the consumer files of other packages as doorways for the changed capabilities.
