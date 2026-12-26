---
id: PLAN-intent-applicability-and-purpose
spec: SPEC-intent-applicability-and-purpose
---

# Implementation plan for `SPEC-intent-applicability-and-purpose`

## 1. Constitution & Invariant Review

`ADR-intent-coverage-and-purpose` §4 authorizes the additions. Read the following originals before each change.

- AC-01. `ADR-purpose-grouped-docs` §4, `DESIGN-choice-identity` and `CAP-DOCS-namespaces` §§3.2–3.3.
- AC-02. `ADR-steering-documents`, `ADR-purpose-grouped-docs`, `ADR-grouped-docs-only` and
  `ADR-project-steering-reading` §4 preserve grouped placement and separate background from Steering.
- AC-03. `ADR-intent-records` and `ADR-human-decision-authority` §4,
  `CAP-DOCS-document-model#scoped-adoption`, `CAP-DOCS-document-model#local-addition`,
  `CAP-DOCS-document-lookup#choice-selection` and `CAP-DOCS-document-lookup#partial-selection`.
- AC-04. `ADR-document-graph-projection` §4 and `CAP-DOCS-document-model#intent-record-form`.
- AC-05. `ADR-direct-scout-discovery`, `ADR-decision-context`, `ADR-planning-alternatives`,
  `ADR-adaptive-host-discretion` and `ADR-project-steering-reading` §4.
  Guidance stays optional in Adaptive except at the established project reading triggers.

No conflict with `INV-request-ownership`. Reading bundle membership makes no ownership or workflow change.
The Steering and Planning work is present on the handoff base. The choice reader still collects adoptions
and collapses equal physical passages before their distinct bases can be explained. No project Steering files
were present. No screen changes. Medium effort covers opt-in changes across two packages.

## 2. Architecture Overview & Impact

Keep both user stories in the documents feature of `ARCH-05-2-components`. Extend its existing row.
No new edge, tool, migration or graph projection. The command follows `ARCH-08-1-agent-output`,
`CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`.

- Use `libs/devkit-core/src/devkit_core/core/frontmatter.py#parse` and
  `packages/devkit-docs/src/devkit_docs/features/documents/models/markdown.py#visible_lines`
  for safe headers and visible declarations.
- Use `libs/devkit-core/src/devkit_core/core/paths.py#normalize_relpath` with canonical validation,
  plus the pattern grammar in the blueprint. Separate the matcher from literal entrypoints, which
  normalize inputs and reject wildcards. Use `packages/devkit-docs/src/devkit_docs/utils/paths.py#covers`
  for registered directory prefixes and `packages/devkit-docs/src/devkit_docs/base/layout.py#anchor_of`
  for work bundles. Read namespace from the indexed anchor, including for absent support files.
- Use `packages/devkit-docs/src/devkit_docs/features/documents/services/choices.py#ChoiceReader`
  for resolution, exact adoption, refinement and premise validation. Preserve every route before merging.
  Keep purpose traversal separate because citation paths require indexed IDs and have a hop limit.
- Use `packages/devkit-docs/src/devkit_docs/utils/paging.py#check_page` and its `page`, plus
  `packages/devkit-dist/src/devkit_dist/adapters/cli.py#fields_line` and its `echo_page`.
  All additional helpers are feature-local and stay unmarked.

`DESIGN-choice-identity` owns snapshot derivation, declared field layout, provenance and cycles.
Verify it against the area move and cart controls. No domain state changes because `ADR-intent-records`
keeps one trade-off per owner across moves. No operations change because the same author repairs
`DOCS_CHOICES_INCOMPLETE` and reruns the query. Verify both via AC-04. Update the six targets in
`PROP-intent-applicability-and-purpose-target` and the promoted ADR traces at reconciliation.

## 3. Component & Interface Design

```text
CLI -> ChoicesUseCase -> snapshot -> ChoiceReader -> checked rows + reasons
                                  -> purpose traversal -> valid edges for page
```

Normative interface additions follow the blueprint. `docs choices --mode KEY [--path FILE ...]`
adds item `reasons` and page `purposes`. Each reason identifies kind, path and numeric line or
paths item index, route, basis and optional pattern and file. Each edge identifies child, parent,
path, line, parent_path and status. Sort numeric positions numerically. Only `--text` includes prose.
The service keeps `Choice` equality independent of reasons. A path hit never supplies an adoption.
Compute diagnostics for all selected records, then emit only the ancestry reachable from page owners.

## 5. Error Handling & Edge Cases

Reject invalid arguments before loading a snapshot. Diagnose hidden package scope and malformed fields.
Omit cyclic internal links and retain valid branches. Validate premises across modes as before.
Use the shared strict warning handling and preserve previous query output byte for byte.

## 6. Verification & Test Plan

- AC-01. Compare the same cart feature with explanations disabled and enabled. Check all seven
  reasons, controls, membership and split roots in integration tests.
- AC-02. Compare existing JSON and text fixtures with mode filtering, steering and continuation.
  Check argument failures and literal entrypoint controls in the CLI.
- AC-03. Test refinement and source failures. Walk through the scope, conflict, exception and reversal
  cases from the controls against original decisions.
- AC-04. Compare edge sets and schema with the graph extra present and absent. Test shifted offsets,
  stable owners, cycles, planned and broken links. Run all three document test tiers.
- AC-05. Run docs and development guidance checks and walk the missing-link route.
  Run `just lint-check`, `just check`, `just test-affected --base main`, affected E2E and rules.
  Reuse unchanged test inputs after record-only edits. Check committed changes with
  `uv run devkit rules check --ci --base main`.
