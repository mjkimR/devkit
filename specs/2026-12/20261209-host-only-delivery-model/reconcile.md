---
reconcile_id: REC-host-only-delivery-model
status: resolved
targets:
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
    resolution: modified
  - file: docs/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-performance-pass.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-review-refactor.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-manifest-spec.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/integration/CAP-INT-mcp-services.md
    resolution: modified
  - file: docs/capabilities/worktree/CAP-WT-task-worktrees.md
    resolution: modified
  - file: docs/decisions/2026-10/20261022-configuration-language-and-rendering.md
    resolution: modified
  - file: docs/decisions/2026-10/20261022-proposal-acceptance.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-delivery-approval-and-lifecycle-authority.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-delivery-classification.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-local-and-pull-request-integration.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-retire-native-approval-and-moved-ownership-clauses.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-test-selection-and-ci.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-verification-execution-ownership.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-spec-worktree-orchestrator.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-remove-execution-render-dimension.md
    resolution: modified
  - file: docs/development/ci-cd.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md
    resolution: modified
  - file: docs/usecases/governance/UC-speed-up-selected-slow-operations.md
    resolution: modified
formal_docs:
  design: "none: no docs/designs document describes bundle rendering, the receipt reader, proposal acceptance or delivery modes (searched for execution_environment, cloud-pr, local-orchestrated, accept-plan, installation.json and local-render)"
  domain: "none: no docs/domain document states delivery modes, the Host or receipt fields; the Host term is owned by docs/steering/glossary.md, edited here"
  operations: "none: no docs/operations document covers sync, receipts or proposal acceptance; consumer upgrade steps are stated in CAP-DIST-sync-and-transactions"
---

# Reconcile: `SPEC-host-only-delivery-model`

## Living Spec reflection

Every edit follows `PROP-host-only-delivery-model-target` sections 1 to 6; deviations are listed below it.

- Mode taxonomy and actors: `ARCH-04-delivery-strategy` (table, Execution Mode node and the two flowchart labels) and
  `ARCH-04-2-delivery-policy` name only `direct` and `orchestrated`; the `cloud-pr` worktree branch and the "Mode is
  cloud-pr?" integration decision are gone. `ARCH-04-1-ecosystem-boundaries` keeps autohub only as a sibling consumer
  that pins wheels and runs `devkit sync --locked`, `devkit run`, `devkit rules check` and `devkit.advisory`; the
  Cloud Agent actor, the `cloud-pr` and `autohub` columns and "remote runner dispatch" are removed, and the Host row
  names any user session (local, remote or provider-hosted), matching the glossary **Host** entry.
- Classification and policy rules keep their names and rule IDs (`CAP-HARN-agent-guidance` **Classification**,
  `CAP-DLV-project-policy` **Git policy levels**, `CAP-DLV-performance-pass` **Entry**); only the retired mode, the
  runner checkout and the external-runner wording change. The `spec-review-proposal` row of `CAP-HARN-agent-guidance`
  names `proposal report`, `proposal accept-plan` and `proposal handoff`.
- Planning acceptance (AC-06, AC-07): `CAP-DLV-proposal-planning` **Approval is explicit and recorded** and **One
  writer of an acceptance** name `accept-plan` after Planning and `accept --direct` for a draft; the overview command
  list adds `accept-plan`. `CAP-DLV-proposal-acceptance` drops the `cloud-pr` route labels and "environment" from what
  the invocation binds; `CAP-DLV-proposal-handoff`, `CAP-DLV-delivery-workflows` and `UC-plan-and-hand-off-a-proposal`
  follow. `ADR-retire-native-approval-and-moved-ownership-clauses` names `accept-plan` or `accept --direct` (reference
  repair).
- Runner and Cloud Agent text: `CAP-DLV-delivery-workflows` Non-Goals state that the executor declares `lint-ci-clean`
  and `merged` with `--given`; `CAP-DLV-workflow-definitions` names the executor as the `runner` class declarer;
  `CAP-DLV-delivery-roles`, `CAP-DLV-backlog-and-milestones`, `CAP-DLV-review-refactor`, `CAP-DLV-performance-pass`
  and the two governance use cases drop Cloud Agent, Hub invocation, autohub and external-runner wording; the
  unattended stop at the decision round stays.
- Render removal (AC-01 to AC-05): `CAP-DIST-content-packages` loses **Execution-aware bundle text**;
  `CAP-DIST-manifest-spec` gives templates only the resolved `vars` mapping; `CAP-DIST-sync-and-transactions` states
  the tolerated `execution_environment` receipt key, retitles "Checkout-local configuration" without `[execution]`,
  `--cloud/--local` or the `config show` field, binds the `local-render.json` digest to the receipt digest, variables
  and presentation only, and states the one-time upgrade path (the next writing sync rewrites the receipt;
  `--check`/`--locked` report it until then; stale personal evidence; a saved `[execution]` table is deleted by hand).
  `CAP-DIST-agent-projections`, `CAP-DIST-context-and-playbooks`, `CAP-DIST-workspace-ownership`, `CAP-INT-mcp-services`,
  `CAP-WT-task-worktrees`, the glossary and `docs/development/reference/distribution.md` drop the render mode.
- Mode rename in `UC-drive-development-to-integration`, `docs/development/ci-cd.md` and ADR text (name repairs in
  `ADR-delivery-classification`, `ADR-local-and-pull-request-integration`, `ADR-mcp-runtime-and-shared-artifacts`,
  `ADR-test-selection-and-ci`, `ADR-spec-worktree-orchestrator`, `ADR-verification-execution-ownership`,
  `ADR-proposal-acceptance`).
- Decisions: `ADR-orchestration-workers`, `ADR-proposal-acceptance` and `ADR-configuration-language-and-rendering`
  carry the "Superseded in part by" pointers of the two promoted ADRs. Review round 1 found the Execution-aware
  rendering clause "Installation guides distinguish cloud setup from optional local onboarding" missing from the
  supersession enumeration; it is added to both `ADR-remove-execution-render-dimension` and the pointer of
  `ADR-configuration-language-and-rendering` as a reference repair of the same superseded section, since the settled
  scope removes the INSTALL_GUIDE cloud setup. `ADR-mcp-runtime-and-shared-artifacts` and
  `ADR-delivery-approval-and-lifecycle-authority` get a one-line historical note for their cloud wording; no clause
  of theirs is superseded. The promoted ADRs cite no `target-docs.md` rule draft by bold name, so no citation needed
  rewriting.
- Outside `docs/`: `guides/INSTALL_GUIDE.md` drops "Cloud setup" and its links from `guides/install/new-repository.md`
  and `guides/install/existing-repository.md`; `guides/install/verification-ownership.md` renames the mode; the devkit
  bundle `consumption.md`, the spec bundle guidance and the catalog playbooks follow the same edits (checked by the
  absence tests and AC-08 searches).

Removed and replaced paths: the 9 spec bundle `.md.jinja` sources became plain `.md` with the former local text
(`completion.md`, `git-policy.md`, `spec-integrate/SKILL.md`, `spec-integrate/references/recovery.md`,
`spec-review-proposal/SKILL.md`, `spec-orchestrate/SKILL.md`, `spec-next/references/workflow-signals.md`,
`subagents/planning-worker.md`, `subagents/development-worker.md`); the entrypoints of `CAP-DLV-delivery-roles`,
`CAP-DLV-delivery-workflows`, `CAP-DLV-proposal-planning`, `UC-drive-development-to-integration` and
`UC-plan-and-hand-off-a-proposal` point at the new paths. `docs/proposals/PROP-host-proactive-guidance/proposal.md`
still names a renamed `.md.jinja` path as plain text (denied path, left for the Host).

## Design, domain and operations impact

- Design: none; see the frontmatter reason.
- Domain: none; the Host term changed in its owner, `docs/steering/glossary.md`.
- Operations: none; the consumer upgrade path lives in `CAP-DIST-sync-and-transactions`.
- Persisted formats: `.devkit/installation.json` loses `execution_environment` (owner `CAP-DIST-sync-and-transactions`
  receipt field list); the `local-render.json` and `accept-plan` approval digests change value (owners
  `CAP-DIST-sync-and-transactions` "Personal rendering and evidence" and `CAP-DLV-proposal-acceptance`).

## Planned direction

The targets hold no `[planned]` rule or `status: planned` frontmatter this change delivers; none was touched.

## Entrypoints

`devkit spec entrypoints derive` proposed 591 new pairs, the cross product of every boundary path with every
target (guides, READMEs, tests, playbooks and whole feature directories); all are rejected: the change removes or
rewords behavior and adds no new doorway file to any document. It reported `missing=0`; the five documents whose
entrypoints named the renamed `.md.jinja` sources were repaired in wave 1 (T-01). No entrypoint changed in this stage.

## Deferred work

- Dropping the tolerated `execution_environment` receipt key (spec Non-Goal 6, `ADR-remove-execution-render-dimension`
  Follow-up).
- Phase 4 (folding the `exception` and `merge` stages and `class: runner` checks; Non-Goal 1).
- The devkit-agt comments naming an external runner (`packages/devkit/src/devkit_agt/features/workflow/models/checks.py:32`,
  `packages/devkit/src/devkit_agt/features/workflow/services/definition/validation.py:225`) are outside this unit's
  write scope and left for the Host.
- `ADR-remove-execution-render-dimension` Consequences do not yet name the personal-render and `[execution]` local
  table upgrade friction; the owner capability states it, and extending the promoted ADR's consequences was outside
  its reference-repair write scope.

## Source feedback

The unit carries two Planning feedback records, `FB-review-loop-count-after-criteria-change` and
`FB-superseded-question-closure-unnamed`; both target spec bundle references this change does not address and stay
open for Backlog triage (folded into the `collect-feedback` envelope).
