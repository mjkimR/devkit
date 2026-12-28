---
reconcile_id: REC-feedback-followups
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/decisions/2026-12/20261211-user-global-advisory-invocation.md
    resolution: modified
  - file: docs/decisions/2026-10/20261022-keep-uv-run-as-the-agent-facing-devkit-invocation.md
    resolution: modified
  - file: docs/decisions/2026-12/20261211-global-tool-dispatch-invocation.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/roadmap/MS-living-spec-status-simplification.md
    resolution: modified
formal_docs:
  design: "none: no design document describes the proposal scaffold, the wheel test helper or the invocation forms; searched docs/designs for target-docs, workspace_wheels and uv run devkit: DESIGN-proposal-handoff covers handoff, not scaffolding, and DESIGN-workflow-stage-evaluation only runs uv run devkit workflow next in an example"
  domain: "none: no domain term or entity changes; the user-global scope is an existing glossary term (docs/steering/glossary.md) and target-docs.md is defined by CAP-DLV-proposal-planning"
  operations: "none: no operational procedure changes; the e2e helper is test support and OPS documents cover sync and host hooks, which the change does not alter"
---

# Reconcile: `SPEC-feedback-followups`

## Living Spec reflection

- `CAP-DLV-proposal-authoring`: §1 summary, §4.1 example and `--with-target-docs` row, §4.2 `new` output, §4.3
  library note and §4.4 conditions of `SPEC_PROPOSAL_EXISTS`, `SPEC_PROPOSAL_IN_PLANNING`, `SPEC_PROPOSAL_INVALID` and
  `ARGUMENT_INVALID` state the add branch of AC-06 to AC-09, matching `CreateProposalUseCase._add_target_docs` in
  `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`.
- `CAP-DLV-proposal-planning`: the layout comment, the "`new` writes only the files" passage and rule
  `CAP-DLV-proposal-planning#backlog-changes-only-a-draft-not-in-planning` (review-01 finding 1) name
  `new --with-target-docs` on an existing bundle and its branch guard.
- The spec bundle's `planning.md` and `proposals-catalog.md` references (source bundle, synced) say the command also
  adds `target-docs.md` to an existing bundle; the `spec-sync` step 2 example shows a waived target with `rationale:`.
- ADR-user-global-advisory-invocation (new, accepted) records D1 of SPEC-dist-global-scope and supersedes
  `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` in part for user-global advisories; the older ADR carries the
  reciprocal "Superseded in part by" line (`RULE-decision-supersession`). `ADR-global-tool-dispatch-invocation`'s two
  sentences now name the user-global exception; its decision is unchanged.
- `CAP-DIST-context-and-playbooks` §1 and `docs/development/reference/distribution.md` cite the new ADR beside the
  existing exception; no rule changes. `CAP-DIST-global-scope` already states the rule and is unchanged.
- The Living Spec status simplification milestone (planned): three `sweep` playbook mentions name the `essential` bundle's
  `code-sweep` skill (its docs drift area where the original named the drift area).
- No capability rule was `[planned]` in a target; no `status: planned` document changes status (the milestone stays
  `planned`). No use case's goal changes.
- Test support: `distsupport.wheels.workspace_closure` is a test helper with no Living Spec owner; its contract lives
  in its docstring and `test_wheel_closure.py`.

## Entrypoints

`devkit spec entrypoints derive --spec` pairs every boundary path with every target. The production entrypoints
(`scaffold.py`, `cli/proposals.py`) are already declared on `CAP-DLV-proposal-authoring` and
`CAP-DLV-proposal-planning`; the other candidates are tests, test support or bundle text, and
`CAP-DIST-context-and-playbooks` gains only a citation, so none is applied.

## Source feedback

All seven sources are resolved, each with a Disposition naming SPEC-feedback-followups:

- `FB-dist-test-docstring-names-docs-bundle`: resolved (AC-01).
- `FB-roadmap-names-retired-sweep-playbook`: resolved (AC-02).
- `FB-reconcile-waiver-key-unnamed`: resolved (AC-03).
- `FB-e2e-wheel-lists-miss-new-pins`: resolved (AC-04, AC-05).
- `FB-target-docs-scaffold-for-existing-proposal`: resolved (AC-06 to AC-10).
- `FB-global-scope-adr-follow-up`: resolved (item 1 by SPEC-dispatch-package, item 2 by AC-11; the payload
  suggestion is already in the spec-delegate payload reference).
- `FB-dispatch-adr-global-advisory-exception`: resolved (AC-12).

## Deferred work

None. The `ProposalInPlanningError` docstring in `packages/devkit-spec/src/devkit_spec/base/errors.py` lists the
writes it refuses without `new --with-target-docs`; the file is outside the write scope and the omission is a
docstring only, tracked as `FB-in-planning-error-docstring-omits-target-docs`.
