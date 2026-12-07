---
id: PROP-generic-subagents
title: Generic development subagents in the docs bundle
summary: Move role-worker and generalized scout, critique and implement subagents into the docs bundle as the development-base layer, so any development work can spawn them, and turn the spec-specific roles into overlays passed at spawn time.
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-07
target_area: distribution/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (bundles and dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - distribution/
    - delivery/
    - harness/
    - docs/architecture/
    - docs/decisions/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
    - packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/
    - packages/devkit/src/devkit_agt/bundles/authoring/bundle/
    - packages/devkit-catalog/src/devkit_catalog/
  excludes:
    - packages/devkit-adaptive/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-generic-subagents] Generic development subagents in the docs bundle

## 1. Background & Hypothesis

devkit ships 18 subagents: 11 in the `spec` bundle (devkit-spec), 6 in `adaptive_dev` (devkit-adaptive) and
`role-worker` in the `devkit` bundle (devkit-dist); devkit-docs and devkit-catalog ship none. Research, critique and
implementation are needed in any development work, yet `scout`, `challenger` and `implementer` hard-wire spec context:
each starts with `devkit get-context spec` and returns spec envelopes (`envelope.md`, `review-loop.md`, `materials/`).

Packages follow two usage patterns: devkit-dist alone serves distribution only, with no devkit development; development
with devkit always installs devkit-docs, which unifies the document structure. Hypothesis: treating the `docs` bundle as
the development-base layer and placing generic subagents there lets every development workflow spawn them, while each
workflow adds its own contract as instructions passed at spawn time.

`ADR-role-worker-subagent` placed `role-worker` in the `devkit` bundle so that it arrives wherever devkit-dist syncs,
without a bundle dependency mechanism. Moving it is a changed decision and needs a superseding ADR.

## 2. Technical Spike Questions

- **Q1**: Keep the role name `challenger` (envelope role names and existing records use it) or rename it `critique`?
- **Q2**: Overlay form: a role file each bundle owns (as catalog's `roles/*.md` with `role-worker`), or payload text in
  `spec-delegate`'s references? Which precedence holds between the generic body and an overlay (an overlay can narrow
  boundaries and set return fields; tool permissions stay fixed by the subagent's host block)?
- **Q3**: How do consumers of `role-worker` that do not depend on devkit-docs directly (devkit-catalog, the `authoring`
  bundle in devkit-agt) declare or accept the dependency? The reverse reference from `authoring` is accepted on the
  user's decision (personal use); catalog's dependency form is open.
- **Q4**: Does `implementer` generalize as is (no delegation, literal paths), and does `role-worker` stay distinct from
  it (delegation and web tools allowed)?

## 3. Proposed Design & Impact

- **Layering**: the devkit-dist `devkit` bundle keeps only distribution guidance (consumption, resource-kinds,
  in-repo-bundle, content-snapshot); the `docs` bundle is the development base and owns development subagents; spec,
  adaptive and catalog add overlays. Record the rule "the distribution layer ships no development assets" in the
  architecture documents (`ARCH-05-4-distribution-components`, `ARCH-04-1-ecosystem-boundaries`).
- **Generic subagents** in the `docs` bundle: `role-worker` (moved), `scout` (read, web), critique (`challenger` or
  `critique`, read-only) and `implementer` (write within assigned paths). Each body holds the generic contract only:
  boundaries, evidence citation and a default return (status, result, evidence, assumptions, unverified areas), with
  return fields a caller's instructions may replace. Separate files exist because tool permissions differ; everything
  else extends through spawn-time instructions.
- **spec overlays**: spec's `scout`, `challenger` and `implementer` files are removed; `spec-delegate` passes their spec
  contract (`get-context spec`, envelope shape, review loop, Do-not-re-ask) at spawn. Other spec subagents
  (`planning-worker`, `development-worker`, `git-operator`, `code-reviewer`, `reconcile-reviewer`, `ux-reviewer`,
  `triage`, `decomposer`) stay in spec.
- **Doc-writer overlay**: no new subagent. The `docs` bundle owns a doc-writing overlay on `implementer`
  (`get-context docs`, the kind's writing instruction and template, a brief carrying purpose, reader, settled decisions
  and non-goals). Critique review of a written document stays the Host's choice, not a mandatory step.
- **Decision record**: a new ADR supersedes the placement clauses of `ADR-role-worker-subagent`.
- **Out of scope**: consolidating adaptive subagents (`product-researcher`, `swarm-verifier`, `swarm-worker`) into the
  generic set is a follow-up.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr generic-subagents "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept generic-subagents --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff generic-subagents.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-generic-subagents --discard deletes the Planning branch unmerged.
-->
