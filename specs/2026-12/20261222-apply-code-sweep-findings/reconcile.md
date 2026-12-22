---
reconcile_id: REC-apply-code-sweep-findings
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/usecases/governance/UC-run-a-maintenance-sweep.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-repository-viewer.md
    resolution: modified
  - file: docs/development/ci-cd.md
    resolution: modified
  - file: docs/development/reference/gate.md
    resolution: modified
  - file: guides/INSTALL_GUIDE.md
    resolution: modified
  - file: guides/install/bundle-recommendations.md
    resolution: modified
  - file: bundles/devkit-essential/README.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md
    resolution: modified
  - file: docs/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-document-graph-refresh and DESIGN-document-interactions describe captures and handles. The membership predicate keeps their inputs, and no DESIGN covers the rollback of spec new."
  domain: "none: Document identity and resolution stay in DocumentIndex. Only which files are read as documents is unified."
  operations: "none: The changed commands keep their codes, exits and recovery steps. No operations document names them."
---

# Reconciliation of `SPEC-apply-code-sweep-findings`

No target has a planned rule or planned document that the change delivers. No support files.

- `CAP-DOCS-document-model` **Index exclusions** names hidden files and supplied lists. `is_document_path` joins the public
  helpers. `CAP-GOV-spec-rules` and both rule guides state that `RULE-id-convention` and `RULE-spec-format` ignore hidden
  files. `CAP-DLV-adaptive-kernel` ties a deleted document to the same exclusions, so a deleted hidden file is uncovered.
- `CAP-DLV-spec-bundles` **Roll back on failure** covers an interrupt.
- `CAP-VIEW-repository-viewer` gains **Failed folder read**. The other viewer changes keep the rendered output.
- `CAP-DLV-adaptive-development` **Sequence pointer** keeps the success outcomes. Its landing rule already names the
  user-authorized base failure and stays unchanged.
- `CAP-HARN-agent-guidance`, `CAP-DLV-project-policy` and `CAP-DLV-adaptive-development` describe the single read of the
  approach through `config task-approach`. Step 1 of `UC-route-development-intent` agrees.
- `CAP-DLV-maintenance-sweep` **Entry** and `UC-run-a-maintenance-sweep` extension 2b with two
  scenarios state the unattended intake.
- `CAP-DIST-essential-bundle` owns the condition for selecting `essential:skills`. Six documents refer to it.
- `ARCH-05-1-containers` lists `pyyaml` for both packages. `ARCH-05-2-components` names the shared `--task-context` option.
  No feature edge changed.
- `docs/development/ci-cd.md` documents `[TEST_DEFERRED]`. The gate reference shows the current layers.
- Finding 21 removes links from two instructions and two seed files. `CAP-DIST-content-packages` limits document IDs in
  shipped content and states nothing about links. The authoring standard owns that rule and stays unchanged.
- Findings 13, 15, 17, 19, 22, 24, 27, 28, 29 and 31 change no contract statement.
- Source feedback: `FB-viewer-decision-cites-removed-milestone` is resolved. The repository-wide rules check passes.
- Deferred: the shared plan-accept record check of finding 13 goes to `FB-ownership-repeats-plan-accept-record-check`, as the
  material proposed. `FB-interrupted-handoff-keeps-partial-files` carries the rollback gap of the handoff.
- Entrypoints: no document gains or loses a doorway file.
