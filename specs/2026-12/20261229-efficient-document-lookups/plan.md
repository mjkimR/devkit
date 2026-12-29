---
id: PLAN-efficient-document-lookups
spec: SPEC-efficient-document-lookups
---

# Technical Plan: `SPEC-efficient-document-lookups` Reduce CLI calls and repeated evidence in document lookups

## 1. Constitution & Invariant Review

No conflict or new ADR. Retain the following clauses.

- AC-01. `CAP-DOCS-document-lookup#choice-selection`, `CAP-DOCS-document-lookup#directed-paths`
  and `ADR-intent-coverage-and-purpose` §4 keep selections, projections and authority local.
- AC-02. `CAP-DOCS-document-lookup#explanation-arguments`, `CAP-DOCS-document-lookup#partial-selection`,
  `CAP-DOCS-document-lookup#path-continuation`, `CAP-ADV-agent-advisory-protocol` §8,
  `CAP-CLI-agent-cli-toolkit` §3 and `ARCH-08-1-agent-output` §§3–7 govern errors and pages.
- AC-03. Preserve `CAP-DOCS-document-lookup#match-evidence`, the document-use Intent priority
  and caller verification under `ADR-direct-scout-discovery` §4. No change to Adaptive discretion.
- AC-04. Use the Development check of `MAT-lookup-replay` and its acceptance thresholds.

## 2. Architecture Overview & Impact

US-1 and US-2 share only the lookup transport. `ARCH-05-2-components` assigns both to
the documents feature. Use the existing dependency on the distribution's project feature.
The CLI keeps the existing boundary. Each batch use case validates all requests before one
read, then uses the corresponding single-query selection or traversal against that capture.
Share no page, projection or warning state. Keep matrix queries separate.

- Use `packages/devkit-dist/src/devkit_dist/features/project/models/strict_json.py#strict_json_loads`
  with constant rejection. Keep field schemas local to the two commands.
- Use `packages/devkit-dist/src/devkit_dist/adapters/cli.py#fields_line`, `echo_page` and
  `echo_json`, with the existing output settings, text renderers and advisory blocks.
- Use `packages/devkit-docs/src/devkit_docs/utils/paging.py#check_page` for choices and
  `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py#check_page`
  for bounded paths. Reuse the validation in `ChoicesUseCase` and `GraphPathsUseCase` in
  their respective modules for both interfaces. Leave request helpers unmarked because
  only these two commands in a single feature need this envelope.
- Use `packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py#snapshot`
  for choices and the graph use case module's `capture_index` for paths. Capture namespace
  configuration alongside each and use `NamespaceScope` with that configuration.

The order and attribution rules belong to `CAP-DOCS-document-lookup`, syntax to the docs
command reference, and the two retry scenarios to `UC-find-the-right-documents`.
No persisted state or migration. Positions correlate answers only, leaving passage and hop
identity in `DESIGN-choice-identity` and `DESIGN-document-graph-refresh` unchanged.
A later read and a stale detail test verify this. The existing advisory still owns the remedy.
No new operational action, domain entity or architecture edge. Reading claims no work
under `INV-request-ownership`.

## 3. Component & Interface Design

`CLI → validated request array → one capture → ordered independent answers → CLI`

Use the normative field table and bounds of `PROP-efficient-document-lookups-target` §1.
The outer `--batch JSON` occurs once. Reject explicit ordinary inputs even at their defaults.
Emit ordered results, errors and notices in JSON, or numbered blocks and grouped stderr in text.

### Planned Boundaries:
- `docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md`
- `docs/behavior/usecases/documents/UC-find-the-right-documents.md`
- `docs/reference/development/reference/docs.md`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/tests/unit/features/documents/`
- `packages/devkit-docs/tests/integration/features/documents/`
- `packages/devkit-docs/tests/e2e/features/documents/`

### Excluded Boundaries:
- `packages/devkit-development/`
- `docs/direction/decisions/`

## 5. Error Handling & Edge Cases

Refuse structural or pre-read errors before opening documents. Group complete advisory
dictionaries after visibility checks, preserving affected positions and strictness.
Only lookup refusals are collected. A shared load failure or unexpected error uses the boundary.
Keep empty pages explicit and continuations request-local, including history and workspace.

## 6. Verification & Test Plan

- AC-01. Compare each CLI block and JSON payload with standalone requests across unchanged
  and edited inputs, duplicate queries, aliases, namespaces, budgets and stale handles.
- AC-02. Instrument the readers to prove malformed input short-circuits, check strict exits
  and positions for mixed failures, and run retry commands independently.
- AC-03. Verify exact passages and inline reasons across modes, filters and pages.
- AC-04. Run the installed CLI against the same files with batching disabled and enabled,
  reporting paired medians, bytes, startup, preparation, retries and dependent reads.
- Run `just lint-check`, `just check`, `just test-affected --base main --tier all`,
  the documents CLI E2E tests and rules. Reuse unchanged source checks for record-only commits.
