---
reconcile_id: REC-living-spec-guidance-cleanup
status: resolved
targets:
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-adaptive-doc-first-direction.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
    resolution: modified
formal_docs:
  design: "none: the three DESIGN documents cover file/directory replacement, proposal handoff and workflow stage evaluation; none describes bundle guidance text, adaptive document linkage or milestone review"
  domain: "none: DOMAIN-delivery-relationships and DOMAIN-feedback-lifecycle name no planned-direction reading or adaptive document linkage; the only new term, Doc-first authoring, is a glossary entry owned by ADR-living-spec-lifecycle-status"
  operations: "none: no OPS document routes planned direction, milestone review or adaptive document checks (the five cover assignment attention, distribution sync, host hook dispatch, MCP runtime refusals and search mode routing); no runtime symptom or action owner changes"
---

# Reconciliation: `SPEC-living-spec-guidance-cleanup`

## Contract comparison

The targets follow the diff `9f4bce3ea..HEAD`; the blueprint is `PROP-living-spec-guidance-cleanup-target`. The
change is guidance only: no production code changed.

- `CAP-HARN-agent-guidance`: rules 10 **Planned direction reading** and 11 **Runtime behavior check** lost their
  legacy markers and match the spec constitution §2 (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja`),
  the adaptive constitution (`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`)
  and the pointers in `skills/spec-plan/SKILL.md`, `subagents/challenger.md` and `subagents/code-reviewer.md`
  (tests `test_workflows.py`, `test_adaptive_dev.py`). Rules 12 **Milestone anti-rot review** and 13 **Non-blocking
  anti-rot findings** match step 5 of `skills/spec/references/milestone-completion.md`
  (`test_milestone_completion_guidance.py`); rule 12 offers `drift-reconciliation` and runs it on the user's
  confirmation (review-01, spec inference). §4.2 item 2 and the §4.3 `living-spec-writing` row follow the blueprint.
- `CAP-DLV-adaptive-development`: the planned **Planned interface identity** was delivered as a replacement, so rule
  16 **Interface identity** took its text in place (ID `CAP-DLV-adaptive-development#interface-identity` kept) and the
  planned rule and its `Replaces` sentence were deleted; **Planned direction documents** and **Planned direction
  upkeep** lost their markers and renumbered from 45-46 to 44-45. They match items 6, 8 and 10 of
  `skills/adaptive-dev/references/documents.md` and item 5 of `roles/documenter.md`
  (`test_adaptive_dev_documents.py`). Frontmatter `summary`, §1, §2 In-Scope and the §4 product notes follow the
  blueprint.
- `UC-advance-an-idea`: step 5b5 records an outliving interface as a planned rule or document; step 6c adds the
  marker removal and dropped-direction cleanup; scenario 11 and the rule list follow.
- `UC-keep-the-living-spec-consistent`: the goal names planned direction; extension 1a and scenario 12 add the
  non-blocking milestone anti-rot review. At the head no capability holds a planned rule, so the hygiene run emits no
  `SPEC_PLANNED_INVENTORY` notice now; the scenario states the case with one.
- `ARCH-05-2-components`: the layer-split paragraph restates the existing structure (`devkit_docs` imports no
  `devkit_spec`; overlays through the two entry-point groups) plus the consumer bundles that absorb drift; the
  `devkit_docs.features.evidence` row names the status vocabulary.
- Glossary: **Doc-first authoring** added, since no entry named the model; **Rule status**, **Contract marker** and
  **Planned rule** already used the landed vocabulary.
- `ADR-adaptive-doc-first-direction`: clause arrows and the Confirmation section cite the adaptive rules by rule ID
  instead of the pre-landing numbers (reference repair; the decision is unchanged).

## Planned direction

Each target was inspected for `[planned]` rules and `status: planned` frontmatter after the change:

- `CAP-HARN-agent-guidance` rules 10-13 and `CAP-DLV-adaptive-development` planned rules 44-46: delivered, markers
  removed (above). No other planned rule or `status: planned` document is in the targets.

## Supersession audit

`uv run devkit rules check docs/decisions/` reports `errors=0` at the head. `ADR-planned-direction-placement` already
carried "Superseded in part by `ADR-adaptive-doc-first-direction`: clause 9" from the handoff; no other ADR needed a
repair.

## No-change surfaces

The rescan in `PLAN-living-spec-guidance-cleanup` found no stale wording in `docs/README.md`,
`docs/proposals/README.md`, `docs/development/`, `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`,
`packages/devkit/src/devkit_agt/` or the docs bundle seeds (all seven `ARCH-*.md` seeds already `status: planned`).

## Entrypoints

`devkit spec entrypoints derive` proposed the four boundary directories (`packages/devkit-adaptive/src/devkit_adaptive`,
`packages/devkit-spec/src/devkit_spec/bundles/spec` and both test trees) for the two capabilities and two use cases.
None was applied: they are broad shared directories or tests, and the declared doorways (the spec bundle directory
and the adaptive `SKILL.md`) already cover the changed guidance.

## Deferred work and source feedback

No deferred work. The spec carries no source feedback. The unit feedback
`FB-decomposed-children-share-design-items` targets the decomposer role and stays open for Backlog.
