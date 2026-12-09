---
reconcile_id: REC-docs-drift-sweep
status: resolved
targets:
  - file: README.md
    resolution: modified
  - file: docs/README.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-05-3-command-plugins.md
    resolution: modified
  - file: docs/architecture/ARCH-06-runtime-view.md
    resolution: modified
  - file: docs/architecture/ARCH-08-cross-cutting.md
    resolution: modified
  - file: docs/capabilities/collaboration/CAP-COLL-shared-artifacts.md
    resolution: modified
  - file: docs/capabilities/compact/CAP-CMP-bounded-execution.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-cli-and-output.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/capabilities/gate/CAP-GATE-commit-gates.md
    resolution: modified
  - file: docs/capabilities/generated/CAP-GEN-tracked-artifacts.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-rules-engine.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
  - file: docs/capabilities/host/CAP-HOST-lifecycle-observation.md
    resolution: modified
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-viewer-without-harness-dependency.md
    resolution: modified
  - file: docs/development/ci-cd.md
    resolution: modified
  - file: docs/development/reference/README.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/development/reference/gate.md
    resolution: modified
  - file: docs/development/reference/host.md
    resolution: modified
  - file: docs/development/reference/shared.md
    resolution: modified
  - file: docs/development/reference/workflow.md
    resolution: modified
  - file: docs/development/setup.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/usecases/delivery/UC-import-third-party-agent-assets.md
    resolution: modified
  - file: docs/ux/viewer/UX-browse-formal-documents.md
    resolution: modified
  - file: guides/install/bundle-recommendations.md
    resolution: modified
  - file: packages/devkit-dist/README.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
  - file: packages/devkit/README.md
    resolution: modified
formal_docs:
  design: "none: the change edits drifted prose, help text and two dashboard vocabulary maps; no DESIGN document describes the dashboard ordering, the viewer dependency or any mechanism whose statements changed (rg over docs/designs for the changed facts: no match)"
  domain: "none: no domain term was added, renamed or retired; the glossary rows for rule phase and projections were corrected to the code and are targets"
  operations: "none: no OPS document states the changed mounts, entry-point group names, config tables, sync sentinel fields or vocabularies; OPS-host-hook-dispatch-routing names the handler entry point only generically and links runner.py at its current path, OPS-distribution-sync names no reserved table or sentinel field, and OPS-assignment-attention-routing, OPS-search-mode-and-model-routing and OPS-spec-wave-recovery name none of them; release and CI procedure lives in docs/development/ci-cd.md and the README, both targets"
---

# Reconciliation: `SPEC-docs-drift-sweep`

## Scope

Every Living Spec, reference, README and guide change of this unit is itself the reflection: each target restates
the code at the reviewed head for one or more findings of `materials/findings.md`, in the verifier's adjusted wording
where one is given (A9, R1, R4, G2, H3, W2, W4, S5). B2 is refuted and stays unchanged in
`CAP-DLV-drift-reconciliation` and the drift-reconciliation playbook. U3 is handled as W4.

## Behavior changes

- `CAP-VIEW-repository-viewer` §4.1 Ordering states the producer vocabularies the dashboard now uses (AC-06,
  AC-07): proposals by reviewing, draft then accepted; open feedback by critical, blocked, workaround then noise,
  then unknown severities; its Check names `loading.test.ts` and `dashboard.test.ts`. §4 tab labels read Roadmap and
  Files (G7).
- `ARCH-05-1-containers` §1 draws the viewer's dependency edge to devkit-dist instead of the harness and §2.6 lists
  `devkit-core`, `devkit-dist`, `devkit-advisory` and `click` (AC-08). `ADR-viewer-without-harness-dependency`
  records the decision. It carries no `supersedes`: `ADR-repository-viewer`, whose rationale it retires, is already
  wholly superseded by `ADR-internal-repository-viewer`, whose clauses name no harness dependency, and no existing
  ADR is edited.

## Cross-file facts

Each group reads identically in every target that lists it: the harness mounts (`exec`, `rules`, `workflow`,
`gate`, `worktree`, `generated`, `integration`, `run` and `maintenance`); the maintenance bundle's five playbooks with
the `testing` preset; `devkit-agt`'s reserved tables `gates`, `maintenance`, `workflow` and `worktree`; the
`devkit.shared.adapters` and `devkit.host.handlers` entry-point groups; the sixteen spec rules with eleven docs rules,
as `CAP-DOCS-document-model` states.

## Agent assets and code text

The bundle sources (spec, devkit and adaptive-dev bundles) and the help strings, comments and docstrings are not
Living Spec targets; `devkit sync` refreshed `.devkit/installation.json` and `devkit sync --check` passes.

## Entrypoints

No document gains entrypoints: every target was touched for wording that restates existing code, and the only
behavior change (the dashboard maps) lies in a file `CAP-VIEW-repository-viewer` already reaches through its frontend
section.

## Deferred work and source feedback

No source feedback is linked. Follow-up drift found in review and left outside this unit's audited scope: the
exit-1 row of `CAP-HARN-command-mount` §4.7 omits the composed `<KIND>_STOPPED` result, and `ARCH-07-deployment`
still shows `just version-sync` without `--baseline FILE` (outside the Tier A grant). Both are reported to the Host.
